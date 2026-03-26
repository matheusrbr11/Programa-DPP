"""
Módulo de Processamento de Extrato (ETL) - Estornos
===================================================

Este script realiza a leitura de arquivos de extrato bancário (formato .xls),
filtra especificamente os lançamentos de ESTORNO DE LANCAMENTO e persiste os 
dados válidos em um banco de dados SQLite.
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

def processar_arquivo_xls(caminho_arquivo):
    """
    Lê e processa um arquivo Excel de extrato bancário.
    Aplica o filtro para manter apenas as linhas referentes a ESTORNO DE LANCAMENTO.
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
    
    # Procura colunas chaves
    coluna_lancamento = [c for c in df.columns if 'Lançamento' in c]
    coluna_credito = [c for c in df.columns if 'Crédito' in c]
    
    if not coluna_lancamento or not coluna_credito:
        messagebox.showerror("Erro", f"Colunas 'Lançamento' ou 'Crédito' não encontradas.\nColunas lidas: {list(df.columns)}")
        return pd.DataFrame()
        
    lancamento = coluna_lancamento[0]
    credito = coluna_credito[0]

    # Garante que 'Lançamento' seja string
    df[lancamento] = df[lancamento].astype(str)
    
    # Filtro principal: Busca por "ESTORNO DE LANCAMENTO"
    palavra_chave = df[lancamento].str.contains("ESTORNO DE LANCAMENTO", case=False, na=False)
    
    df_filtrado = df[palavra_chave].copy()
    colunas_processadas = []

    for index, row in df_filtrado.iterrows():
        data_lancamento = row['Data']
        observacao = row[lancamento]
        valor_bruto = row[credito]
        
        valor_float = 0.0
        if not (pd.isna(valor_bruto) or valor_bruto == ''):
            if isinstance(valor_bruto, (int, float)):
                valor_float = float(valor_bruto)
            else:
                try:
                    limpo = str(valor_bruto).replace('.', '').replace(',', '.')
                    valor_float = float(limpo)
                except ValueError:
                    valor_float = 0.0
        
        if valor_float <= 0:
            continue
        
        item = {
            'data': data_lancamento,
            'valor': valor_float,
            'observacao': observacao,
            'tipo_id': 1
        }
        colunas_processadas.append(item)

    return pd.DataFrame(colunas_processadas)

def carregar_no_banco_de_dados(df_novos):
    """
    Insere novos registros no banco de dados SQLite, impedindo duplicidade.
    """
    if df_novos.empty:
        return 0

    try:
        con = sqlite3.connect(DB_PATH)
        cursor = con.cursor()
        
        # 1. Carrega dados existentes para verificar duplicidade
        query_check = "SELECT data, valor, observacao, tipo_id FROM contabilizacoes"
        try:
            df_db = pd.read_sql_query(query_check, con)
        except sqlite3.OperationalError:
            df_db = pd.DataFrame()
        
        # Padroniza tipos para comparação
        if not df_db.empty:
            df_db['valor'] = df_db['valor'].astype(float).round(2)
            df_db['tipo_id'] = df_db['tipo_id'].astype(int)
            df_db['in_db'] = True
        
        # Prepara df_novos para comparação
        df_novos['valor'] = df_novos['valor'].astype(float).round(2)
        df_novos['tipo_id'] = df_novos['tipo_id'].astype(int)
        
        # 2. Verifica Duplicidade (Left Join)
        key_columns = ['data', 'valor', 'observacao', 'tipo_id']
        
        if not df_db.empty:
            df_merged = pd.merge(df_novos, df_db[key_columns + ['in_db']], on=key_columns, how='left')
            df_final = df_merged[df_merged['in_db'].isna()].copy()
        else:
            df_final = df_novos.copy()
            
        if df_final.empty:
            con.close()
            return 0 
        
        # 3. Inserção
        user = os.getlogin()
        data_hora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        insercoes_feitas = 0

        for index, row in df_final.iterrows():
            tipo_id_atual = int(row['tipo_id'])
            
            cursor.execute(
                '''
                INSERT INTO contabilizacoes (data, valor, observacao, num_documento, tipo_id, usuario, data_hora, tempo_contab)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', 
                [row['data'], row['valor'], row['observacao'], None, tipo_id_atual, user, data_hora, None]
            )
            insercoes_feitas += 1
            
        con.commit()
        con.close()
        return insercoes_feitas

    except Exception as e:
        messagebox.showerror("Erro", f"Erro no Banco de Dados: {e}")
        return 0

def main():
    """
    Função principal de entrada (Entry Point).
    """
    root = tkinter.Tk()
    root.withdraw()
    
    # Caminho original restaurado
    caminho_inicial = Path(fr"\\cifs-zone1\tesouro\00 SUBFIN\SUCOMF\COCCB\EXTRATOS BRADESCO DIARIO\{datetime.date.today().year}")
    
    while True:
        try:
            arquivo_selecionado = filedialog.askopenfilename(
                initialdir=caminho_inicial,
                title="Selecione o Extrato da conta 10-8.",
                filetypes=(
                    ("Planilha Excel", "*.xls"),
                    ("Todos os arquivos", "*.*")
                )
            )

            if not arquivo_selecionado:
                resposta = messagebox.askretrycancel(
                    "Atenção", 
                    "Nenhum arquivo foi selecionado.\nPor favor, selecione um arquivo."
                )
                if not resposta:
                    root.destroy()
                    return 
            else:
                break

        except Exception as e:
            messagebox.showerror("Erro", f"Erro na seleção de arquivo: {e}")
            root.destroy()
            return

    try:
        df_processado = processar_arquivo_xls(arquivo_selecionado)

        if df_processado is None or df_processado.empty:
            messagebox.showinfo("Info", "Nenhum estorno novo encontrado no extrato ou arquivo vazio.")
            return
        
        qtd_inserida = carregar_no_banco_de_dados(df_processado)
        
        if qtd_inserida == 0:
            messagebox.showinfo("Info", "Todos os estornos desse extrato já foram processados anteriormente.")
        else:
            messagebox.showinfo(
                "Sucesso",
                f"Documentos processados com sucesso!\n"
                f"Novos estornos inseridos: {qtd_inserida}"
            )

    except Exception as e:
        messagebox.showerror("Erro", f"Erro na leitura do arquivo: {e}")
    
    finally:
        if root:
            root.destroy()

if __name__ == "__main__":
    main()