from __future__ import annotations

import os
import pickle
from pathlib import Path

import faiss
import numpy as np

from dotenv import load_dotenv

from langchain_community.document_loaders import (
    DirectoryLoader,
    TextLoader,
)

from langchain_google_genai import (
    GoogleGenerativeAIEmbeddings,
)

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DOCUMENTS_DIR = (
    BASE_DIR / "documents"
)

INDEX_DIR = (
    BASE_DIR / "rag_index"
)

INDEX_PATH = (
    INDEX_DIR / "index.faiss"
)

METADATA_PATH = (
    INDEX_DIR / "index.pkl"
)


EMBEDDING_MODEL = (
    "models/gemini-embedding-001"
)

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 200


# ============================================================
# ENVIRONNEMENT
# ============================================================

load_dotenv(
    BASE_DIR / ".env"
)


# ============================================================
# CHARGEMENT DES DOCUMENTS
# ============================================================

def load_documents():

    if not DOCUMENTS_DIR.exists():

        raise FileNotFoundError(
            f"Répertoire documents introuvable : "
            f"{DOCUMENTS_DIR}"
        )


    loader = DirectoryLoader(
        str(DOCUMENTS_DIR),
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={
            "encoding": "utf-8"
        },
        show_progress=True,
        use_multithreading=True,
    )


    documents = loader.load()


    if not documents:

        raise ValueError(
            "Aucun fichier Markdown trouvé "
            "dans documents/."
        )


    print(
        f"[RAG] {len(documents)} documents chargés."
    )


    return documents


# ============================================================
# CHUNKING
# ============================================================

def split_documents(
    documents,
):

    splitter = (
        RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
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


    chunks = splitter.split_documents(
        documents
    )


    print(
        f"[RAG] {len(chunks)} chunks créés."
    )


    return chunks


# ============================================================
# EMBEDDINGS
# ============================================================

def create_embeddings(
    chunks,
):

    api_key = os.getenv(
        "GEMINI_API_KEY"
    )


    if not api_key:

        raise RuntimeError(
            "GEMINI_API_KEY est absent."
        )


    embedding_model = (
        GoogleGenerativeAIEmbeddings(
            model=EMBEDDING_MODEL,
            google_api_key=api_key,
        )
    )


    texts = [
        chunk.page_content
        for chunk in chunks
    ]


    print(
        "[RAG] Génération des embeddings Gemini..."
    )


    vectors = (
        embedding_model.embed_documents(
            texts
        )
    )


    return np.asarray(
        vectors,
        dtype="float32",
    )


# ============================================================
# CREATION INDEX FAISS
# ============================================================

def build_index():

    documents = load_documents()

    chunks = split_documents(
        documents
    )

    vectors = create_embeddings(
        chunks
    )


    dimension = vectors.shape[1]


    print(
        f"[RAG] Dimension des embeddings : "
        f"{dimension}"
    )


    index = faiss.IndexFlatL2(
        dimension
    )


    index.add(
        vectors
    )


    INDEX_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )


    faiss.write_index(
        index,
        str(INDEX_PATH),
    )


    metadata = {
        "documents": chunks,
        "embedding_model": EMBEDDING_MODEL,
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
    }


    with open(
        METADATA_PATH,
        "wb",
    ) as file:

        pickle.dump(
            metadata,
            file,
        )


    print()
    print("=" * 60)
    print("INDEX RAG TERMINÉ")
    print("=" * 60)
    print(
        f"Documents : {len(documents)}"
    )
    print(
        f"Chunks    : {len(chunks)}"
    )
    print(
        f"Dimension : {dimension}"
    )
    print(
        f"Index     : {INDEX_PATH}"
    )
    print(
        f"Métadonnées : {METADATA_PATH}"
    )
    print("=" * 60)


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    build_index()