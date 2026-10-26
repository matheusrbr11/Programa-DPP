"""
Módulo de Processamento de Extrato (ETL) - Estornos e Liquidações
==================================================================

Este script realiza a leitura de dois arquivos de extrato bancário (formato .xls),
aplica regras de filtragem por palavra-chave e persiste os dados válidos em um
banco de dados SQLite.

Contas processadas:
    - Conta 10-8: filtra lançamentos de ESTORNO DE LANCAMENTO  (tipo_id = 1)
    - Conta 14-0: filtra lançamentos de LIQUIDACAO DE COBRANCA (tipo_id = 2)

Funcionalidades:
    - Seleção de pasta e busca automática dos extratos pelo número da conta no nome.
    - Leitura de planilhas Excel ignorando linhas irrelevantes.
    - Filtragem de linhas baseada em palavras-chave por conta.
    - Verificação de duplicidade antes da inserção no banco de dados.

Dependências:
    - pandas: Manipulação de dados tabulares.
    - sqlite3: Interação com o banco de dados local 'DPP.db'.
    - xlrd: Leitura de arquivos .xls antigos.
"""

from tkinter import messagebox, filedialog
from pathlib import Path
import pandas as pd
import datetime
import warnings
import sqlite3
import tkinter
import sys
import os

# Suprimir avisos de versão/formato do Excel
warnings.simplefilter("ignore")

# --- CONFIGURAÇÃO DO AMBIENTE ---
project_root_directory = Path(__file__).parent
sys.path.insert(0, str(project_root_directory))

DB_PATH = project_root_directory / "base de dados/DPP.db"

# --- LÓGICA DE PROCESSAMENTO ---

def processar_arquivo_xls(caminho_arquivo, palavra_chave, tipo_id):
    """
    Lê e processa um arquivo Excel de extrato bancário, aplicando filtragem por palavra-chave.

    A função procura por colunas específicas ('Lançamento', 'Crédito'), converte tipos de dados
    e filtra apenas os lançamentos cuja descrição contenha a palavra-chave informada.

    Args:
        caminho_arquivo (str): O caminho absoluto para o arquivo .xls a ser processado.
        palavra_chave   (str): Termo a ser buscado na coluna de lançamento.
        tipo_id         (int): Identificador numérico da regra de contabilização.

    Returns:
        pd.DataFrame: Um DataFrame contendo as colunas:
            - 'data': Data do lançamento.
            - 'valor': Valor financeiro tratado.
            - 'observacao': Descrição do lançamento.
            - 'tipo_id': Identificador numérico da regra de contabilização.
            Retorna um DataFrame vazio em caso de erro de leitura ou falta de colunas obrigatórias.
    """
    try:
        df = pd.read_excel(caminho_arquivo, skiprows=8)
    except ImportError:
        messagebox.showerror("Erro", "A biblioteca 'xlrd' necessária para ler XLS antigos não está instalada.\nInstale com: pip install xlrd")
        return pd.DataFrame()
    except Exception as e:
        messagebox.showerror("Erro", f"Erro ao ler o arquivo Excel:\n{e}")
        return pd.DataFrame()

    # Identificação das colunas
    df.columns = [str(c).strip() for c in df.columns]

    # Procura colunas chave
    coluna_lancamento = [c for c in df.columns if 'Lançamento' in c]
    coluna_credito    = [c for c in df.columns if 'Crédito'    in c]

    if not coluna_lancamento or not coluna_credito:
        messagebox.showerror("Erro", f"Colunas 'Lançamento' ou 'Crédito' não encontradas.\nColunas lidas: {list(df.columns)}")
        return pd.DataFrame()

    lancamento = coluna_lancamento[0]
    credito    = coluna_credito[0]

    # Garante que 'Lançamento' seja string
    df[lancamento] = df[lancamento].astype(str)

    # Filtro principal pela palavra-chave da conta
    mascara     = df[lancamento].str.contains(palavra_chave, case=False, na=False)
    df_filtrado = df[mascara].copy()

    colunas_processadas = []

    for index, row in df_filtrado.iterrows():
        data_lancamento = row['Data']
        observacao      = row[lancamento]
        valor_bruto     = row[credito]

        valor_float = 0.0
        if not (pd.isna(valor_bruto) or valor_bruto == ''):
            if isinstance(valor_bruto, (int, float)):
                valor_float = float(valor_bruto)
            else:
                try:
                    limpo       = str(valor_bruto).replace('.', '').replace(',', '.')
                    valor_float = float(limpo)
                except ValueError:
                    valor_float = 0.0

        if valor_float <= 0:
            continue

        # Observações
        match tipo_id:
            case 1:
                observacao_final = observacao
            case 2:
                observacao_final = "RECURSO REFERENTE AO RESSARCIMENTO DO CONTRATO DE CONFISSÃO DE DIVIDA DA CEHAB"

        item = {
            'data':       data_lancamento,
            'valor':      valor_float,
            'observacao': observacao_final,
            'tipo_id':    tipo_id,
        }
        colunas_processadas.append(item)

    return pd.DataFrame(colunas_processadas)


def carregar_no_banco_de_dados(df_novos):
    """
    Insere novos registros no banco de dados SQLite, impedindo duplicidade.

    Realiza uma comparação entre os dados processados e os dados já existentes no banco
    utilizando uma estratégia de 'Left Join' nas chaves: data, valor, observacao e tipo_id.
    Apenas registros que não possuem correspondência no banco são inseridos.

    Args:
        df_novos (pd.DataFrame): DataFrame contendo os dados processados prontos para inserção.

    Returns:
        int: O número de registros efetivamente inseridos no banco de dados.
             Retorna 0 se o DataFrame estiver vazio ou ocorrer erro de conexão.
    """
    if df_novos.empty:
        return 0

    try:
        con    = sqlite3.connect(DB_PATH)
        cursor = con.cursor()

        # 1. Carrega dados existentes para verificar duplicidade
        query_check = "SELECT data, valor, observacao, tipo_id FROM contabilizacoes WHERE tipo_id IN (1, 2)"
        try:
            df_db = pd.read_sql_query(query_check, con)
        except sqlite3.OperationalError:
            df_db = pd.DataFrame()

        # Padroniza tipos para comparação
        if not df_db.empty:
            df_db['valor']   = df_db['valor'].astype(float).round(2)
            df_db['tipo_id'] = df_db['tipo_id'].astype(int)
            df_db['in_db']   = True

        # Prepara df_novos para comparação
        df_novos = df_novos.copy()
        df_novos['valor']   = df_novos['valor'].astype(float).round(2)
        df_novos['tipo_id'] = df_novos['tipo_id'].astype(int)

        # 2. Verifica Duplicidade (Left Join)
        key_columns = ['data', 'valor', 'observacao', 'tipo_id']

        if not df_db.empty:
            df_merged = pd.merge(df_novos, df_db[key_columns + ['in_db']], on=key_columns, how='left')
            df_final  = df_merged[df_merged['in_db'].isna()].copy()
        else:
            df_final = df_novos.copy()

        if df_final.empty:
            con.close()
            return 0

        # 3. Inserção
        user      = os.getlogin()
        data_hora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        insercoes_feitas = 0

        for index, row in df_final.iterrows():
            tipo_id_atual = int(row['tipo_id'])

            cursor.execute('''
                INSERT INTO contabilizacoes (data, valor, observacao, num_documento, tipo_id, usuario_inclusao, data_hora_inclusao)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', [row['data'], row['valor'], row['observacao'], None, tipo_id_atual, user, data_hora])
            insercoes_feitas += 1

        con.commit()
        con.close()
        return insercoes_feitas

    except Exception as e:
        messagebox.showerror("Erro", f"Erro no Banco de Dados: {e}")
        return 0


def main():
    """
    Função principal de entrada (Entry Point) para execução manual do script.

    Fluxo de Execução:
    1. Abre uma janela de diálogo para seleção da pasta onde estão os extratos.
    2. Busca automaticamente os arquivos das contas 10-8 e 14-0 pelo identificador no nome.
    3. Processa os extratos encontrados e concatena os resultados em um único DataFrame.
       Se apenas um dos extratos existir, processa esse e avisa que o outro não foi encontrado
       (só há erro se nenhum dos dois for encontrado).
    4. Chama `carregar_no_banco_de_dados` para persistência.
    5. Exibe uma única mensagem de sucesso, aviso ou erro ao usuário via `messagebox`.
    """
    root = tkinter.Tk()
    root.withdraw()

    caminho_inicial = Path(fr"\\cifs-zone1\tesouro\00 SUBFIN\SUCOMF\COCCB\EXTRATOS BRADESCO DIARIO\{datetime.date.today().year}")

    try:
        while True:
            try:
                pasta_selecionada = filedialog.askdirectory(
                    initialdir=caminho_inicial,
                    title="Selecione a pasta onde estão os extratos."
                )

                if not pasta_selecionada:
                    resposta = messagebox.askretrycancel(
                        "Atenção",
                        "Nenhuma pasta foi selecionada.\nPor favor, selecione uma pasta."
                    )
                    if not resposta:
                        root.destroy()
                        return
                else:
                    break

            except Exception as e:
                messagebox.showerror("Erro", f"Erro na seleção de pasta: {e}")
                root.destroy()
                return

        pasta = Path(pasta_selecionada)

        arquivos_108 = list(pasta.glob("*10-8*.xls"))
        arquivos_140 = list(pasta.glob("*14-0*.xls"))

        if not arquivos_108 and not arquivos_140:
            messagebox.showerror("Erro", "Nenhum extrato foi encontrado na pasta selecionada.")
            return

        avisos = []
        dataframes = []

        if arquivos_108:
            dataframes.append(processar_arquivo_xls(arquivos_108[0], "ESTORNO DE LANCAMENTO", 1))
        else:
            avisos.append("Extrato da 10-8 não foi encontrado na pasta selecionada.")

        if arquivos_140:
            dataframes.append(processar_arquivo_xls(arquivos_140[0], "LIQUIDACAO DE COBRANCA", 2))
        else:
            avisos.append("Extrato da 14-0 não foi encontrado na pasta selecionada.")

        texto_avisos = ("\n\nAtenção:\n" + "\n".join(avisos)) if avisos else ""

        df_processado = pd.concat(dataframes, ignore_index=True)

        if df_processado.empty:
            messagebox.showinfo("Info", "Nenhum lançamento novo encontrado ou arquivos vazios." + texto_avisos)
            return

        qtd_inserida = carregar_no_banco_de_dados(df_processado)

        if qtd_inserida == 0:
            messagebox.showinfo("Info", "Todos os documentos dos extratos já foram processados anteriormente." + texto_avisos)
        else:
            messagebox.showinfo(
                "Sucesso",
                f"Documentos processados com sucesso!\n"
                f"Novos lançamentos inseridos: {qtd_inserida}" + texto_avisos
            )

    except Exception as e:
        messagebox.showerror("Erro", f"Erro na leitura do arquivo Excel: {e}")

    finally:
        if root:
            root.destroy()


if __name__ == "__main__":
    main()