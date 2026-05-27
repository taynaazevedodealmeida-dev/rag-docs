import logging
import os
import sys
from pathlib import Path

import chromadb
from PyPDF2 import PdfReader
from rich.console import Console
from rich.progress import BarColumn, Progress, SpinnerColumn, TaskProgressColumn, TextColumn
from sentence_transformers import SentenceTransformer

# Silencia logs verbosos das bibliotecas
logging.getLogger("sentence_transformers").setLevel(logging.ERROR)
logging.getLogger("chromadb").setLevel(logging.ERROR)

console = Console()


def listar_pdfs(pasta: str = "docs") -> list[str]:
    pasta_path = Path(pasta)
    if not pasta_path.exists():
        return []
    return sorted([str(p) for p in pasta_path.glob("*.pdf")])


def extrair_texto_pdf(caminho_pdf: str) -> str:
    # Concatena o texto de todas as paginas do PDF
    leitor = PdfReader(caminho_pdf)
    paginas = [pagina.extract_text() or "" for pagina in leitor.pages]
    return "\n".join(paginas)


def dividir_em_chunks(texto: str, tamanho: int = 500, sobreposicao: int = 50) -> list[str]:
    # Sliding window: passo = tamanho - sobreposicao garante continuidade entre chunks
    chunks = []
    passo = tamanho - sobreposicao
    inicio = 0
    while inicio < len(texto):
        chunk = texto[inicio : inicio + tamanho].strip()
        if chunk:
            chunks.append(chunk)
        inicio += passo
    return chunks


def gerar_id_chunk(nome_arquivo: str, chunk_index: int) -> str:
    # ID deterministico permite upsert seguro sem duplicatas
    return f"{nome_arquivo}__{chunk_index}"


def gerar_embeddings(chunks: list[str], modelo: SentenceTransformer) -> list[list[float]]:
    vetores = modelo.encode(chunks, show_progress_bar=False)
    return vetores.tolist()


def obter_colecao(caminho_db: str = ".chromadb") -> chromadb.Collection:
    cliente = chromadb.PersistentClient(path=caminho_db)
    # hnsw:space cosine e correto para vetores normalizados do sentence-transformers
    colecao = cliente.get_or_create_collection(
        name="documentos",
        metadata={"hnsw:space": "cosine"},
    )
    return colecao


def indexar_pdf(
    caminho_pdf: str,
    colecao: chromadb.Collection,
    modelo: SentenceTransformer,
) -> int:
    nome_arquivo = os.path.basename(caminho_pdf)

    try:
        texto = extrair_texto_pdf(caminho_pdf)
    except Exception as e:
        console.print(f"[red]Erro ao ler {nome_arquivo}: {e}[/red]")
        return 0

    if not texto.strip():
        console.print(f"[yellow]Aviso: {nome_arquivo} nao tem texto extraivel (PDF de imagem?)[/yellow]")
        return 0

    chunks = dividir_em_chunks(texto)
    embeddings = gerar_embeddings(chunks, modelo)
    total = len(chunks)

    ids = [gerar_id_chunk(nome_arquivo, i) for i in range(total)]
    metadados = [
        {
            "arquivo": nome_arquivo,
            "chunk_index": i,
            "total_chunks": total,
            "inicio_char": i * (500 - 50),
        }
        for i in range(total)
    ]

    # upsert substitui chunks existentes se o arquivo for reindexado
    colecao.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadados,
    )
    return total


def main() -> None:
    console.print("[bold cyan]RAG-Docs Indexer[/bold cyan]", justify="center")
    console.print("Inicializando modelo de embeddings...", style="yellow")

    modelo = SentenceTransformer("all-MiniLM-L6-v2")
    colecao = obter_colecao(".chromadb")
    pdfs = listar_pdfs("docs")

    if not pdfs:
        console.print("[red]Nenhum PDF encontrado em docs/[/red]")
        console.print("Coloque PDFs na pasta docs/ e execute novamente.")
        sys.exit(1)

    console.print(f"Encontrados [bold]{len(pdfs)}[/bold] PDF(s) para indexar.")

    total_chunks = 0
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console,
    ) as progresso:
        tarefa = progresso.add_task("Indexando...", total=len(pdfs))
        for caminho in pdfs:
            nome = os.path.basename(caminho)
            progresso.update(tarefa, description=f"Processando: [cyan]{nome}[/cyan]")
            n = indexar_pdf(caminho, colecao, modelo)
            total_chunks += n
            progresso.advance(tarefa)

    console.print(f"[green]Indexacao concluida![/green] {total_chunks} chunks armazenados.")


if __name__ == "__main__":
    main()
