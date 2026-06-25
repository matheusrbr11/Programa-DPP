# =========================================================================
# DADOS ESTRUTURAIS (DICIONÁRIOS)
# =========================================================================
dictGR108 = {
    "ExtraOrcamentario": True, 
    "TipoDocumento": "Extra-orçamentário", 
    "UG": "999900", 
    "DomicilioBancario": "0000000108", 
    "DomicilioBancarioCompleto": "237 - 6898 - 0000000108",
    "IEF": "1 - Recursos do Exercício Corrente", 
    "Fonte": "862 - Recursos de Depósitos de Terceiros",
    "FonteRJ": "081 - Recursos Não Orçamentários - Depósitos de Diversas Origens", 
    "TipoDetalhamentoFonte": "0 - Sem Detalhamento", 
    "Convenio": "000000 - Convênio não identificado", 
    "TipoPatrimonial": "Valores Restituíveis (Cauções e Outros)", 
    "ItemPatrimonial": "5174 - VENCIMENTOS E SALARIOS NAO RECLAMADOS", 
    "OperacaoPatrimonial": "233 - Depósito", 
    "Ano": "2026", 
    "TipoCredor": "CG", 
    "Credor": "CG0005038"
    }

dictGR140 = {
    "ExtraOrcamentario": False, 
    "TipoDocumento": "Orçamentário", 
    "UG": "999900", 
    "DomicilioBancario": "0000000140", 
    "DomicilioBancarioCompleto": "237 - 6898 - 0000000140",
    "IEF": "1 - Recursos do Exercício Corrente", 
    "Fonte": "501 - Outros Recursos não Vinculados",
    "FonteRJ": "101 - Outros Recursos não Vinculados - Ordinários Não Provenientes de Impostos-Tesouro", 
    "TipoDetalhamentoFonte": "0 - Sem Detalhamento", 
    "DetalhamentoFonte": "000000 - Sem detalhamento - (501.101)",
    "Convenio": "000000 - Convênio não identificado", 
    "TipoPatrimonial": "Dívidas Assumidas pelo Tesouro", 
    "ItemPatrimonial": "5688 - Indenização Relativa à Amortização da Dívida Interna", 
    "OperacaoPatrimonial": "6304 - Receita com baixa do ativo da divida assumida", 
    "NaturezaReceita": "8311071101 - Receita Intraorçamentária - Amortização de Financiamentos em Geral - Principal",
    "TipoCredor": "PJ", 
    "Credor": "33525221000132"
    }

dict_map_gr = {1: dictGR108, 2: dictGR140}