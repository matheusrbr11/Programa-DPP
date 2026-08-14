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

dictGR108_API = {
  "dataEmissao": "",
  "dataRecolhimento": "",
  "ugEmitenteCodigo": 999900,
  "tipoDocumento": "EXTRA_ORCAMENTARIO",
  "estorno": "false",
  "domicilioBancario": {
    "bancoCodigo": "237",
    "agenciaCodigo": "6898",
    "codigo": "0000000108"
  },
  "detalhamento": {
    "mapaClassificacao": [
      {
      "codigoTipoClassificador": 23,
      "nomeTipoClassificador": "Identificador Exercício Fonte",
      "nomeClassificador": "1 - Recursos do Exercício Corrente",
      "valoresClassificador": [
        "1"
      ]
    },
    {
      "codigoTipoClassificador": 28,
      "nomeTipoClassificador": "Fonte",
      "nomeClassificador": "862 - Recursos de Depósitos de Terceiros",
      "valoresClassificador": [
        "8",
        "62"
      ]
    },
    {
      "codigoTipoClassificador": 24,
      "nomeTipoClassificador": "Fonte RJ",
      "nomeClassificador": "081 - Recursos Não Orçamentários - Depósitos de Diversas Origens",
      "valoresClassificador": [
        "8",
        "62",
        "081"
      ]
    },
    {
      "codigoTipoClassificador": 186,
      "nomeTipoClassificador": "Tipo de Detalhamento de Fonte",
      "nomeClassificador": "0 - Sem Detalhamento",
      "valoresClassificador": [
        "0"
      ]
    },
    {
      "codigoTipoClassificador": 159,
      "nomeTipoClassificador": "Detalhamento de Fonte",
      "nomeClassificador": "000000 - Sem detalhamento - (862.081)",
      "valoresClassificador": [
        "8",
        "62",
        "081",
        "000000"
      ]
    },
    {
      "codigoTipoClassificador": 38,
      "nomeTipoClassificador": "Convênio de Receita",
      "nomeClassificador": "000000 - Convênio não identificado",
      "valoresClassificador": [
        "000000"
      ]
    }
  ],
    "valor": ""
  },
  "itens": [
    {
      "mapaClassificacao": [
         {
          "codigoTipoClassificador": 116,
          "nomeTipoClassificador": "Tipo Patrimonial",
          "nomeClassificador": "Valores Restituíveis (Cauções e Outros)",
          "valoresClassificador": [
            "55"
          ]
        },
        {
          "codigoTipoClassificador": 109,
          "nomeTipoClassificador": "Item Patrimonial",
          "nomeClassificador": "5174 - VENCIMENTOS E SALARIOS NAO RECLAMADOS",
          "valoresClassificador": [
            "5174"
          ]
        },
        {
          "codigoTipoClassificador": 115,
          "nomeTipoClassificador": "Operação Patrimonial",
          "nomeClassificador": "233 - Depósito",
          "valoresClassificador": [
            "233"
          ]
        },
        {
          "codigoTipoClassificador": 81,
          "nomeTipoClassificador": "Ano",
          "nomeClassificador": "2026",
          "valoresClassificador": [
            "2026"
          ]
        }
      ],
      "valor": "",
      "tipoCredor": "CG",
      "codigoCredor": "CG0005038",
      "codigoNomeCredor": "CG0005038 - VENCIMENTOS E SALAR"
    }
  ],
  "processoCodigo": "",
  "dataProcesso": "",
  "observacao": "",
  "contabiliza": "true"
}

dictGR140_API = {
  "dataEmissao": "",
  "dataRecolhimento": "",
  "ugEmitenteCodigo": 999900,
  "tipoDocumento": "ORCAMENTARIO",
  "estorno": "false",
  "domicilioBancario": {
    "bancoCodigo": "237",
    "agenciaCodigo": "6898",
    "codigo": "0000000140"
  },
  "ugOrcamentaria": 999900,
  "detalhamento": {
    "mapaClassificacao": [
      {
      "codigoTipoClassificador": 23,
      "nomeTipoClassificador": "Identificador Exercício Fonte",
      "nomeClassificador": "1 - Recursos do Exercício Corrente",
      "valoresClassificador": [
        "1"
      ]
    },
    {
      "codigoTipoClassificador": 28,
      "nomeTipoClassificador": "Fonte",
      "nomeClassificador": "501 - Outros Recursos não Vinculados",
      "valoresClassificador": [
        "5",
        "01"
      ]
    },
    {
      "codigoTipoClassificador": 24,
      "nomeTipoClassificador": "Fonte RJ",
      "nomeClassificador": "101 - Outros Recursos não Vinculados - Ordinários Não Provenientes de Impostos-Tesouro",
      "valoresClassificador": [
        "5",
        "01",
        "101"
      ]
    },
    {
      "codigoTipoClassificador": 186,
      "nomeTipoClassificador": "Tipo de Detalhamento de Fonte",
      "nomeClassificador": "0 - Sem Detalhamento",
      "valoresClassificador": [
        "0"
      ]
    },
    {
      "codigoTipoClassificador": 159,
      "nomeTipoClassificador": "Detalhamento de Fonte",
      "nomeClassificador": "000000 - Sem detalhamento - (501.101)",
      "valoresClassificador": [
        "5",
        "01",
        "101",
        "000000"
      ]
    },
    {
      "codigoTipoClassificador": 38,
      "nomeTipoClassificador": "Convênio de Receita",
      "nomeClassificador": "000000 - Convênio não identificado",
      "valoresClassificador": [
        "000000"
      ]
    }
  ],
    "valor": ""
  },
  "itens": [
    {
      "mapaClassificacao": [
         {
          "codigoTipoClassificador": 116,
          "nomeTipoClassificador": "Tipo Patrimonial",
          "nomeClassificador": "Dívidas Assumidas pelo Tesouro",
          "valoresClassificador": [
            "258"
          ]
        },
        {
          "codigoTipoClassificador": 109,
          "nomeTipoClassificador": "Item Patrimonial",
          "nomeClassificador": "5688 - Indenização Relativa à Amortização da Dívida Interna",
          "valoresClassificador": [
            "5688"
          ]
        },
        {
          "codigoTipoClassificador": 115,
          "nomeTipoClassificador": "Operação Patrimonial",
          "nomeClassificador": "6304 - Receita com baixa do ativo da divida assumida",
          "valoresClassificador": [
            "6304"
          ]
        },
        {
          "codigoTipoClassificador": 53,
          "nomeTipoClassificador": "Natureza da receita",
          "nomeClassificador": "8311071101 - Receita Intraorçamentária - Amortização de Financiamentos em Geral - Principal",
          "valoresClassificador": [
            "8311071101"
          ]
        }
      ],
      "valor": "",
      "tipoCredor": "PJ",
      "codigoCredor": "33525221000132",
      "codigoNomeCredor": "33525221000132 - Cia Estadual De Habitacao Do Rj"
    }
  ],
  "processoCodigo": "",
  "dataProcesso": "",
  "observacao": "",
  "contabiliza": "true"
}

dict_map_gr_API = {1: dictGR108_API, 2: dictGR140_API}