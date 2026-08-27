from __future__ import annotations

from datetime import datetime, timezone

from app.services.rag.rag_chain import (
    create_rag_chain,
    format_docs,
)
from app.services.rag.vector_store import (
    load_vector_store,
)


class RAGService:
    """
    Service RAG d'ORIENT'IA.

    Responsabilités :

    - charger ChromaDB ;
    - rechercher les documents pertinents ;
    - générer une réponse avec Gemini ;
    - préparer les sources pour l'API.
    """

    def __init__(self):
        self._chain = None
        self._retriever = None
        self._store = None

    # ========================================================
    # INITIALISATION LAZY
    # ========================================================

    def _ensure_initialized(self):
        """
        Initialise le RAG uniquement lorsqu'il est utilisé.

        Cela évite qu'une absence temporaire de ChromaDB
        empêche le démarrage complet du backend.
        """

        if (
            self._chain is not None
            and self._retriever is not None
        ):
            return

        self._chain, self._retriever = (
            create_rag_chain()
        )

    # ========================================================
    # RECHERCHE DES DOCUMENTS
    # ========================================================

    def retrieve(
        self,
        question: str,
    ) -> list:
        """
        Recherche les documents pertinents pour une question.
        """

        self._ensure_initialized()

        documents = (
            self._retriever.invoke(
                question
            )
        )

        return documents

    # ========================================================
    # EXTRACTION DU TITRE
    # ========================================================

    @staticmethod
    def _get_title(
        document,
    ) -> str:
        """
        Détermine le titre d'un document Markdown.
        """

        metadata = document.metadata

        title = metadata.get(
            "title"
        )

        if title:
            return str(title)

        source = metadata.get(
            "source",
            "Document",
        )

        source_name = str(
            source
        ).replace(
            "\\",
            "/",
        ).split("/")[-1]

        if source_name.lower().endswith(
            ".md"
        ):
            source_name = (
                source_name[:-3]
            )

        return source_name

    # ========================================================
    # EXTRACTION DE LA SOURCE
    # ========================================================

    @classmethod
    def _document_to_source(
        cls,
        document,
        index: int,
    ) -> dict:
        """
        Transforme un Document LangChain en objet Source
        compatible avec le schema API.
        """

        metadata = document.metadata

        source = metadata.get(
            "source"
        )

        title = cls._get_title(
            document
        )

        source_type = metadata.get(
            "source_type",
            "markdown",
        )

        # ----------------------------------------------------
        # Extrait limité pour le frontend
        # ----------------------------------------------------

        excerpt = (
            document.page_content
            or ""
        ).strip()

        max_excerpt_length = 500

        if len(excerpt) > (
            max_excerpt_length
        ):
            excerpt = (
                excerpt[
                    :max_excerpt_length
                ].rstrip()
                + "..."
            )

        # ----------------------------------------------------
        # ID
        # ----------------------------------------------------

        source_id = metadata.get(
            "id"
        )

        if not source_id:
            source_id = (
                f"rag-source-{index}"
            )

        return {
            "id": str(
                source_id
            ),
            "title": str(
                title
            ),
            "url": metadata.get(
                "url"
            ),
            "source_type": str(
                source_type
            ),
            "consulted_at": (
                datetime.now(
                    timezone.utc
                ).isoformat()
            ),
            "excerpt": excerpt,
        }

    # ========================================================
    # DEDUPLICATION DES SOURCES
    # ========================================================

    @staticmethod
    def _deduplicate_sources(
        sources: list[dict],
    ) -> list[dict]:
        """
        Supprime les sources dupliquées.
        """

        result = []
        seen = set()

        for source in sources:

            key = (
                source.get("url")
                or source.get("title")
                or source.get("id")
            )

            if key in seen:
                continue

            seen.add(key)
            result.append(
                source
            )

        return result

    # ========================================================
    # REPONSE RAG
    # ========================================================

    def answer(
        self,
        question: str,
    ) -> dict:
        """
        Génère une réponse RAG complète.
        """

        question = (
            question or ""
        ).strip()

        if not question:
            raise ValueError(
                "La question RAG ne peut pas être vide."
            )

        # ----------------------------------------------------
        # Initialisation
        # ----------------------------------------------------

        self._ensure_initialized()

        # ----------------------------------------------------
        # Recherche explicite
        #
        # Nous faisons la recherche nous-mêmes afin de
        # récupérer les documents et leurs métadonnées
        # pour les retourner au frontend.
        # ----------------------------------------------------

        documents = (
            self._retriever.invoke(
                question
            )
        )

        if not documents:
            return {
                "message": (
                    "Je n'ai pas trouvé suffisamment "
                    "d'informations dans les documents "
                    "disponibles pour répondre à cette question."
                ),
                "sources": [],
                "confidence": None,
                "uncertainty": (
                    "Aucun document pertinent "
                    "n'a été retrouvé."
                ),
            }

        # ----------------------------------------------------
        # Génération
        # ----------------------------------------------------

        context = format_docs(
            documents
        )

        # Le chain original attend une question et effectue
        # sa propre recherche. Pour éviter une incompatibilité
        # avec les documents déjà récupérés, nous utilisons
        # directement le prompt + LLM via la chaîne avec
        # une question enrichie.
        #
        # On utilise ici invoke(question) pour conserver
        # exactement le comportement du RAG original.
        #
        answer = self._chain.invoke(
            question
        )

        # ----------------------------------------------------
        # Sources
        # ----------------------------------------------------

        sources = [
            self._document_to_source(
                document,
                index,
            )
            for index, document
            in enumerate(
                documents,
                start=1,
            )
        ]

        sources = (
            self._deduplicate_sources(
                sources
            )
        )

        # ----------------------------------------------------
        # Confiance simple
        # ----------------------------------------------------

        confidence = min(
            1.0,
            len(documents) / 5.0,
        )

        return {
            "message": str(
                answer
            ).strip(),

            "sources": sources,

            "confidence": round(
                confidence,
                3,
            ),

            "uncertainty": None,
        }


# ============================================================
# INSTANCE GLOBALE
# ============================================================

rag_service = RAGService()