from __future__ import annotations

import os
import pickle

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import faiss
import numpy as np

from dotenv import load_dotenv

from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings,
)


# ============================================================
# CHEMINS
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

INDEX_DIR = BASE_DIR / "rag_index"

INDEX_PATH = INDEX_DIR / "index.faiss"
METADATA_PATH = INDEX_DIR / "index.pkl"


# ============================================================
# CONFIGURATION
# ============================================================

DEFAULT_EMBEDDING_MODEL = "models/gemini-embedding-001"

DEFAULT_LLM_MODEL = "gemini-3.6-flash"

TOP_K = 5

TEMPERATURE = 0.1

MAX_OUTPUT_TOKENS = 2048


# ============================================================
# ENVIRONNEMENT
# ============================================================

load_dotenv(BASE_DIR / ".env")


# ============================================================
# SERVICE RAG
# ============================================================

class RAGService:

    def __init__(
        self,
        top_k: int = TOP_K,
    ):
        self.top_k = top_k

        # ----------------------------------------------------
        # Vérification de la clé API
        # ----------------------------------------------------

        self.api_key = os.getenv("GEMINI_API_KEY")

        if not self.api_key:
            raise RuntimeError(
                "GEMINI_API_KEY est absent des variables "
                "d'environnement."
            )

        # ----------------------------------------------------
        # Vérification de l'index
        # ----------------------------------------------------

        if not INDEX_PATH.exists():
            raise FileNotFoundError(
                f"Index FAISS introuvable : {INDEX_PATH}"
            )

        if not METADATA_PATH.exists():
            raise FileNotFoundError(
                f"Métadonnées RAG introuvables : "
                f"{METADATA_PATH}"
            )

        # ----------------------------------------------------
        # Chargement de l'index FAISS
        # ----------------------------------------------------

        print(
            f"[RAG] Chargement de l'index : {INDEX_PATH}"
        )

        self.index = faiss.read_index(
            str(INDEX_PATH)
        )

        # ----------------------------------------------------
        # Chargement des métadonnées
        # ----------------------------------------------------

        print(
            f"[RAG] Chargement des métadonnées : "
            f"{METADATA_PATH}"
        )

        with open(
            METADATA_PATH,
            "rb",
        ) as file:

            self.metadata = pickle.load(file)

        self.documents = self.metadata.get(
            "documents",
            [],
        )

        self.embedding_model_name = (
            self.metadata.get(
                "embedding_model",
                DEFAULT_EMBEDDING_MODEL,
            )
        )

        # ----------------------------------------------------
        # Vérification de cohérence
        # ----------------------------------------------------

        if len(self.documents) != self.index.ntotal:

            raise ValueError(
                "Incohérence entre l'index FAISS "
                "et les documents associés : "
                f"{self.index.ntotal} vecteurs pour "
                f"{len(self.documents)} documents."
            )

        # ----------------------------------------------------
        # Modèle d'embedding
        # ----------------------------------------------------

        print(
            "[RAG] Initialisation du modèle "
            f"d'embedding : {self.embedding_model_name}"
        )

        self.embedding_model = (
            GoogleGenerativeAIEmbeddings(
                model=self.embedding_model_name,
                google_api_key=self.api_key,
            )
        )

        # ----------------------------------------------------
        # Modèle génératif
        # ----------------------------------------------------

        print(
            f"[RAG] Initialisation du LLM : "
            f"{DEFAULT_LLM_MODEL}"
        )

        self.llm = ChatGoogleGenerativeAI(
            model=DEFAULT_LLM_MODEL,
            temperature=TEMPERATURE,
            max_output_tokens=MAX_OUTPUT_TOKENS,
            google_api_key=self.api_key,
        )

        print(
            "[RAG] Service RAG chargé avec succès."
        )

        print(
            f"[RAG] Nombre de chunks : "
            f"{len(self.documents)}"
        )

        print(
            f"[RAG] Dimension FAISS : "
            f"{self.index.d}"
        )


    # ========================================================
    # RECHERCHE VECTORIELLE
    # ========================================================

    def search(
        self,
        question: str,
        top_k: int | None = None,
    ) -> list[dict[str, Any]]:

        """
        Recherche les chunks les plus proches
        de la question dans FAISS.
        """

        if not question or not question.strip():
            return []

        k = top_k or self.top_k

        k = min(
            k,
            self.index.ntotal,
        )

        if k <= 0:
            return []

        # ----------------------------------------------------
        # Embedding de la question
        # ----------------------------------------------------

        query_vector = (
            self.embedding_model.embed_query(
                question
            )
        )

        query_vector = np.asarray(
            [query_vector],
            dtype="float32",
        )

        # ----------------------------------------------------
        # Vérification dimension
        # ----------------------------------------------------

        if query_vector.shape[1] != self.index.d:

            raise ValueError(
                "Dimension incompatible entre "
                "l'embedding de la question et "
                "l'index FAISS : "
                f"{query_vector.shape[1]} != {self.index.d}"
            )

        # ----------------------------------------------------
        # Recherche FAISS
        # ----------------------------------------------------

        distances, indices = (
            self.index.search(
                query_vector,
                k,
            )
        )

        results = []

        for rank, (
            distance,
            index,
        ) in enumerate(
            zip(
                distances[0],
                indices[0],
            ),
            start=1,
        ):

            if index < 0:
                continue

            if index >= len(self.documents):
                continue

            document = self.documents[
                int(index)
            ]

            metadata = dict(
                getattr(
                    document,
                    "metadata",
                    {},
                )
                or {}
            )

            page_content = (
                getattr(
                    document,
                    "page_content",
                    "",
                )
                or ""
            )

            results.append(
                {
                    "rank": rank,
                    "distance": float(distance),
                    "content": page_content,
                    "metadata": metadata,
                }
            )

        return results


    # ========================================================
    # FORMATAGE DU CONTEXTE
    # ========================================================

    @staticmethod
    def _format_context(
        results: list[dict[str, Any]],
    ) -> str:

        """
        Transforme les chunks retrouvés en contexte
        destiné au LLM.
        """

        if not results:
            return ""

        parts = []

        for i, result in enumerate(
            results,
            start=1,
        ):

            metadata = result.get(
                "metadata",
                {},
            )

            source = (
                metadata.get("source")
                or metadata.get("file_name")
                or "source inconnue"
            )

            page = metadata.get("page")

            content = result.get(
                "content",
                "",
            )

            if page is not None:

                source_label = (
                    f"{source}, page {page}"
                )

            else:

                source_label = str(source)

            parts.append(
                f"[Source {i}: {source_label}]\n"
                f"{content}"
            )

        return "\n\n---\n\n".join(parts)


    # ========================================================
    # EXTRACTION DES SOURCES
    # ========================================================

    @staticmethod
    def _build_sources(
        results: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:

        """
        Transforme les métadonnées FAISS en objets
        compatibles avec le schema Source du backend.
        """

        sources = []

        consulted_at = (
            datetime.now(
                timezone.utc
            ).isoformat()
        )

        seen = set()

        source_number = 1

        for result in results:

            metadata = result.get(
                "metadata",
                {},
            )

            source_path = (
                metadata.get("source")
                or metadata.get("file_name")
                or "Source inconnue"
            )

            source_key = str(
                source_path
            )

            # ------------------------------------------------
            # Évite les doublons
            # ------------------------------------------------

            if source_key in seen:
                continue

            seen.add(source_key)

            source_name = Path(
                str(source_path)
            ).stem

            content = (
                result.get(
                    "content",
                    "",
                )
                or ""
            )

            excerpt = content[:500]

            if len(content) > 500:
                excerpt += "..."

            sources.append(
                {
                    "id": (
                        f"rag-source-"
                        f"{source_number}"
                    ),
                    "title": source_name,
                    "url": metadata.get("url"),
                    "source_type": "markdown",
                    "consulted_at": consulted_at,
                    "excerpt": excerpt,
                }
            )

            source_number += 1

        return sources


    # ========================================================
    # PROMPT RAG
    # ========================================================

    @staticmethod
    def _build_prompt(
        question: str,
        context: str,
    ) -> str:

        """
        Construit le prompt destiné au LLM.
        """

        return f"""
Tu es ORIENT'IA, un assistant spécialisé dans
l'information et l'orientation pédagogique.

Réponds exclusivement en français.

Tu dois répondre UNIQUEMENT à partir du contexte
documentaire fourni ci-dessous.

RÈGLES IMPORTANTES :

1. N'invente aucune information.

2. N'utilise aucune connaissance externe au contexte.

3. Si la réponse ne se trouve pas suffisamment
   dans le contexte, indique clairement que
   l'information n'est pas disponible dans
   les documents consultés.

4. Réponds directement à la question.

5. Sois précis, clair et structuré.

6. Lorsque tu utilises une information provenant
   d'une source, indique "[Source X]" dans ta réponse.

7. Ne crée jamais une source qui n'existe pas
   dans le contexte.

8. Les seules sources disponibles sont celles
   numérotées dans le CONTEXTE DOCUMENTAIRE.

9. Si plusieurs sources disent la même chose,
   tu peux citer plusieurs sources.

10. Ne donne jamais de chiffre, date, salaire,
    nom de formation ou autre information
    qui n'apparaît pas dans le contexte.

CONTEXTE DOCUMENTAIRE :

{context}

QUESTION :

{question}

RÉPONSE :
"""


    # ========================================================
    # EXTRACTION ROBUSTE DE LA REPONSE GEMINI
    # ========================================================

    @staticmethod
    def _extract_response_text(
        response: Any,
    ) -> str:

        """
        Extrait proprement le texte retourné par Gemini.

        Selon la version de LangChain / langchain-google-genai,
        response.content peut être :

        - une simple chaîne ;
        - une liste de blocs ;
        - un dictionnaire ;
        - un objet contenant un champ text.

        Cette fonction normalise tous ces cas.
        """

        content = getattr(
            response,
            "content",
            response,
        )

        # ----------------------------------------------------
        # Cas 1 : chaîne simple
        # ----------------------------------------------------

        if isinstance(content, str):

            return content.strip()


        # ----------------------------------------------------
        # Cas 2 : dictionnaire
        # ----------------------------------------------------

        if isinstance(content, dict):

            if "text" in content:

                return str(
                    content["text"]
                ).strip()

            if "content" in content:

                return str(
                    content["content"]
                ).strip()

            return str(content).strip()


        # ----------------------------------------------------
        # Cas 3 : liste de blocs
        # ----------------------------------------------------

        if isinstance(content, list):

            texts = []

            for block in content:

                # Dictionnaire
                if isinstance(block, dict):

                    if "text" in block:

                        texts.append(
                            str(block["text"])
                        )

                    elif "content" in block:

                        texts.append(
                            str(block["content"])
                        )

                    continue

                # Objet possédant .text
                text_value = getattr(
                    block,
                    "text",
                    None,
                )

                if text_value is not None:

                    texts.append(
                        str(text_value)
                    )

                else:

                    texts.append(
                        str(block)
                    )

            return "".join(
                texts
            ).strip()


        # ----------------------------------------------------
        # Cas 4 : objet avec attribut text
        # ----------------------------------------------------

        text_value = getattr(
            content,
            "text",
            None,
        )

        if text_value is not None:

            return str(
                text_value
            ).strip()


        # ----------------------------------------------------
        # Fallback
        # ----------------------------------------------------

        return str(
            content
        ).strip()


    # ========================================================
    # GENERATION DE LA REPONSE
    # ========================================================

    def generate_answer(
        self,
        question: str,
        results: list[dict[str, Any]],
    ) -> str:

        """
        Génère une réponse à partir des chunks retrouvés.
        """

        if not results:

            return (
                "Je ne trouve pas d'information "
                "suffisante dans les documents "
                "consultés pour répondre à cette question."
            )

        context = self._format_context(
            results
        )

        prompt = self._build_prompt(
            question=question,
            context=context,
        )

        response = self.llm.invoke(
            prompt
        )

        content = self._extract_response_text(
            response
        )

        if not content:

            return (
                "Je n'ai pas pu générer "
                "une réponse à partir des "
                "documents consultés."
            )

        return content


    # ========================================================
    # PIPELINE COMPLET
    # ========================================================

    def answer(
        self,
        question: str,
    ) -> dict[str, Any]:

        """
        Pipeline :

        Question
            ↓
        Embedding Gemini
            ↓
        Recherche FAISS
            ↓
        Chunks pertinents
            ↓
        Construction du contexte
            ↓
        Gemini
            ↓
        Réponse + sources
        """

        if not question or not question.strip():

            return {
                "message": (
                    "Veuillez saisir une question."
                ),
                "sources": [],
            }

        # ----------------------------------------------------
        # Recherche
        # ----------------------------------------------------

        results = self.search(
            question
        )

        # ----------------------------------------------------
        # Génération
        # ----------------------------------------------------

        answer = self.generate_answer(
            question,
            results,
        )

        # ----------------------------------------------------
        # Sources
        # ----------------------------------------------------

        sources = self._build_sources(
            results
        )

        # ----------------------------------------------------
        # Réponse API
        # ----------------------------------------------------

        return {
            "message": answer,
            "sources": sources,
        }


# ============================================================
# INSTANCE GLOBALE
# ============================================================

rag_service = RAGService()