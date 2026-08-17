# 🏛️ Programa DPP

> Sistema de automação contábil desenvolvido pela **Equipe de Otimização Processual (EOP/SUPCONFI)** do **Tesouro do Estado do Rio de Janeiro**.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![Selenium](https://img.shields.io/badge/Selenium-WebDriver-green?logo=selenium)](https://www.selenium.dev/)
[![CustomTkinter](https://img.shields.io/badge/UI-CustomTkinter-informational)](https://github.com/TomSchimansky/CustomTkinter)
[![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey?logo=sqlite)](https://www.sqlite.org/)
[![Versão](https://img.shields.io/badge/Versão-1.3.0-orange)](.)

---

## 📑 Sumário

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

O **Programa DPP** é uma ferramenta de automação desenvolvida para a **Coordenadoria de Conciliação Bancária (COCCB)** da Superintendência de Controles Financeiros (SUPCONFI), com o objetivo de automatizar a contabilização de **Guias de Recolhimento (GR)** referentes aos lançamentos identificados nos extratos bancários das contas 10-8 e 14-0.

O sistema elimina a necessidade de lançamentos manuais no **SIAFE-Rio2**, reduzindo erros operacionais e o tempo gasto em tarefas repetitivas, processando automaticamente os seguintes lançamentos:

- Conta 10-8 — Estorno de Lançamento (extra-orçamentário)
- Conta 14-0 — Liquidação de Cobrança, referente ao ressarcimento do contrato de confissão de dívida da CEHAB (orçamentário)

---

## ✨ Funcionalidades

### 1. Processamento do Extrato (ETL)
- Seleção manual da pasta contendo os extratos bancários (.xls) das contas 10-8 e 14-0
- Localização automática dos arquivos pelo identificador da conta no nome
- Filtragem dos lançamentos por palavra-chave e tratamento dos valores monetários
- Armazenamento estruturado em banco de dados **SQLite** com controle de duplicidades

### 2. Contabilização Automática no SIAFE-Rio2
- Preenchimento automático de todos os campos necessários via automação no navegador
- Geração de **Guias de Recolhimento (GR)** para os lançamentos pendentes das contas 10-8 e 14-0
- Registro do número dos documentos contabilizados ao final do processo

### 3. Interface Gráfica (GUI)
- Tela de login com autenticação via CPF e senha do SIAFE-Rio2
- Menu principal com botões para **Processar Extrato** e **Contabilizar**, além de consulta ao **Banco de Dados**
- Tela de execução com log em tempo real e barra de progresso
- Notificação automática de erros da sessão por e-mail e/ou Microsoft Teams aos desenvolvedores

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────┐
│                       exe.py                            │
│              (ponto de entrada / atalho)                │
└──────────────────┬──────────────────────────────────────┘
                   │ subprocess
                   ▼
┌──────────────────────────────────────────────────────────┐
│                    main.py                               │
│           DPPApp (CustomTkinter + Siafe)                 │
│  ┌────────────────┐        ┌──────────────────────────┐  │
│  │  GUI / Login   │        │   Execução / Progresso   │  │
│  └───────┬────────┘        └────────────┬─────────────┘  │
│          │                              │                │
│          ▼                              ▼                │
│  ┌────────────────┐        ┌──────────────────────────┐  │
│  │   extrato.py   │        │         jupiter          │  │
│  │  (ETL manual)  │        │   Automação SIAFE-Rio2   │  │
│  └───────┬────────┘        └──────────────────────────┘  │
│          │                                               │
│          ▼                                               │
│  ┌────────────────┐                                      │
│  │     DPP.db     │  (SQLite)                            │
│  └────────────────┘                                      │
└──────────────────────────────────────────────────────────┘
```

**Fluxo de dados:**

```
Extratos Bradesco (.xls) → [extrato.py] → filtragem por conta/palavra-chave
                                          │
                          ┌───────────────┴───────────────┐
                          ▼                                ▼
                  tipo_id = 1 (10-8)              tipo_id = 2 (14-0)
                          │                                │
                          └───────────────┬────────────────┘
                                          ▼
                              tabela contabilizacoes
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
git clone https://github.com/matheusrbr11/Programa-DPP.git
cd "Programa DPP"
```

### 2. Crie e ative um ambiente virtual

```bash
python -m venv env
# Windows
env\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

> **Dependências principais:**

| Pacote | Uso |
|---|---|
| `customtkinter` | Interface gráfica |
| `selenium` | Automação web (SIAFE) |
| `pandas` | Processamento e transformação dos extratos |
| `xlrd` | Leitura dos extratos bancários em formato .xls |
| `TesouroEOP-UI` | Biblioteca da EOP/SUPCONC com os componentes de GUI padrão |
| `jupiter-subtes` | Biblioteca da EOP/SUPCONC para automação do SIAFE-Rio2 |

### 4. Execute o programa

```bash
python exe.py
```

---

## 📁 Estrutura de Arquivos

```
programa-dpp/
│
├── exe.py                  # Ponto de entrada (usado pelo atalho .exe)
├── main.py                 # Aplicação principal + GUI (DPPApp)
├── extrato.py               # ETL: leitura dos extratos .xls e carga no SQLite
├── tela_db.py               # Tela de consulta/gestão do banco de dados na GUI
├── dicts.py                 # Dicionários de mapeamento de campos e roteiros contábeis
│
├── base de dados/
│   └── DPP.db               # Banco de dados SQLite
│
├── dist/
│   └── DPP.exe              # Executável .exe
│
├── img/
│   ├── icon.ico              # Ícone do programa
│   ├── icon2.png             # Ícone do programa em PNG
│   ├── tesouro.png           # Logo do Tesouro RJ
│   └── voltar.png            # Ícone de voltar
│
├── requirements.txt          # Dependências do projeto
├── .gitignore
└── README.md
```

---

## 🖥️ Como Usar

### Passo 1 — Login
Abra o programa pelo atalho ou via `exe.py`. Na tela de login, insira seu **CPF** (usuário) e **senha** do SIAFE-Rio2 e clique em **LOGIN**.

### Passo 2 — Processar Extrato
Na tela principal, clique em **PROCESSAR EXTRATO**. O programa irá:
1. Abrir uma janela para seleção da pasta onde estão os extratos bancários
2. Localizar automaticamente os arquivos das contas 10-8 e 14-0 pelo identificador no nome
3. Filtrar os lançamentos de estorno (10-8) e liquidação de cobrança (14-0)
4. Verificar duplicidades e carregar os novos lançamentos no banco de dados

> ⚠️ Esta etapa **não realiza contabilizações** no SIAFE. Ela apenas prepara os dados.

### Passo 3 — Contabilizar
Selecione o tipo de contabilização no menu suspenso (**Guia de Recolhimento**) e clique em **CONTABILIZAR**. O programa abrirá o SIAFE-Rio2 e preencherá automaticamente todos os campos para cada lançamento pendente. Ao final, o número dos documentos contabilizados será exibido no log e atualizado no banco de dados.

### Passo 4 — Consultar Banco de Dados
Clique em **BANCO DE DADOS** para abrir o popup de consulta, alternando entre lançamentos **pendentes** (todos os programas) e **contabilizados** (Programa DPP).

---

## 🗃️ Banco de Dados

O arquivo `base de dados/DPP.db` contém a tabela principal utilizada pelo programa:

### Tabela `contabilizacoes`
Armazena os lançamentos a serem (ou já) contabilizados no SIAFE.

| Coluna | Tipo | Descrição |
|---|---|---|
| `data` | TEXT | Data do lançamento (DD/MM/AAAA) |
| `valor` | TEXT | Valor monetário do lançamento |
| `observacao` | TEXT | Descrição do lançamento |
| `num_documento` | TEXT | Número do documento no SIAFE (preenchido após contabilização) |
| `tipo_id` | INTEGER | Identificador do tipo de lançamento (1 ou 2) |
| `usuario_inclusao` | TEXT | Login do usuário que processou |
| `data_hora_inclusao` | TEXT | Horário do processamento (AAAA-MM-DD HH:MM:SS) |
| `usuario_contab` | TEXT | Login do usuário que contabilizou |
| `data_hora_contab` | TEXT | Horário de contabilização (AAAA-MM-DD HH:MM:SS) |
| `tempo_contab` | TEXT | Tempo de execução da contabilização |

---

## 🤝 Contribuição

Este projeto é desenvolvido e mantido pela **Equipe de Otimização Processual (EOP)** da **SUPCONFI — Tesouro do Estado do Rio de Janeiro**.

Dúvidas, sugestões e reportes de inconsistências operacionais devem ser encaminhados diretamente à equipe. Em caso de mudanças nas premissas operacionais (estrutura dos extratos, roteiros contábeis, contas, etc.), a equipe deve ser notificada para atualização do sistema.

---

<div align="center">
  <sub>EOP / SUPCONC — Tesouro do Estado do Rio de Janeiro &nbsp;|&nbsp; Versão 1.3.0 &nbsp;|&nbsp; 17/08/2026</sub>
</div>
