from __future__ import annotations

from pathlib import Path

from langchain_community.document_loaders import (
    DirectoryLoader,
    TextLoader,
)
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)
from rich.console import Console


console = Console()


# ============================================================
# CHEMINS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[3]

DOCUMENTS_DIR = BASE_DIR / "documents"


# ============================================================
# CHARGEMENT DES DOCUMENTS
# ============================================================

def load_documents(
    docs_dir: str | Path | None = None,
) -> list:
    """
    Charge tous les fichiers Markdown du répertoire documents/.

    Le chemin peut être fourni explicitement.
    Sinon, le dossier documents/ à la racine du backend
    est utilisé.
    """

    if docs_dir is None:
        docs_path = DOCUMENTS_DIR
    else:
        docs_path = Path(docs_dir)

        if not docs_path.is_absolute():
            docs_path = BASE_DIR / docs_path

    # --------------------------------------------------------
    # Vérification du répertoire
    # --------------------------------------------------------

    if not docs_path.exists():
        raise FileNotFoundError(
            f"Répertoire des documents RAG introuvable : "
            f"{docs_path}"
        )

    if not docs_path.is_dir():
        raise NotADirectoryError(
            f"Le chemin RAG n'est pas un répertoire : "
            f"{docs_path}"
        )

    # --------------------------------------------------------
    # Chargement Markdown
    # --------------------------------------------------------

    loader = DirectoryLoader(
        str(docs_path),
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={
            "encoding": "utf-8",
        },
        show_progress=True,
        use_multithreading=True,
    )

    documents = loader.load()

    console.print(
        f"[green]✓ {len(documents)} documents Markdown "
        f"chargés depuis {docs_path}[/green]"
    )

    if not documents:
        raise ValueError(
            f"Aucun fichier Markdown trouvé dans : "
            f"{docs_path}"
        )

    # --------------------------------------------------------
    # Nettoyage des métadonnées
    # --------------------------------------------------------

    for document in documents:
        source = document.metadata.get(
            "source",
            "",
        )

        if source:
            source_path = Path(source)

            try:
                relative_source = (
                    source_path.relative_to(
                        BASE_DIR
                    )
                )
                document.metadata["source"] = str(
                    relative_source
                ).replace("\\", "/")

            except ValueError:
                document.metadata["source"] = (
                    source_path.name
                )

        document.metadata["source_type"] = "markdown"

    return documents


# ============================================================
# DECOUPAGE
# ============================================================

def split_documents(
    documents: list,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> list:
    """
    Découpe les documents en chunks pour le RAG.
    """

    if not documents:
        raise ValueError(
            "Aucun document à découper."
        )

    text_splitter = (
        RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=[
                "\n\n",
                "\n",
                ". ",
                " ",
                "",
            ],
        )
    )

    chunks = text_splitter.split_documents(
        documents
    )

    console.print(
        f"[green]✓ {len(chunks)} chunks créés "
        f"(taille: {chunk_size}, "
        f"overlap: {chunk_overlap})[/green]"
    )

    return chunks