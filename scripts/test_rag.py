from __future__ import annotations

import sys
from pathlib import Path


# ============================================================
# AJOUT DE LA RACINE DU PROJET AU PYTHONPATH
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[1]

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


# ============================================================
# IMPORT DU SERVICE RAG
# ============================================================

from app.services.rag_service import rag_service


# ============================================================
# TESTS
# ============================================================

def main() -> None:

    questions = [
        "Quelles sont les filières proposées par l'ISPM ?",

        "Quel est le salaire moyen d'un diplômé de l'ISPM en 2026 ?",

        "Quelles formations sont disponibles en informatique à l'ISPM ?",
    ]

    for question in questions:

        print()
        print("=" * 80)
        print("QUESTION")
        print("=" * 80)
        print(question)

        print()
        print("=" * 80)
        print("REPONSE")
        print("=" * 80)

        try:

            result = rag_service.answer(
                question
            )

            print(
                result.get(
                    "message",
                    "",
                )
            )

            print()
            print("=" * 80)
            print("SOURCES")
            print("=" * 80)

            sources = result.get(
                "sources",
                [],
            )

            if not sources:

                print(
                    "Aucune source."
                )

            else:

                for source in sources:

                    print(
                        f"- {source.get('title', 'Source inconnue')}"
                    )

            print()
            print("=" * 80)
            print("NOMBRE DE CHUNKS")
            print("=" * 80)

            print(
                len(
                    result.get(
                        "results",
                        [],
                    )
                )
            )

        except Exception as error:

            print()
            print("=" * 80)
            print("ERREUR")
            print("=" * 80)

            print(
                type(error).__name__
            )

            print(
                str(error)
            )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    main()