# rag-docs

> Sistema RAG local que transforma PDFs em bases de conhecimento consultáveis por linguagem natural — sem custo de API, sem dados na nuvem.

---

## O problema de negócio

**45% das empresas brasileiras têm conhecimento crítico preso em PDFs.**

Manuais de RH, contratos, políticas internas, relatórios técnicos — documentos que ninguém consegue acessar rapidamente. A busca tradicional exige saber a palavra exata. Perguntas em linguagem natural simplesmente não funcionam.

Este projeto resolve isso: você faz uma pergunta em português, o sistema encontra os trechos relevantes e o modelo de linguagem entrega uma resposta fundamentada, citando a fonte.

---

## Como funciona (RAG em 3 passos)

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  1. INDEXAR          2. BUSCAR              3. RESPONDER        │
│                                                                 │
│  PDF → chunks   →   pergunta → embedding   →  contexto + LLM   │
│        ↓              ↓                        ↓               │
│     embeddings     top-3 chunks              resposta          │
│        ↓            similares               fundamentada       │
│     ChromaDB                                                    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**Passo 1 — Indexação (`indexer.py`)**
Cada PDF é lido, dividido em chunks de 500 caracteres com sobreposição de 50, transformado em vetores numéricos (embeddings) pelo modelo `all-MiniLM-L6-v2` e armazenado no ChromaDB local.

**Passo 2 — Busca semântica**
A pergunta do usuário é convertida no mesmo espaço vetorial. O ChromaDB encontra os 3 chunks com maior similaridade cosseno — sem precisar da palavra exata, apenas do significado.

**Passo 3 — Resposta fundamentada**
Os chunks recuperados viram contexto de um prompt para o Llama 3.2 (via Ollama). O modelo responde em português usando apenas o que está nos documentos, citando qual trecho foi usado.

---

## Tecnologias

| Componente | Tecnologia | Função |
|---|---|---|
| Embeddings | `sentence-transformers` · `all-MiniLM-L6-v2` | Converte texto em vetores de 384 dimensões |
| Banco vetorial | `ChromaDB` (local) | Armazena e busca embeddings por similaridade |
| LLM | `Llama 3.2` via `Ollama` | Gera a resposta em linguagem natural |
| Leitura de PDF | `PyPDF2` | Extrai texto página a página |
| Interface | `rich` | Terminal com painéis, tabelas e barra de progresso |
| Runtime | Python 3.14 · 100% local | Sem API externa, sem custo por token |

---

## Instalação

**Pré-requisitos:** Python 3.10+, [Ollama](https://ollama.com) instalado e rodando.

```bash
# 1. Clone o repositório
git clone <url-do-repo>
cd rag-docs

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Baixe o modelo de linguagem
ollama pull llama3.2
```

---

## Como usar

### Preparação (primeira vez)

```bash
# Gera o PDF de exemplo com políticas de RH fictícias
python create_sample_pdf.py

# Indexa todos os PDFs da pasta docs/
python indexer.py
```

```
       RAG-Docs Indexer
Inicializando modelo de embeddings...
Encontrados 1 PDF(s) para indexar.
  Processando: exemplo.pdf ████████████████████ 100%
Indexação concluída! 10 chunks armazenados.
```

> Para usar seus próprios documentos: coloque PDFs em `docs/` e rode `python indexer.py` novamente.

### Fazendo perguntas

```bash
python query.py "sua pergunta aqui"
```

---

## Exemplo real

**Pergunta:** `Como funciona o home office?`

```
┌────────────────────────── Resposta ──────────────────────────────┐
│                                                                  │
│  A TechBrasil adota o modelo híbrido de trabalho e permite até   │
│  dois dias por semana em regime de home office para              │
│  colaboradores que exercem funções compatíveis com o trabalho    │
│  remoto. Para fazer jus ao benefício, o colaborador deve manter  │
│  o mesmo nível de produtividade e disponibilidade durante todo   │
│  o horário de trabalho. Além disso, a empresa concede um         │
│  auxílio mensal de R$ 150,00 para custeio parcial de internet    │
│  residencial e disponibiliza em regime de comodato um kit        │
│  ergonômico composto por suporte para notebook, teclado e mouse. │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘

              Fontes Utilizadas
┌──────────┬─────────────┬───────┬──────────────┐
│ Trecho   │ Arquivo     │ Chunk │ Similaridade │
├──────────┼─────────────┼───────┼──────────────┤
│ 1        │ exemplo.pdf │     2 │       66.7%  │
│ 2        │ exemplo.pdf │     6 │       51.4%  │
│ 3        │ exemplo.pdf │     1 │       49.2%  │
└──────────┴─────────────┴───────┴──────────────┘
```

O chunk 2 foi recuperado com **66.7% de similaridade** — o sistema identificou o trecho correto sem precisar da palavra exata "home office" na indexação.

---

## Estrutura do projeto

```
rag-docs/
├── docs/                    # PDFs a indexar (adicione os seus aqui)
│   └── exemplo.pdf
├── .chromadb/               # Banco vetorial local (gerado automaticamente)
├── indexer.py               # Pipeline de indexação: PDF → chunks → embeddings → ChromaDB
├── query.py                 # Pipeline de consulta: pergunta → busca → Ollama → resposta
├── create_sample_pdf.py     # Gera PDF de exemplo com políticas de RH fictícias
├── requirements.txt
└── CLAUDE.md
```

---

## Outras perguntas para testar

```bash
python query.py "Quantos dias de férias os funcionários têm?"
python query.py "Qual o valor do vale-refeição?"
python query.py "Quantos dias de licença paternidade?"
python query.py "Como funciona o banco de horas?"
```

---

## Limitações conhecidas

- PDFs baseados em imagem (escaneados) não têm texto extraível — apenas PDFs com texto nativo funcionam.
- O Ollama precisa estar rodando localmente (`ollama serve`) antes de executar `query.py`.
- A primeira execução do indexer faz download do modelo `all-MiniLM-L6-v2` (~80 MB).
