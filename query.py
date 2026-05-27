import logging
import sys

import chromadb
import ollama
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from sentence_transformers import SentenceTransformer

# Silencia logs verbosos das bibliotecas
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("chromadb").setLevel(logging.ERROR)

console = Console()


def obter_colecao(caminho_db: str = ".chromadb") -> chromadb.Collection:
    cliente = chromadb.PersistentClient(path=caminho_db)
    colecao = cliente.get_or_create_collection(
        name="documentos",
        metadata={"hnsw:space": "cosine"},
    )
    return colecao


def buscar_chunks_relevantes(
    pergunta: str,
    colecao: chromadb.Collection,
    modelo: SentenceTransformer,
    top_k: int = 3,
) -> dict:
    # O embedding da pergunta deve usar o mesmo modelo do indexer
    vetor = modelo.encode([pergunta]).tolist()
    resultados = colecao.query(
        query_embeddings=vetor,
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
    return resultados


def montar_contexto(resultados: dict) -> str:
    documentos = resultados["documents"][0]
    metadados = resultados["metadatas"][0]
    partes = []
    for i, (doc, meta) in enumerate(zip(documentos, metadados), start=1):
        cabecalho = f"[Trecho {i} - {meta['arquivo']}, chunk {meta['chunk_index']}]"
        partes.append(f"{cabecalho}\n{doc}")
    return "\n\n".join(partes)


def construir_prompt(pergunta: str, contexto: str) -> str:
    return f"""Você é um assistente especializado em políticas internas de empresa.
Use APENAS as informações fornecidas no contexto abaixo para responder à pergunta.
Se a resposta não estiver no contexto, diga "Não encontrei essa informação nos documentos disponíveis."
Responda sempre em português brasileiro.

CONTEXTO:
{contexto}

PERGUNTA: {pergunta}

RESPOSTA:"""


def consultar_llm(prompt: str, modelo_llm: str = "llama3.2") -> str:
    resposta = ollama.chat(
        model=modelo_llm,
        messages=[{"role": "user", "content": prompt}],
    )
    # Suporta ChatResponse (objeto) e dict dependendo da versao do SDK
    if hasattr(resposta, "message"):
        return resposta.message.content
    return resposta["message"]["content"]


def exibir_resposta(resposta_texto: str, resultados: dict) -> None:
    console.print(Panel(
        resposta_texto,
        title="[bold green]Resposta[/bold green]",
        border_style="green",
        padding=(1, 2),
    ))

    tabela = Table(title="Fontes Utilizadas", show_header=True, header_style="bold cyan")
    tabela.add_column("Trecho", style="dim", width=8)
    tabela.add_column("Arquivo", style="cyan")
    tabela.add_column("Chunk", justify="right")
    tabela.add_column("Similaridade", justify="right")

    documentos = resultados["documents"][0]
    metadados = resultados["metadatas"][0]
    distancias = resultados["distances"][0]

    for i, (meta, dist) in enumerate(zip(metadados, distancias), start=1):
        # Com hnsw:space cosine e vetores normalizados, distancia in [0,1] onde 0 = identico
        similaridade = f"{(1 - dist) * 100:.1f}%"
        tabela.add_row(str(i), meta["arquivo"], str(meta["chunk_index"]), similaridade)

    console.print(tabela)
    console.print("\n[bold]Trechos recuperados:[/bold]")

    for i, (doc, meta) in enumerate(zip(documentos, metadados), start=1):
        preview = doc[:300] + ("..." if len(doc) > 300 else "")
        console.print(Panel(
            preview,
            title=f"[dim]Trecho {i} - {meta['arquivo']} (chunk {meta['chunk_index']})[/dim]",
            border_style="dim",
        ))


def main() -> None:
    if len(sys.argv) < 2:
        console.print("[red]Uso:[/red] python query.py [yellow]\"sua pergunta aqui\"[/yellow]")
        sys.exit(1)

    pergunta = sys.argv[1]
    console.print(f"[bold]Pergunta:[/bold] {pergunta}\n")
    console.print("Carregando modelo de embeddings...", style="yellow")

    modelo = SentenceTransformer("all-MiniLM-L6-v2")
    colecao = obter_colecao(".chromadb")

    if colecao.count() == 0:
        console.print("[red]Nenhum documento indexado.[/red]")
        console.print("Execute primeiro: [bold]python indexer.py[/bold]")
        sys.exit(1)

    console.print("Buscando trechos relevantes...", style="yellow")
    resultados = buscar_chunks_relevantes(pergunta, colecao, modelo)

    contexto = montar_contexto(resultados)
    prompt = construir_prompt(pergunta, contexto)

    console.print("Consultando Llama 3.2 via Ollama...", style="yellow")
    try:
        resposta = consultar_llm(prompt)
    except Exception as e:
        console.print(f"[red]Erro ao conectar ao Ollama: {e}[/red]")
        console.print("Verifique se o Ollama esta rodando: [bold]ollama serve[/bold]")
        console.print("E se o modelo esta disponivel: [bold]ollama pull llama3.2[/bold]")
        sys.exit(1)

    exibir_resposta(resposta, resultados)


if __name__ == "__main__":
    main()
