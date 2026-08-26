from app.services.ml_service import ml_service


profile = {
    "serie_bac": "C",

    "note_mathematiques": 16,
    "note_physique_chimie": 15,
    "note_svt_biologie": 11,
    "note_francais": 13,
    "note_anglais": 14,
    "note_histoire_geo": 12,
    "note_economie_gestion": 10,
    "note_informatique_nsi": 17,

    "matieres_preferees": [
        "Maths",
        "Physique",
        "Informatique"
    ],

    "competences_declarees": [
        "Programmation",
        "Résolution de problèmes",
        "Travail en équipe"
    ],

    "centres_interet": [
        "Intelligence artificielle",
        "Nouvelles technologies"
    ],

    "activites_projets": [
        "Projet informatique personnel",
        "Participation à un hackathon"
    ],

    "preference_professionnelle": "Grande entreprise",

    "environnement_travail_souhaite": "bureau",
}


result = ml_service.predict_top_k(
    profile,
    top_k=3,
)

print()
print("======================================")
print("RESULTAT")
print("======================================")
print(result)