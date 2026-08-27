from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
)
from rich.console import Console


load_dotenv()

console = Console()


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[3]


DEFAULT_LOCAL_CHROMA_PATH = (
    BASE_DIR / "chroma_db"
)

DEFAULT_RENDER_CHROMA_PATH = Path(
    "/var/data/chroma_db"
)


CHROMA_PATH = Path(
    os.getenv(
        "RAG_CHROMA_PATH",
        str(DEFAULT_LOCAL_CHROMA_PATH),
    )
)


COLLECTION_NAME = os.getenv(
    "RAG_COLLECTION_NAME",
    "rag_collection",
)


EMBEDDING_MODEL = os.getenv(
    "RAG_EMBEDDING_MODEL",
    "models/gemini-embedding-001",
)


# ============================================================
# EMBEDDINGS
# ============================================================

def get_embedding_function():
    """
    Retourne la fonction d'embeddings Gemini.
    """

    api_key = os.getenv(
        "GEMINI_API_KEY"
    )

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY est absent des "
            "variables d'environnement."
        )

    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=api_key,
    )


# ============================================================
# CREATION DU VECTOR STORE
# ============================================================

def create_vector_store(
    chunks: list,
):
    """
    Crée ou remplit la base ChromaDB à partir des chunks.
    """

    if not chunks:
        raise ValueError(
            "Aucun chunk à indexer."
        )

    CHROMA_PATH.mkdir(
        parents=True,
        exist_ok=True,
    )

    embedding_function = (
        get_embedding_function()
    )

    ids = [
        f"chunk_{index}"
        for index in range(
            len(chunks)
        )
    ]

    store = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_function,
        persist_directory=str(
            CHROMA_PATH
        ),
        collection_name=COLLECTION_NAME,
        ids=ids,
    )

    console.print(
        f"[green]✓ {len(chunks)} chunks "
        f"indexés dans {CHROMA_PATH}[/green]"
    )

    return store


# ============================================================
# CHARGEMENT DU VECTOR STORE
# ============================================================

def load_vector_store():
    """
    Charge une base ChromaDB existante.
    """

    if not CHROMA_PATH.exists():
        raise FileNotFoundError(
            "Base ChromaDB introuvable : "
            f"{CHROMA_PATH}. "
            "Lancez l'indexation RAG avant "
            "d'effectuer une recherche."
        )

    embedding_function = (
        get_embedding_function()
    )

    store = Chroma(
        persist_directory=str(
            CHROMA_PATH
        ),
        embedding_function=(
            embedding_function
        ),
        collection_name=COLLECTION_NAME,
    )

    try:
        count = (
            store._collection.count()
        )
    except Exception:
        count = "inconnu"

    console.print(
        f"[green]✓ Base vectorielle chargée : "
        f"{count} chunks[/green]"
    )

    return store


# ============================================================
# VERIFICATION
# ============================================================

def vector_store_exists() -> bool:
    """
    Vérifie si le répertoire ChromaDB existe.
    """

    return CHROMA_PATH.exists()


def get_chroma_path() -> str:
    """
    Retourne le chemin utilisé par ChromaDB.
    """

    return str(CHROMA_PATH)