from selenium.common.exceptions import NoSuchElementException, SessionNotCreatedException, InvalidSessionIdException
import customtkinter as ctk
import pandas as pd
import subprocess
import threading
import sqlite3
import os

from eop_ui import AppConfig, BaseApp
from jupiter import Siafe

class DPPApp(BaseApp):
    def __init__(self):
        cfg = AppConfig(
            app_name="Programa DPP",
            app_version="1.0.0",
            about_text="Programa DPP\n Versão {app_version} \nDesenvolvido por: EOP / SUPCONC",
            login_subtitle="⚠️ Faça Login com os dados do Siafe-Rio2. ⚠️",
            login_user_label="Usuário (CPF):",
            user_max_length=11,
            user_digits_only=True,
            user_exact_length=True
        )
        super().__init__(cfg)
        
        self.siafeVersao = 1
        self.DBPath = self.cfg.base_path / "base de dados" / "DPP.db"
        self.ExtratoPath = self.cfg.base_path / "extrato.py"

        self.siafe = Siafe()
        self.stop_event = False
        self.opcao_selecionada = None

        self._inicializar_dicionarios()
        
        self.show_login_frame(on_success=lambda u, s: self.show_config_frame())

    # =========================================================================
    # EVENTOS DE NAVEGAÇÃO
    # =========================================================================
    def cancelar_e_voltar(self):
        """Cancela a execução e retorna ao menu de configuração"""
        self.stop_event = True
        try: 
            if self.siafe.driver: 
                self.siafe.fechar_driver()
        except: pass
        self.show_config_frame()
        
    def limpar_recursos(self):
        """Hook para encerramento limpo da aplicação (botão fechar)"""
        self.stop_event = True
        try:
            if hasattr(self, 'siafe') and self.siafe.driver:
                self.siafe.fechar_driver()
        except: pass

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
        self.show_execution_frame(on_cancel=self.cancelar_e_voltar)
        self.stop_event = False
        threading.Thread(target=self.execucao, daemon=True).start()

    # =========================================================================
    # BACKEND (CONTABILIZAÇÃO)
    # =========================================================================
    def atualizar_banco(self, id_registro, num_documento, tempo_contab=None):
        """Callback acionado por Siafe a cada documento finalizado"""
        try:
            with sqlite3.connect(self.DBPath) as con:
                cursor = con.cursor()
                query = '''UPDATE contabilizacoes SET num_documento = ?, tempo_contab = ?, usuario = ?, data_hora = ? WHERE id = ?'''
                cursor.execute(query, (num_documento, tempo_contab, os.getlogin(), str(pd.Timestamp.now()), id_registro))
                con.commit()
                
            self.registros_processados += 1
            valor_barra = self.registros_processados / self.total_registros   
            self.update_progress(valor_barra)
            
        except Exception as e:
            self.log(f"Erro ao atualizar banco ID {id_registro}: {e}")

    def execucao(self):
        """Lógica central de automação executada em uma Thread separada."""
        try:
            self.log("Verificando banco de dados...")
            if not self.DBPath.exists():
                self.log("ERRO: Banco de dados não encontrado.")
                return

            with sqlite3.connect(self.DBPath) as con:
                if "Guia de Recolhimento" in self.opcao_selecionada:
                    df = pd.read_sql_query("SELECT * FROM contabilizacoes WHERE num_documento IS NULL AND tipo_id IN (1, 2)", con)
                    dict_map = self.dict_map_gr
                    metodo_siafe = self.siafe.gerar_documento
                    documento = self.siafe.gerar_GR
                    tipo_doc = "Guia de Recolhimento"
                else:
                    self.log("Opção inválida.")
                    return

            if df.empty:
                self.log(f"Nenhum lançamento pendente encontrado para {tipo_doc}.")
                self.finalize_progress("Processado... (100%)", "Aviso", "Não há lançamentos pendentes para processar.", "info")
                self.stop_event = True
                return

            self.log(f"{len(df)} registros encontrados.")
            self.total_registros = len(df)
            self.registros_processados = 0
            
            self.reset_progress()

            self.siafe.abrir_driver(tempo_wait=30)
            self.log("Iniciando navegador...")
            
            if self.stop_event: return

            self.log("Iniciando Contabilização...")
            if self.siafe.logar_siafe(self.siafeVersao, self._usuario, self._senha):
                sucesso = metodo_siafe(documento, df, dict_map, callback_sucesso=self.atualizar_banco)

                if sucesso:
                    self.log(">>> Processo concluído com Sucesso! <<<")
                    self.finalize_progress("Processado... (100%)", "Sucesso", f"{tipo_doc} contabilizadas com sucesso!", "info")
            else:
                self.log("Falha no login. Verifique suas credenciais.")
                self.stop_event = True
                self.siafe.fechar_driver()
                
                def fechar_e_voltar():
                    self.finalize_progress(label="Falha no Login")
                    self.show_login_frame(on_success=lambda u, s: self.show_config_frame())
                self.after(0, fechar_e_voltar)
                return

        except (NoSuchElementException, SessionNotCreatedException, InvalidSessionIdException) as e:
            if self.stop_event: return
            self.log("Ocorreu um erro crítico com o navegador.\nPor favor, reinicie o programa.")
            raise e

        except Exception as e:
            if self.stop_event: return
            self.log("Ocorreu um erro inesperado.")
            self.messagebox_error("Erro", f"Ocorreu um erro inesperado: {e}")
            
        finally:
            if not self.stop_event:
                self.log("Fechando navegador...")
            try:
                if hasattr(self, 'siafe') and self.siafe.driver:
                    self.siafe.fechar_driver()
            except: pass
                
            self.after(1500, self.show_config_frame)
            self.log("Programa encerrado. Retornando ao menu principal...")

    # =========================================================================
    # DADOS ESTRUTURAIS (DICIONÁRIOS)
    # =========================================================================
    def _inicializar_dicionarios(self):
        self.dictGR108 = {
            "ExtraOrcamentario": True, "TipoDocumento": "Extra-orçamentário", "UG": "999900", 
            "DomicilioBancario": "0000000108", "DomicilioBancarioCompleto": "237 - 6898 - 0000000108",
            "IEF": "1 - Recursos do Exercício Corrente", "Fonte": "862 - Recursos de Depósitos de Terceiros",
            "FonteRJ": "081 - Recursos Não Orçamentários - Depósitos de Diversas Origens", 
            "TipoDetalhamentoFonte": "0 - Sem Detalhamento", "Convenio": "000000 - Convênio não identificado", 
            "TipoPatrimonial": "Valores Restituíveis (Cauções e Outros)", "ItemPatrimonial": "5174 - VENCIMENTOS E SALARIOS NAO RECLAMADOS", 
            "OperacaoPatrimonial": "233 - Depósito", "Ano": "2026", "TipoCredor": "CG", "Credor": "CG0005038",
            }
        
        self.dictGR140 = {
            "ExtraOrcamentario": False, "TipoDocumento": "Orçamentário", "UG": "999900", 
            "DomicilioBancario": "0000000140", "DomicilioBancarioCompleto": "237 - 6898 - 0000000140",
            "IEF": "1 - Recursos do Exercício Corrente", "Fonte": "501 - Outros Recursos não Vinculados",
            "FonteRJ": "101 - Outros Recursos não Vinculados - Ordinários Não Provenientes de Impostos-Tesouro", 
            "TipoDetalhamentoFonte": "0 - Sem Detalhamento", "DetalhamentoFonte": "000000 - Sem detalhamento - (501.101)",
            "Convenio": "000000 - Convênio não identificado", "TipoPatrimonial": "Dívidas Assumidas pelo Tesouro", 
            "ItemPatrimonial": "5688 - Indenização Relativa à Amortização da Dívida Interna", 
            "OperacaoPatrimonial": "6304 - Receita com baixa do ativo da divida assumida", 
            "NaturezaReceita": "8311071101 - Receita Intraorçamentária - Amortização de Financiamentos em Geral - Principal",
            "TipoCredor": "PJ", "Credor": "33525221000132",
            }

        self.dict_map_gr = {1: self.dictGR108, 2: self.dictGR140}


if __name__ == "__main__":
    app = DPPApp()
    app.protocol("WM_DELETE_WINDOW", lambda: app.safe_exit(app.limpar_recursos))
    app.mainloop()