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
    """
    Service RAG d'ORIENT'IA.

    Pipeline :

        Question utilisateur
                ↓
        Embedding Gemini
                ↓
        Recherche FAISS
                ↓
        Chunks pertinents
                ↓
        Construction du contexte
                ↓
        Gemini LLM
                ↓
        Réponse + sources
    """

    def __init__(
        self,
        top_k: int = TOP_K,
    ):
        self.top_k = top_k

        # ====================================================
        # 1. CLÉ API
        # ====================================================

        self.api_key = os.getenv("GEMINI_API_KEY")

        if not self.api_key:
            raise RuntimeError(
                "GEMINI_API_KEY est absent du fichier .env."
            )

        # ====================================================
        # 2. VÉRIFICATION DE L'INDEX
        # ====================================================

        if not INDEX_PATH.exists():
            raise FileNotFoundError(
                f"Index FAISS introuvable : {INDEX_PATH}"
            )

        if not METADATA_PATH.exists():
            raise FileNotFoundError(
                f"Métadonnées RAG introuvables : {METADATA_PATH}"
            )

        # ====================================================
        # 3. CHARGEMENT DE L'INDEX FAISS
        # ====================================================

        print(
            f"[RAG] Chargement de l'index : "
            f"{INDEX_PATH}"
        )

        self.index = faiss.read_index(
            str(INDEX_PATH)
        )

        # ====================================================
        # 4. CHARGEMENT DES MÉTADONNÉES
        #
        # IMPORTANT :
        # self.metadata DOIT être chargé AVANT de
        # l'utiliser.
        # ====================================================

        print(
            f"[RAG] Chargement des métadonnées : "
            f"{METADATA_PATH}"
        )

        with open(
            METADATA_PATH,
            "rb",
        ) as file:
            self.metadata = pickle.load(file)

        # Vérification basique
        if not isinstance(
            self.metadata,
            dict,
        ):
            raise ValueError(
                "Le fichier index.pkl ne contient pas "
                "un dictionnaire de métadonnées valide."
            )

        # ====================================================
        # 5. RÉCUPÉRATION DES DOCUMENTS
        # ====================================================

        self.documents = self.metadata.get(
            "documents",
            [],
        )

        if not isinstance(
            self.documents,
            list,
        ):
            raise ValueError(
                "La clé 'documents' de index.pkl "
                "doit contenir une liste."
            )

        # ====================================================
        # 6. MODÈLE D'EMBEDDING
        # ====================================================

        indexed_embedding_model = self.metadata.get(
            "embedding_model"
        )

        self.embedding_model_name = (
            indexed_embedding_model
            or os.getenv(
                "GEMINI_EMBEDDING_MODEL",
                DEFAULT_EMBEDDING_MODEL,
            )
        )

        # ====================================================
        # 7. VÉRIFICATION DE COHÉRENCE FAISS
        # ====================================================

        if len(self.documents) != self.index.ntotal:
            raise ValueError(
                "Incohérence entre l'index FAISS "
                "et les documents associés : "
                f"{self.index.ntotal} vecteurs pour "
                f"{len(self.documents)} documents."
            )

        # ====================================================
        # 8. INITIALISATION DU MODÈLE D'EMBEDDING
        # ====================================================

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

        # ====================================================
        # 9. MODÈLE LLM
        # ====================================================

        self.llm_model_name = os.getenv(
            "GEMINI_LLM_MODEL",
            DEFAULT_LLM_MODEL,
        )

        print(
            "[RAG] Initialisation du LLM : "
            f"{self.llm_model_name}"
        )

        self.llm = ChatGoogleGenerativeAI(
            model=self.llm_model_name,
            temperature=TEMPERATURE,
            max_output_tokens=MAX_OUTPUT_TOKENS,
            google_api_key=self.api_key,
        )

        # ====================================================
        # 10. INFORMATIONS DE DÉMARRAGE
        # ====================================================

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

        # ----------------------------------------------------
        # Nombre de résultats
        # ----------------------------------------------------

        k = (
            top_k
            if top_k is not None
            else self.top_k
        )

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
        # Vérification de dimension
        # ----------------------------------------------------

        if query_vector.shape[1] != self.index.d:
            raise ValueError(
                "Dimension incompatible entre "
                "l'embedding de la question et "
                "l'index FAISS : "
                f"embedding={query_vector.shape[1]}, "
                f"FAISS={self.index.d}"
            )

        # ----------------------------------------------------
        # Recherche FAISS
        # ----------------------------------------------------

        distances, indices = self.index.search(
            query_vector,
            k,
        )

        results: list[dict[str, Any]] = []

        # ----------------------------------------------------
        # Conversion des résultats
        # ----------------------------------------------------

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

            # ------------------------------------------------
            # Métadonnées
            # ------------------------------------------------

            metadata = dict(
                getattr(
                    document,
                    "metadata",
                    {},
                )
                or {}
            )

            # ------------------------------------------------
            # Contenu
            # ------------------------------------------------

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
                    "distance": float(
                        distance
                    ),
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

        parts: list[str] = []

        for i, result in enumerate(
            results,
            start=1,
        ):

            metadata = result.get(
                "metadata",
                {},
            )

            # ------------------------------------------------
            # Source
            # ------------------------------------------------

            source = (
                metadata.get("source")
                or metadata.get("file_name")
                or "source inconnue"
            )

            # ------------------------------------------------
            # Page
            # ------------------------------------------------

            page = metadata.get(
                "page"
            )

            # ------------------------------------------------
            # Contenu
            # ------------------------------------------------

            content = result.get(
                "content",
                "",
            )

            # ------------------------------------------------
            # Label source
            # ------------------------------------------------

            if page is not None:
                source_label = (
                    f"{source}, page {page}"
                )
            else:
                source_label = str(
                    source
                )

            parts.append(
                f"[Source {i}: "
                f"{source_label}]\n"
                f"{content}"
            )

        return "\n\n---\n\n".join(
            parts
        )


    # ========================================================
    # EXTRACTION DES SOURCES
    # ========================================================

    @staticmethod
    def _build_sources(
        results: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """
        Transforme les métadonnées FAISS en sources propres
        et présentables par l'API.

        Le chemin absolu des fichiers n'est jamais exposé
        au frontend.
        """

        sources: list[dict[str, Any]] = []

        consulted_at = datetime.now(
            timezone.utc
        ).isoformat()

        seen: set[str] = set()

        for index, result in enumerate(
            results,
            start=1,
        ):
            metadata = result.get(
                "metadata",
                {},
            ) or {}

            # ------------------------------------------------
            # Identification de la source
            # ------------------------------------------------

            source_path = (
                metadata.get("source")
                or metadata.get("file_name")
                or metadata.get("title")
                or "Source inconnue"
            )

            source_path_str = str(
                source_path
            )

            # ------------------------------------------------
            # Nom propre de la source
            # ------------------------------------------------

            source_name = Path(
                source_path_str
            ).stem

            # Remplace les underscores par des espaces
            source_name = source_name.replace(
                "_",
                " ",
            )

            # Nettoyage supplémentaire
            source_name = source_name.strip()

            if not source_name:
                source_name = "Source inconnue"

            # ------------------------------------------------
            # Évite les doublons
            # ------------------------------------------------

            source_key = source_path_str.lower()

            if source_key in seen:
                continue

            seen.add(
                source_key
            )

            # ------------------------------------------------
            # Contenu
            # ------------------------------------------------

            content = (
                result.get(
                    "content",
                    "",
                )
                or ""
            )

            content = str(
                content
            ).strip()

            # ------------------------------------------------
            # Nettoyage de l'extrait
            # ------------------------------------------------

            excerpt = content

            # Supprime les échappements Markdown inutiles
            excerpt = excerpt.replace(
                "\\###",
                "###",
            )

            excerpt = excerpt.replace(
                "\\##",
                "##",
            )

            excerpt = excerpt.replace(
                "\\#",
                "#",
            )

            excerpt = excerpt.replace(
                "\\-",
                "-",
            )

            excerpt = excerpt.replace(
                "\\*\\*",
                "**",
            )

            excerpt = excerpt.replace(
                "\\*",
                "*",
            )

            # Réduit les séparateurs Markdown excessifs
            excerpt = excerpt.replace(
                "---",
                "",
            )

            # Nettoie les espaces multiples
            lines = [
                line.strip()
                for line in excerpt.splitlines()
            ]

            lines = [
                line
                for line in lines
                if line
            ]

            excerpt = "\n".join(
                lines
            )

            # Limite la taille de l'extrait
            if len(excerpt) > 500:
                excerpt = (
                    excerpt[:500].rstrip()
                    + "..."
                )

            # ------------------------------------------------
            # URL
            # ------------------------------------------------

            url = metadata.get(
                "url"
            )

            if url:
                url = str(
                    url
                ).strip()

            # ------------------------------------------------
            # Source finale
            # ------------------------------------------------

            sources.append(
                {
                    "id": f"rag-source-{index}",
                    "name": source_name,
                    "title": source_name,
                    "url": url,
                    "source_type": (
                        metadata.get(
                            "source_type"
                        )
                        or "markdown"
                    ),
                    "consulted_at": consulted_at,
                    "excerpt": excerpt,
                }
            )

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

8. Si plusieurs sources disent la même chose,
   tu peux les regrouper dans une même citation.

9. Ne donne pas une information simplement parce
   qu'elle semble probable ou généralement connue.

CONTEXTE DOCUMENTAIRE :

{context}

QUESTION :

{question}

RÉPONSE :
"""


    # ========================================================
    # GÉNÉRATION DE LA RÉPONSE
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

        # ----------------------------------------------------
        # Construction du contexte
        # ----------------------------------------------------

        context = self._format_context(
            results
        )

        # ----------------------------------------------------
        # Construction du prompt
        # ----------------------------------------------------

        prompt = self._build_prompt(
            question=question,
            context=context,
        )

        # ----------------------------------------------------
        # Appel Gemini
        # ----------------------------------------------------

        response = self.llm.invoke(prompt)

        answer = self._extract_text(response)

        return answer

        # ----------------------------------------------------
        # Récupération du contenu
        # ----------------------------------------------------

        content = getattr(
            response,
            "content",
            "",
        )

        if isinstance(
            content,
            list,
        ):
            content = "".join(
                str(item)
                for item in content
            )

        content = str(
            content
        ).strip()

        # ----------------------------------------------------
        # Réponse vide
        # ----------------------------------------------------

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
        Pipeline complet :

            question
                 ↓
            embedding
                 ↓
            recherche FAISS
                 ↓
            contexte
                 ↓
            Gemini
                 ↓
            réponse + sources
        """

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
        # Résultat
        # ----------------------------------------------------

        return {
            "answer": answer,
            "sources": sources,
            "chunks": len(results),
        }
    
    def _extract_text(self, response) -> str:
        """
        Extrait proprement le texte depuis une réponse LangChain/Gemini.

        Compatible avec :
        - response.content = str
        - response.content = list[dict]
        - response.content = list contenant des blocs textuels
        """

        content = getattr(response, "content", response)

        # Cas 1 : réponse déjà sous forme de texte
        if isinstance(content, str):
            return content.strip()

        # Cas 2 : réponse sous forme de liste de blocs
        if isinstance(content, list):
            texts = []

            for block in content:
                if isinstance(block, str):
                    texts.append(block)

                elif isinstance(block, dict):
                    if block.get("type") == "text":
                        text = block.get("text")

                        if isinstance(text, str):
                            texts.append(text)

            return "".join(texts).strip()

        # Dernier recours
        return str(content).strip()


# ============================================================
# INSTANCE GLOBALE
# ============================================================

rag_service = RAGService()