from app.services.ml_service import ml_service


profil_test = {
    "note_mathematiques": 16.0,
    "note_physique_chimie": 15.0,
    "note_svt_biologie": 9.0,
    "note_francais": 12.0,
    "note_anglais": 11.0,
    "note_histoire_geo": 8.0,
    "note_economie_gestion": 12.0,
    "note_informatique_nsi": 15.0,

    "serie_bac": "S",

    "matieres_preferees": [
        "Mathematiques",
        "Informatique_NSI",
    ],

    "competences_declarees": [
        "programmation",
        "resolution_de_problemes",
    ],

    "centres_interet": [
        "intelligence_artificielle",
        "nouvelles_technologies",
    ],

    "activites_projets": [
        "Projet informatique personnel",
    ],

    "preference_professionnelle": (
        "Creer sa propre entreprise"
    ),

    "environnement_travail_souhaite": "bureau",
}


result = ml_service.predict_top_k(
    profil_test,
    top_k=3
)

print(result)