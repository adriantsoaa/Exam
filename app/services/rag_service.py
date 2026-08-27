from __future__ import annotations

import pickle
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import faiss

from langchain_core.documents import Document
from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter


# ============================================================
# CHEMINS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

RAG_INDEX_DIR = (
    BASE_DIR / "rag_index"
)

FAISS_INDEX_PATH = (
    RAG_INDEX_DIR / "index.faiss"
)

METADATA_PATH = (
    RAG_INDEX_DIR / "index.pkl"
)


# ============================================================
# CONFIGURATION
# ============================================================

EMBEDDING_MODEL = "models/gemini-embedding-001"

LLM_MODEL = "gemini-3.6-flash"

CHUNK_SIZE = 1000

CHUNK_OVERLAP = 200

TOP_K = 5


# ============================================================
# RAG SERVICE
# ============================================================

class RAGService:

    def __init__(self):

        self.index = None

        self.documents: list[Document] = []

        self.embeddings = None

        self.llm = None

        self._load_components()


    # ========================================================
    # CHARGEMENT
    # ========================================================

    def _load_components(self):

        if not FAISS_INDEX_PATH.exists():

            print(
                "[RAG] Index FAISS absent."
            )

            print(
                f"[RAG] Chemin attendu : {FAISS_INDEX_PATH}"
            )

            return

        if not METADATA_PATH.exists():

            print(
                "[RAG] Métadonnées FAISS absentes."
            )

            return


        print(
            f"[RAG] Chargement de l'index : "
            f"{FAISS_INDEX_PATH}"
        )


        self.index = faiss.read_index(
            str(FAISS_INDEX_PATH)
        )


        with open(
            METADATA_PATH,
            "rb",
        ) as file:

            data = pickle.load(file)


        self.documents = data.get(
            "documents",
            [],
        )


        print(
            f"[RAG] Index chargé avec "
            f"{len(self.documents)} chunks."
        )


        self._initialize_models()


    # ========================================================
    # INITIALISATION GEMINI
    # ========================================================

    def _initialize_models(self):

        import os

        api_key = os.getenv(
            "GEMINI_API_KEY"
        )

        if not api_key:

            raise RuntimeError(
                "GEMINI_API_KEY est absent."
            )


        self.embeddings = (
            GoogleGenerativeAIEmbeddings(
                model=EMBEDDING_MODEL,
                google_api_key=api_key,
            )
        )


        self.llm = (
            ChatGoogleGenerativeAI(
                model=LLM_MODEL,
                temperature=0.1,
                max_output_tokens=2048,
                google_api_key=api_key,
            )
        )


    # ========================================================
    # FORMATAGE DES SOURCES
    # ========================================================

    @staticmethod
    def _format_documents(
        documents: list[Document],
    ) -> str:

        parts = []

        for index, document in enumerate(
            documents,
            start=1,
        ):

            source = document.metadata.get(
                "source",
                "inconnu",
            )

            title = document.metadata.get(
                "title",
                Path(source).stem
                if source
                else "Document inconnu",
            )

            parts.append(
                f"[Source {index}: {title}]\n"
                f"{document.page_content}"
            )


        return "\n\n---\n\n".join(
            parts
        )


    # ========================================================
    # RECHERCHE VECTORIELLE
    # ========================================================

    def search(
        self,
        question: str,
        top_k: int = TOP_K,
    ) -> list[Document]:

        if self.index is None:

            raise RuntimeError(
                "Index RAG indisponible. "
                "Construisez d'abord l'index."
            )


        if self.embeddings is None:

            self._initialize_models()


        query_vector = (
            self.embeddings.embed_query(
                question
            )
        )


        vector = (
            __import__("numpy")
            .array(
                [query_vector],
                dtype="float32",
            )
        )


        distances, indices = (
            self.index.search(
                vector,
                min(
                    top_k,
                    len(self.documents),
                ),
            )
        )


        results = []


        for index in indices[0]:

            if index < 0:

                continue

            if index >= len(
                self.documents
            ):

                continue


            results.append(
                self.documents[index]
            )


        return results


    # ========================================================
    # GENERATION RAG
    # ========================================================

    def answer(
        self,
        question: str,
    ) -> dict[str, Any]:

        documents = self.search(
            question
        )


        if not documents:

            return {
                "message": (
                    "Je ne trouve pas "
                    "d'information suffisamment "
                    "pertinente dans les documents "
                    "disponibles."
                ),
                "sources": [],
                "confidence": 0.0,
            }


        context = (
            self._format_documents(
                documents
            )
        )


        prompt = f"""
Tu es ORIENT'IA, un assistant spécialisé
dans l'orientation scolaire et les informations
sur les formations.

Réponds uniquement à partir du contexte fourni.

Règles importantes :

- N'invente aucune information.
- Ne complète pas les informations avec tes connaissances générales.
- Si l'information demandée n'est pas présente
  dans le contexte, dis clairement que tu ne
  disposes pas de cette information.
- Réponds en français.
- Réponds de manière claire et structurée.
- Lorsque c'est pertinent, cite les documents
  utilisés sous la forme [Source 1], [Source 2], etc.

CONTEXTE :

{context}

QUESTION :

{question}
"""


        response = self.llm.invoke(
            prompt
        )


        message = (
            response.content
            if hasattr(
                response,
                "content",
            )
            else str(response)
        )


        sources = []


        consulted_at = (
            datetime.now(
                timezone.utc
            ).isoformat()
        )


        for index, document in enumerate(
            documents,
            start=1,
        ):

            source_path = document.metadata.get(
                "source"
            )


            source_name = document.metadata.get(
                "title"
            )


            if not source_name:

                source_name = (
                    Path(source_path).stem
                    if source_path
                    else f"Source {index}"
                )


            sources.append(
                {
                    "id": (
                        f"rag-source-{index}"
                    ),
                    "title": source_name,
                    "url": document.metadata.get(
                        "url"
                    ),
                    "source_type": "markdown",
                    "consulted_at": consulted_at,
                    "excerpt": (
                        document.page_content[
                            :500
                        ]
                    ),
                }
            )


        return {
            "message": message,
            "sources": sources,
            "confidence": 1.0,
        }


# ============================================================
# INSTANCE GLOBALE
# ============================================================

rag_service = RAGService()