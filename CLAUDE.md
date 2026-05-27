# rag-docs

## O que este projeto faz
Sistema RAG (Retrieval-Augmented Generation) que lê PDFs de uma pasta, cria embeddings, armazena num banco vetorial local com ChromaDB e responde perguntas sobre o conteúdo usando Llama 3.2 via Ollama — 100% local, sem custo de API.

## Problema de negócio que resolve
45% das empresas brasileiras têm conhecimento crítico preso em PDFs, manuais e contratos que ninguém consegue acessar rapidamente. Este sistema transforma documentos estáticos em bases de conhecimento consultáveis por linguagem natural.

## Stack
- Python 3.14
- chromadb (banco vetorial local)
- sentence-transformers (embeddings)
- pypdf2 (leitura de PDFs)
- ollama (LLM local — Llama 3.2)
- rich (interface no terminal)

## Padrões de código
- Comentários em português
- Funções pequenas com responsabilidade única
- Sempre mostrar qual trecho do documento foi usado na resposta

## Comandos
- Indexar PDFs: python indexer.py
- Fazer perguntas: python query.py "sua pergunta aqui"
- Instalar dependências: pip install -r requirements.txt
