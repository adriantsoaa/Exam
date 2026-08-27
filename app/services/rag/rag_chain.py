from __future__ import annotations

import os

from dotenv import load_dotenv

from langchain_core.output_parsers import (
    StrOutputParser,
)
from langchain_core.prompts import (
    ChatPromptTemplate,
)
from langchain_google_genai import (
    ChatGoogleGenerativeAI,
)
from rich.console import Console

from app.services.rag.vector_store import (
    load_vector_store,
)


load_dotenv()

console = Console()


# ============================================================
# PROMPT RAG
# ============================================================

RAG_PROMPT = """
Tu es ORIENT'IA, un assistant spécialisé dans
l'orientation scolaire et professionnelle.

Réponds uniquement à partir du contexte documentaire
fourni.

Règles obligatoires :

1. N'invente aucune information.
2. Si le contexte ne permet pas de répondre,
   indique clairement que l'information n'est pas
   disponible dans les documents.
3. Réponds en français.
4. Réponds de manière claire, précise et structurée.
5. Ne présente pas une information comme certaine
   si elle n'est pas présente dans le contexte.
6. Lorsque c'est pertinent, indique les documents
   utilisés dans ta réponse.

Contexte documentaire :

{context}

Question de l'utilisateur :

{question}
"""


# ============================================================
# FORMATAGE DES DOCUMENTS
# ============================================================

def format_docs(
    documents: list,
) -> str:
    """
    Transforme les documents récupérés en contexte
    compréhensible par le LLM.
    """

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
            "",
        )

        if title:
            source_label = (
                f"{source} - {title}"
            )
        else:
            source_label = source

        parts.append(
            f"[Source {index}: "
            f"{source_label}]\n"
            f"{document.page_content}"
        )

    return "\n\n---\n\n".join(
        parts
    )


# ============================================================
# MODELE GEMINI
# ============================================================

def get_llm(
    model_name: str | None = None,
    temperature: float = 0.1,
):
    """
    Initialise le modèle Gemini utilisé pour générer
    les réponses RAG.
    """

    api_key = os.getenv(
        "GEMINI_API_KEY"
    )

    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY est absent "
            "des variables d'environnement."
        )

    model = (
        model_name
        or os.getenv(
            "RAG_LLM_MODEL",
            "gemini-3.6-flash",
        )
    )

    return ChatGoogleGenerativeAI(
        model=model,
        temperature=temperature,
        max_output_tokens=2048,
        google_api_key=api_key,
    )


# ============================================================
# CREATION DE LA CHAINE
# ============================================================

def create_rag_chain(
    model_name: str | None = None,
    temperature: float = 0.1,
):
    """
    Crée la chaîne RAG et retourne également le retriever.
    """

    store = load_vector_store()

    search_k = int(
        os.getenv(
            "RAG_TOP_K",
            "5",
        )
    )

    retriever = store.as_retriever(
        search_kwargs={
            "k": search_k,
        }
    )

    llm = get_llm(
        model_name=model_name,
        temperature=temperature,
    )

    prompt = (
        ChatPromptTemplate.from_template(
            RAG_PROMPT
        )
    )

    chain = (
        {
            "context": (
                retriever
                | format_docs
            ),
            "question": (
                lambda value: value
            ),
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return chain, retriever