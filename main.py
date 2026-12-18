from selenium.common.exceptions import NoSuchElementException, SessionNotCreatedException, InvalidSessionIdException
import customtkinter as ctk
from contextlib import closing
from pathlib import Path
import pandas as pd
import subprocess
import threading
import traceback
import logging
import sqlite3
import copy
import json
import time
import os

from eop_ui import AppConfig, BaseApp
from jupiter import configurar_log, Siafe, GraphAPI
from tela_db import construir_tela_db
import dicts

logger = logging.getLogger("jupiter.DPP")

class ColetorErros(logging.Handler):
    """Acumula os registros de ERRO da sessão (do app e da biblioteca) para o resumo enviado ao fechar."""

    def __init__(self, destino: list, level=logging.ERROR):
        super().__init__(level=level)
        self._destino = destino  # lista onde os erros vão sendo guardados

    def emit(self, record):
        # chamado pelo logging a cada erro; guarda os dados num dict pra montar o resumo depois
        try:
            # se tiver exceção, formata o traceback completo em texto
            tb = "".join(traceback.format_exception(*record.exc_info)) if record.exc_info else ""
            self._destino.append({
                "timestamp": pd.Timestamp.fromtimestamp(record.created).strftime("%d/%m/%Y %H:%M:%S"),
                "origem": record.name,
                "mensagem": record.getMessage(),
                "traceback": tb,
            })
        except Exception:
            self.handleError(record)

class DPPApp(BaseApp):
    def __init__(self):
        cfg = AppConfig(
            app_name="Programa DPP",
            app_version="1.3.0",
            login_subtitle="⚠️ Faça Login com os dados do Siafe-Rio2. ⚠️",
            login_user_label="Usuário (CPF):",
            user_max_length=11,       # Limita a entrada a 11 caracteres (CPF)
            user_digits_only=True,    # Filtra automaticamente para apenas números
            user_exact_length=True    # Habilita o botão apenas com exatos 11 dígitos
        )
        super().__init__(cfg)

        self.siafeVersao = 1   # 1 = Prod | 2 = Beta
        self.DBPath = self.cfg.base_path / "base de dados" / "DPP.db"
        self.ExtratoPath = self.cfg.base_path / "extrato.py"

        self.siafe = Siafe()             # controla o navegador/sessão do siafe
        self.stop_event = False          # vira True quando o usuário cancela a rotina
        self.opcao_selecionada = None    # tipo de contabilização escolhido no combo
        self.retorno_automatico = True   # se True, volta sozinho pra tela anterior ao terminar
        self._falhas_gravacao = []       # (id, num_documento) gerados no siafe que não foram gravados no banco
        self._worker = None              # thread da contabilização em andamento
        self._fechando = False           # vira True quando o programa está encerrando

        self.graph = None                # GraphAPI; definido em __main__ após configurar_log
        self.dev_emails = []             # destinatários do e-mail de erro
        self.teams_webhook = None        # webhook do Teams (opcional)
        self.erros_acumulados = []       # falhas críticas da sessão; resumo enviado ao fechar
        self.caminho_log = None          # log completo da sessão; citado no resumo enviado aos desenvolvedores

        self.show_login_frame(on_success=lambda u, s: self.show_config_frame())

    def _enviar_resumo_erros(self):
        """Envia, uma única vez ao fechar, um resumo dos erros da sessão por e-mail e/ou Teams."""
        # sem graph configurado ou sem erros, não há o que enviar
        if not self.graph or not self.erros_acumulados:
            return

        # Jupiter >= 1.2.4: a própria biblioteca monta o resumo formatado (Teams/e-mail).
        # Em máquinas com versão antiga da biblioteca, segue para o formato anterior logo abaixo.
        if hasattr(self.graph, "enviar_resumo_erros"):
            try:
                self.graph.enviar_resumo_erros(
                    "Programa DPP", self.erros_acumulados,
                    webhook_url=self.teams_webhook, destinatarios=self.dev_emails, caminho_log=self.caminho_log,
                )
            except Exception:
                # se falhar o envio, não deixa isso derrubar o fechamento do app
                logger.error("Falha ao enviar o resumo de erros aos desenvolvedores", exc_info=True)
            return

        total = len(self.erros_acumulados)
        # monta o corpo da mensagem linha a linha
        linhas = [
            "Resumo de erros — Programa DPP",
            f"Usuário: {os.getlogin()}",
            f"Total de erros na sessão: {total}",
        ]
        for i, err in enumerate(self.erros_acumulados, 1):
            linhas.append("")
            linhas.append(f"[{i}] {err['timestamp']} — {err['origem']}")
            linhas.append(err["mensagem"])
            if err["traceback"]:
                linhas.append(err["traceback"].strip())
        mensagem = "\n".join(linhas)
        titulo = f"[DPP] {total} erro(s) na execução"

        try:
            # manda por e-mail e/ou teams, conforme o que estiver configurado
            if self.dev_emails:
                self.graph.enviar_email(titulo=titulo, mensagem=mensagem, destinatarios=self.dev_emails)
            if self.teams_webhook:
                self.graph.enviar_mensagem(self.teams_webhook, f"{titulo}\n\n{mensagem}", self.dev_emails)
        except Exception:
            # se falhar o envio, não deixa isso derrubar o fechamento do app
            logger.error("Falha ao enviar o resumo de erros aos desenvolvedores", exc_info=True)

    def report_callback_exception(self, exc, val, tb):
        """Erros não tratados na interface (Tkinter) — logados e capturados para o resumo."""
        logger.error("Erro não tratado na interface", exc_info=(exc, val, tb))

    # =========================================================================
    # EVENTOS DE NAVEGAÇÃO
    # =========================================================================
    def cancelar_e_voltar(self):
        """Cancela a execução e retorna ao menu de configuração"""
        self.stop_event = True
        self.siafe.cancelar = True       # para o lote por api, que não tem navegador pra fechar
        self.retorno_automatico = False  # a volta ao menu já é feita aqui
        try:
            if self.siafe.driver:
                self.siafe.fechar_driver()
        except: pass
        self.show_config_frame()

    def limpar_recursos(self):
        """Hook para encerramento limpo da aplicação (botão fechar)"""
        self.stop_event = True
        self.siafe.cancelar = True
        try:
            if hasattr(self, 'siafe') and self.siafe.driver:
                self.siafe.fechar_driver()
        except: pass

    def fechar(self):
        """Clique no "X": com lote em andamento, interrompe e espera o envio em curso ser gravado antes de sair"""
        if self._fechando:
            return
        if self._worker and self._worker.is_alive():
            if not self.messagebox_question(
                "Contabilização em andamento",
                "Há uma contabilização em andamento. Deseja interromper e fechar o programa?\n"
                "O programa fecha assim que o documento em envio for concluído.",
            ):
                return
            self._fechando = True
            self.retorno_automatico = False
            self.limpar_recursos()
            logger.info("Aguardando o envio em curso terminar para fechar o programa.")
            self._aguardar_worker_e_sair(time.monotonic() + 120)
        else:
            self._fechando = True
            self._sair()

    def _aguardar_worker_e_sair(self, limite):
        if self._worker.is_alive() and time.monotonic() < limite:
            self.after(500, lambda: self._aguardar_worker_e_sair(limite))
            return
        if self._worker.is_alive():
            logger.error("Programa fechado com a contabilização ainda em andamento; conferir no SIAFE o último documento enviado.")
        elif self._falhas_gravacao:
            _, titulo, mensagem, _ = self._resumo_execucao(None, False, "")
            self.messagebox_error(titulo, mensagem)
        self._sair()

    def _sair(self):
        self._enviar_resumo_erros()  # resumo dos erros acumulados na sessão (se houver)
        self.safe_exit(self.limpar_recursos)

    # =========================================================================
    # TELA DE CONFIGURAÇÃO (MENU PRINCIPAL)
    # =========================================================================
    def show_config_frame(self):
        self.clear_frame()
        self.create_menu()
        self.add_back_button(lambda: self.show_login_frame(on_success=lambda u, s: self.show_config_frame()))
        self._add_logo()

        self.make_header_label("DPP", pady=(10, 5))
        self.make_subtitle_label("Menu Principal", pady=(0, 20))

        # --- ÁREA 1: ATUALIZAÇÃO DE BASE (ETL) ---
        frame_etl = self.make_section_frame()

        self.btn_etl = self.make_primary_button(
            frame_etl,
            text="PROCESSAR EXTRATO",
            command=self.iniciar_extrato_thread
        )
        self.btn_etl.pack(pady=5)

        self.make_primary_button(
            frame_etl, text="BANCO DE DADOS",
            command=lambda: self.mostrar_pendentes_popup("Programa DPP", [1, 2])
        ).pack(pady=5)

        # --- ÁREA 2: CONTABILIZAÇÃO (SIAFE) ---
        frame_contab = self.make_section_frame()

        ctk.CTkLabel(frame_contab, text="Tipo de Contabilização:", font=self.font_bold).pack(pady=(5, 5))
        self.combo_opcoes = ctk.CTkComboBox(
            frame_contab, values=["Guia de Recolhimento"],
            width=250, height=35, command=self.validar_selecao
        )
        self.combo_opcoes.set("Selecione uma opção")
        self.combo_opcoes.pack(pady=5)

        self.btn_contab = self.make_success_button(
            frame_contab,
            text="CONTABILIZAR",
            command=self.iniciar_execucao
        )
        self.btn_contab.pack(pady=20)

        self.btn_contab.configure(state="disabled", fg_color=self.cfg.color_disabled)
        self._add_footer()

    def validar_selecao(self, choice):
        if choice in ["Guia de Recolhimento"]:
            self.btn_contab.configure(state="normal", fg_color=self.cfg.color_success)
            self.opcao_selecionada = choice
        else:
            self.btn_contab.configure(state="disabled", fg_color=self.cfg.color_disabled)

    def iniciar_extrato_thread(self):
        self.btn_etl.configure(state="disabled")
        threading.Thread(target=self.executar_extrato, daemon=True).start()

    def executar_extrato(self):
        subprocess.run(["python", self.ExtratoPath])

    def iniciar_execucao(self):
        if self._fechando:
            return

        # um lote cancelado só para depois do envio em curso; até lá não pode começar outro
        if self._worker and self._worker.is_alive():
            self.messagebox_info("Aguarde", "A contabilização anterior ainda está concluindo o envio em curso. Tente novamente em alguns segundos.")
            return

        self.show_execution_frame(on_cancel=self.cancelar_e_voltar)
        self.stop_event = False
        self.retorno_automatico = True
        self.siafe.cancelar = False
        self._falhas_gravacao = []
        self._worker = threading.Thread(target=self.execucao, daemon=True)
        self._worker.start()

    # =========================================================================
    # BACKEND (CONTABILIZAÇÃO)
    # =========================================================================
    def atualizar_banco(self, id, num_documento, tempo_contab=None):
        """Callback acionado por Siafe a cada documento finalizado"""
        query = '''UPDATE contabilizacoes SET num_documento = ?, usuario_contab = ?, data_hora_contab = ?, tempo_contab = ? WHERE id = ?'''
        for tentativa in range(1, 4):
            try:
                with closing(sqlite3.connect(self.DBPath, timeout=30)) as con, con:
                    con.execute(query, (num_documento, os.getlogin(), str(pd.Timestamp.now()), tempo_contab, id))
                break
            except Exception:
                if tentativa == 3:
                    # o documento já existe no siafe: para o lote, porque o registro segue pendente no banco
                    logger.error(f"{num_documento} gerado no SIAFE, mas não gravado no banco (ID {id}). Gravar manualmente.", exc_info=True)
                    self._falhas_gravacao.append((id, num_documento))
                    self.siafe.cancelar = True
                    return
                time.sleep(2 * tentativa)

        self.registros_processados += 1
        valor_barra = self.registros_processados / self.total_registros

        self.update_progress(valor_barra)

    def _resumo_execucao(self, df, sucesso, tipo_doc):
        """Monta a mensagem final (rótulo, título, mensagem, tipo) conforme o que ficou para trás; None se o usuário cancelou"""
        if self._falhas_gravacao:
            docs = ", ".join(f"{num} (ID {id_})" for id_, num in self._falhas_gravacao)
            return ("Interrompido: falha ao gravar no banco", "Erro",
                    "Não foi possível gravar no banco de dados e a contabilização foi interrompida.\n"
                    f"Documento(s) gerado(s) no SIAFE e não gravado(s): {docs}\n"
                    "Grave o número no banco antes de contabilizar de novo: o lançamento segue pendente e seria duplicado.",
                    "error")

        if not sucesso and self.stop_event:
            return None

        # o gerar_documento marca no próprio df o que ficou para trás
        pendentes = (df["num_documento"].isna() | df["num_documento"].isin(["FALHA", "SEM SALDO"])).sum()
        a_revisar = (df["num_documento"] == "Erro").sum()

        if sucesso and not pendentes and not a_revisar:
            logger.info(">>> Processo concluído com Sucesso! <<<")
            return "Processado... (100%)", "Sucesso", f"{tipo_doc} contabilizadas com sucesso!", "info"

        situacao = "concluído com pendências" if sucesso else "interrompido antes do fim"
        logger.warning(f">>> Processo {situacao}: {pendentes} pendente(s), {a_revisar} a revisar no SIAFE <<<")
        mensagem = f"{tipo_doc}: processo {situacao}."
        if pendentes:
            mensagem += f"\n{pendentes} lançamento(s) não contabilizado(s), que ficam para a próxima execução."
        if a_revisar:
            mensagem += f"\n{a_revisar} lançamento(s) enviado(s) sem número de documento: revisar no SIAFE."
        return "Processado... (100%)" if sucesso else "Interrompido", "Aviso", mensagem, "warning"

    def execucao(self):
        """Lógica central de automação executada em uma Thread separada."""
        try:
            logger.info("Verificando banco de dados.")
            if not self.DBPath.exists():
                logger.error("Banco de dados não encontrado.", exc_info=True)
                return

            with sqlite3.connect(self.DBPath) as con:
                if "Guia de Recolhimento" in self.opcao_selecionada:
                    df = pd.read_sql_query("SELECT * FROM contabilizacoes WHERE num_documento IS NULL AND tipo_id IN (1, 2)", con)
                    dict_map = dicts.dict_map_gr_API
                    documento = self.siafe.gerar_GR_API
                    tipo_doc = "Guia de Recolhimento"
                else:
                    logger.warning("Opção inválida.")
                    return

            if df.empty:
                logger.warning(f"Nenhum lançamento pendente encontrado para {tipo_doc}.")
                self.finalize_progress("Processado... (100%)", "Aviso", "Não há lançamentos pendentes para processar.", "info")
                self.stop_event = True
                return

            logger.info(f"{len(df)} registros encontrados.")
            self.total_registros = len(df)
            self.registros_processados = 0

            self.reset_progress()

            # login via API (sem abrir navegador)
            logado = self.siafe.logar_siafe_API(self.siafeVersao, self._usuario, self._senha)

            if not logado:
                logger.warning("Falha no login. Verifique suas credenciais.")
                self.stop_event = True
                self.retorno_automatico = False
                if hasattr(self, 'siafe') and self.siafe.driver:
                    self.siafe.fechar_driver()

                def fechar_e_voltar():
                    self.finalize_progress(label="Falha no Login")
                    self._usuario = ""
                    self._senha = ""
                    self.show_login_frame(on_success=lambda u, s: self.show_config_frame())
                self.after(0, fechar_e_voltar)
                return

            logger.info("Iniciando Contabilização.")
            # deepcopy pra cada rodada não sujar o dicionário original
            sucesso = self.siafe.gerar_documento(
                funcao=documento,
                df=df,
                dict_map=copy.deepcopy(dict_map),
                callback_sucesso=self.atualizar_banco
            )

            resumo = self._resumo_execucao(df, sucesso, tipo_doc)
            if resumo and not self._fechando:
                self.finalize_progress(*resumo)

        except (NoSuchElementException, SessionNotCreatedException, InvalidSessionIdException):
            if self.stop_event: return
            logger.error("Ocorreu um erro crítico com o navegador.\nPor favor, reinicie o programa.", exc_info=True)
            return

        except Exception:
            if self.stop_event: return
            logger.error("Ocorreu um erro inesperado.", exc_info=True)
            self.messagebox_error("Erro", "Ocorreu um erro inesperado.")

        finally:
            if not self._fechando:
                self.after(0, self.mostrar_pendentes_popup("Programa DPP", [1, 2]))
            if not self.stop_event:
                logger.info("Fechando navegador.")
            try:
                if hasattr(self, 'siafe') and self.siafe.driver:
                    self.siafe.fechar_driver()
            except: pass

            if self.retorno_automatico:
                self.after(5000, self.show_config_frame)
                logger.info("Programa encerrado. Retornando ao menu principal.")

    # =========================================================================
    # POPUP: CONTABILIZAÇÕES PENDENTES
    # =========================================================================
    def mostrar_pendentes_popup(self, programa_nome, tipo_ids):

        # constrói e exibe o popup de consulta ao banco (código em tela_db.py)
        # programa_nome/tipo_ids definem a visão inicial (contabilizados do programa atual)
        construir_tela_db(self, programa_nome, tipo_ids)

if __name__ == "__main__":
    app = DPPApp()

    pasta_erros = Path(__file__).parent / "logs"
    pasta_geral = fr"\\cifs-zone1\tesouro\Programas da SUPCONC\logs\Programa DPP"
    caminho_geral, caminho_erros = configurar_log("Programa DPP", pasta_geral, pasta_erros, callback_interface=app.log)
    app.caminho_log = caminho_geral  # citado no resumo de erros enviado aos desenvolvedores

    # Coleta automática de todo logger.error() (do app e da biblioteca) para o resumo enviado ao fechar
    logging.getLogger("jupiter").addHandler(ColetorErros(app.erros_acumulados))

    # Notificação de erros aos desenvolvedores: credenciais em config.json (gitignored).
    # Se o arquivo faltar/estiver incompleto, a notificação apenas fica desativada.
    try:
        config = json.loads((Path(__file__).parent / "config.json").read_text(encoding="utf-8"))
        app.dev_emails = config.get("desenvolvedores", [])
        app.teams_webhook = config.get("webhook_teams") or None
        # só cria o GraphAPI se todas as credenciais estiverem presentes
        if all(config.get("graph_api", {}).get(k) for k in ("tenant_id", "client_id", "client_secret", "conta_corporativa")):
            app.graph = GraphAPI(**config["graph_api"])
    except Exception:
        logger.warning("Notificação de erros desativada (config.json ausente ou inválido)", exc_info=True)

    # liga o clique no "X" da janela à rotina de fechamento e inicia o loop da interface
    app.protocol("WM_DELETE_WINDOW", app.fechar)
    app.mainloop()
