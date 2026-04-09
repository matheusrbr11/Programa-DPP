# 🏛️ Programa DPP

> Sistema de automação contábil desenvolvido pela **Equipe de Otimização Processual (EOP/SUPCONC)** do **Tesouro do Estado do Rio de Janeiro**.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![Selenium](https://img.shields.io/badge/Selenium-WebDriver-green?logo=selenium)](https://www.selenium.dev/)
[![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-informational)](https://github.com/TomSchimansky/CustomTkinter)
[![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey?logo=sqlite)](https://www.sqlite.org/)
[![Versão](https://img.shields.io/badge/Versão-1.0-orange)](.)

---

## 📋 Sumário

- [Sobre o Projeto](#-sobre-o-projeto)
- [Funcionalidades](#-funcionalidades)
- [Arquitetura](#-arquitetura)
- [Pré-requisitos](#-pré-requisitos)
- [Instalação](#-instalação)
- [Estrutura de Arquivos](#-estrutura-de-arquivos)
- [Como Usar](#-como-usar)
- [Banco de Dados](#-banco-de-dados)
- [Contribuição](#-contribuição)

---

## 📖 Sobre o Projeto

O **Programa DPP** é uma ferramenta de automação desenvolvida para a **Coordenadoria de Controle e Conciliação Bancária (COOCCB)** da Superintendência de Contabilidade e Conciliação (SUPCONC), com o objetivo de automatizar a contabilização de lançamentos bancários originados de **estornos** e **ressarcimentos** recebidos nas contas do Tesouro do Estado do Rio de Janeiro.

O sistema elimina a necessidade de lançamentos manuais no **SIAFE-Rio2**, reduzindo erros operacionais e o tempo gasto em tarefas repetitivas, processando automaticamente as seguintes transferências:

- Devolução de Pagamento de Pessoal 
- Ressarcimento do Contrato de Confissão da Dívida da CEHAB

---

## ✨ Funcionalidades

### 1. Processamento de Extrato Bancário (ETL)
- Seleção de pasta com abertura automática no diretório de extratos do exercício corrente
- Busca automática dos arquivos `.xls` pelo identificador de conta no nome do arquivo
- Leitura e filtragem dos extratos com base em palavras-chave por conta
- Geração automática de observações padronizadas por tipo de lançamento
- Verificação de duplicidade antes da inserção no banco de dados **SQLite**

### 2. Contabilização Automática no SIAFE-Rio2
- Preenchimento automático de todos os campos necessários via automação no navegador
- Suporte ao tipo de documento:
  - **GR** – Guia de Recolhimento (Orçamentária e Extra-orçamentária)
- Registro do número dos documentos contabilizados ao final do processo

### 3. Interface Gráfica (GUI)
- Tela de login com autenticação via CPF e senha do SIAFE-Rio2
- Menu principal com botões para **Processar Extrato** e **Contabilizar**
- Seleção do tipo de contabilização via menu suspenso
- Tela de execução com log em tempo real e barra de progresso
- Acesso rápido ao Manual de Uso (F2) e à tela "Sobre" (F1)

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────┐
│                     exe.py                          │
│            (ponto de entrada / atalho)              │
└─────────────────┬───────────────────────────────────┘
                  │ subprocess
                  ▼
┌─────────────────────────────────────────────────────┐
│                    main.py                          │
│          DPPApp (CustomTkinter + Siafe)             │
│  ┌──────────────┐        ┌────────────────────────┐ │
│  │  GUI / Login │        │  Execução / Progresso  │ │
│  └──────┬───────┘        └────────────┬───────────┘ │
│         │                             │             │
│         ▼                             ▼             │
│  ┌──────────────┐        ┌────────────────────────┐ │
│  │  extrato.py  │        │     jupiter-subtes     │ │
│  │  (ETL/XLS)   │        │   Automação SIAFE-Rio2 │ │
│  └──────┬───────┘        └────────────────────────┘ │
│         │                                           │
│         ▼                                           │
│  ┌──────────────┐                                   │
│  │    DPP.db    │  (SQLite)                         │
│  └──────────────┘                                   │
└─────────────────────────────────────────────────────┘
```

**Fluxo de dados:**

```
Extratos (.xls) → [extrato.py] → tabela contabilizacoes (DPP.db)
                                                    │
                                                [main.py]
                                                    │
                                           SIAFE-Rio2 (Edge)
```

---

## ⚙️ Pré-requisitos

- **Python** 3.10 ou superior
- **Microsoft Edge** instalado (WebDriver compatível com a versão do navegador)
- **Microsoft Edge WebDriver** no PATH do sistema
- Credenciais válidas no **SIAFE-Rio2**

---

## 🚀 Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/dpp.git
cd dpp
```

### 2. Crie e ative um ambiente virtual

```bash
python -m venv env
# Windows
env\Scripts\activate
```

### 3. Instale as dependências

> **Dependências principais:**

| Pacote | Uso |
|---|---|
| `customtkinter` | Interface gráfica |
| `selenium` | Automação web (SIAFE-Rio2) |
| `pandas` | Processamento e transformação dos extratos |
| `xlrd` | Leitura de arquivos `.xls` |
| `Pillow` | Carregamento de imagens na interface |
| `jupiter-subtes` | Biblioteca interna de automação do SIAFE-Rio2 |

### 4. Execute o programa

```bash
python exe.py
```

---

## 📁 Estrutura de Arquivos

```
dpp/
│
├── exe.py                  # Ponto de entrada (usado pelo atalho .exe)
├── main.py                 # Aplicação principal + GUI (DPPApp)
├── extrato.py              # ETL: leitura dos extratos .xls e carga no SQLite
│
├── base de dados/
│   └── DPP.db              # Banco de dados SQLite
│
├── dist/
│   └── exe.exe             # Atalho executável
│
├── img/
│   ├── icon.ico            # Ícone do programa
|   ├── icon2.png           # Ícone do programa em PNG
│   ├── tesouro.png         # Logo do Tesouro RJ
│   └── voltar.png          # Ícone de voltar
│
└── README.md
```

---

## 🖥️ Como Usar

### Passo 1 – Login
Abra o programa pelo atalho ou via `exe.py`. Na tela de login, insira seu **CPF** (usuário) e **senha** do SIAFE-Rio2 e clique em **LOGIN**.

### Passo 2 – Processar Extrato
Na tela principal, clique em **PROCESSAR EXTRATO**. O programa irá:
1. Abrir uma janela de seleção de pasta, iniciando no diretório do exercício corrente
2. Buscar automaticamente os arquivos das contas pelo identificador no nome
3. Filtrar os lançamentos pelas palavras-chave de cada conta
4. Verificar duplicidades e inserir apenas registros novos no banco de dados

> ⚠️ Esta etapa **não realiza contabilizações** no SIAFE. Ela apenas prepara os dados.

### Passo 3 – Contabilizar
Selecione o tipo de contabilização no menu suspenso:
- **Guia de Recolhimento** – Registra os lançamentos no SIAFE

Clique em **CONTABILIZAR**. O programa abrirá o SIAFE-Rio2 e preencherá automaticamente todos os campos para cada lançamento. Ao final, o número dos documentos contabilizados será exibido no log.

---

## 🗄️ Banco de Dados

O arquivo `base de dados/DPP.db` contém a tabela principal de controle dos lançamentos:

### Tabela `contabilizacoes`
Armazena os lançamentos a serem (ou já) contabilizados no SIAFE.

| Coluna | Tipo | Descrição |
|---|---|---|
| `data` | TEXT | Data do lançamento (DD/MM/AAAA) |
| `valor` | REAL | Valor monetário do lançamento |
| `observacao` | TEXT | Descrição gerada automaticamente |
| `num_documento` | TEXT | Número do documento no SIAFE (preenchido após contabilização) |
| `tipo_id` | INTEGER | Identificador do tipo de lançamento (1 ou 2) |
| `usuario` | TEXT | Login do usuário que processou |
| `data_hora` | TEXT | Timestamp do processamento |
| `tempo_contab` | TEXT | Tempo de execução da contabilização |

---

## 🤝 Contribuição

Este projeto é desenvolvido e mantido pela **Equipe de Otimização Processual (EOP)** da **SUPCONC – Tesouro do Estado do Rio de Janeiro**.

Dúvidas, sugestões e reportes de inconsistências operacionais devem ser encaminhados diretamente à equipe. Em caso de mudanças nas premissas operacionais (estrutura dos extratos, roteiros contábeis, contas, etc.), a equipe deve ser notificada para atualização do sistema e do manual de uso.

---

<div align="center">
  <sub>EOP / SUPCONC – Tesouro do Estado do Rio de Janeiro &nbsp;|&nbsp; Versão 1.0 &nbsp;|&nbsp; 09/04/2026</sub>
</div>