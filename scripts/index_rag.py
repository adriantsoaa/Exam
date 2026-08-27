from pathlib import Path
import sys

from rich.console import Console


# ============================================================
# RACINE DU PROJET
# ============================================================

BASE_DIR = Path(
    __file__
).resolve().parents[1]

if str(BASE_DIR) not in sys.path:
    sys.path.insert(
        0,
        str(BASE_DIR),
    )


# ============================================================
# IMPORTS
# ============================================================

from app.services.rag.document_loader import (
    load_documents,
    split_documents,
)

from app.services.rag.vector_store import (
    create_vector_store,
    get_chroma_path,
)


console = Console()


# ============================================================
# INDEXATION
# ============================================================

def index_documents():
    """
    Pipeline complet d'indexation RAG :

    documents Markdown
        ↓
    chunks
        ↓
    Gemini Embeddings
        ↓
    ChromaDB
    """

    console.print()
    console.print(
        "=" * 60
    )
    console.print(
        "INDEXATION RAG ORIENT'IA"
    )
    console.print(
        "=" * 60
    )

    # --------------------------------------------------------
    # PHASE 1
    # --------------------------------------------------------

    console.print()
    console.print(
        "[bold]Phase 1 : Chargement des documents[/bold]"
    )

    documents = load_documents()

    if not documents:
        raise RuntimeError(
            "Aucun document Markdown trouvé."
        )

    # --------------------------------------------------------
    # PHASE 2
    # --------------------------------------------------------

    console.print()
    console.print(
        "[bold]Phase 2 : Découpage des documents[/bold]"
    )

    chunks = split_documents(
        documents,
        chunk_size=1000,
        chunk_overlap=200,
    )

    if not chunks:
        raise RuntimeError(
            "Aucun chunk n'a été créé."
        )

    # --------------------------------------------------------
    # PHASE 3
    # --------------------------------------------------------

    console.print()
    console.print(
        "[bold]Phase 3 : Création de ChromaDB[/bold]"
    )

    console.print(
        f"Emplacement ChromaDB : "
        f"{get_chroma_path()}"
    )

    create_vector_store(
        chunks
    )

    # --------------------------------------------------------
    # FIN
    # --------------------------------------------------------

    console.print()
    console.print(
        "=" * 60
    )

    console.print(
        "[bold green]✓ Indexation RAG terminée avec succès ![/bold green]"
    )

    console.print(
        f"Documents : {len(documents)}"
    )

    console.print(
        f"Chunks : {len(chunks)}"
    )

    console.print(
        f"ChromaDB : {get_chroma_path()}"
    )

    console.print(
        "=" * 60
    )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    index_documents()