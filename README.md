# Livrable 3 - Corpus et mécanisme reproductible de collecte

## 1. Nature du mécanisme

Le jeu de données destiné à l'entraînement du modèle ML (`synthetic_profiles_train.csv`, 3000 profils) n'est pas collecté mais **généré par un mécanisme paramétrique entièrement reproductible**, implémenté dans `ORIENTIA_generation_dataset.ipynb`. La reproductibilité est garantie par une graine aléatoire fixe (`SEED = 42`, appliquée à `random` et `numpy`) : toute ré-exécution du notebook produit exactement le même jeu de données, les mêmes identifiants (`SYN00001` à `SYN03000`) et le même rapport de contrôle.

Ce mécanisme se substitue à un corpus figé et présente l'avantage, exigé par le sujet, de documenter explicitement sa propre méthode de génération, ses hypothèses et ses biais potentiels (section 5 du sujet : *« Données destinées au Machine Learning »*).

## 2. Étapes du pipeline

1. **Catalogue de référence des 16 parcours ISPM** — construit à partir de `ispm-edu.com/filieres.php` (consulté le 26/08/2026), recoupé avec `annuaire.mg/ispm/` pour les séries de baccalauréat exigées au concours. Chaque parcours est associé à un poids d'effectif, des matières fortes (moyenne/écart-type ciblés), des compétences typiques, des centres d'intérêt typiques, un environnement de travail et des débouchés indicatifs.
2. **Génération profil par profil** — pour chaque profil : tirage du parcours "vrai" selon les poids d'effectif, tirage des notes par loi normale (matières fortes vs. niveau de fond hors spécialité), tirage de compétences/intérêts en mélangeant archétype et bruit hors-archétype, tirage d'activités et de préférence professionnelle.
3. **Calcul d'un score d'adéquation heuristique** (0,4·notes + 0,3·recouvrement compétences + 0,2·recouvrement intérêts + 0,1·environnement), utilisé à la fois comme cible auxiliaire et comme outil de contrôle de cohérence.
4. **Injection de bruit contrôlé**, avec ses hypothèses documentées :

| Paramètre | Valeur | Hypothèse modélisée |
|---|---|---|
| `P_LABEL_NOISE` | 10 % | le parcours "choisi" par le profil n'est pas toujours le mieux adapté (reflète un choix réel imparfait) |
| `P_AMBIGUOUS` | 15 % | profils hybrides entre deux parcours proches (même département) |
| `NOISE_*_HORS_ARCHETYPE` | 35 % | une partie des compétences/intérêts déclarés sort de l'archétype du parcours |
| `P_ENV_MISMATCH` | 25 % | l'environnement de travail souhaité ne correspond pas à l'archétype |
| `P_MISSING_ANY_FIELD` | 12 % | champs optionnels manquants, pour tester la robustesse |

5. **Rapport de contrôle de cohérence** généré automatiquement à chaque exécution (`synthetic_profiles_controles_coherence.txt`) : bornes des notes, unicité des identifiants, distribution des labels comparée aux poids cibles, taux de profils ambigus/incomplets, score d'adéquation moyen et taux de profils à faible adéquation (vérifié cohérent avec `P_LABEL_NOISE`).
6. **Export du catalogue de parcours** en JSON (`parcours_catalogue.json`), réutilisable comme point de départ du corpus documentaire RAG et de l'ontologie — sous réserve de vérification humaine face aux sources officielles avant intégration.

## 3. Biais et limites déclarés

- Les archétypes matière/compétence/intérêt par parcours sont des **hypothèses de travail de l'équipe**, non des données officielles vérifiées — à ne pas présenter comme telles dans l'assistant sans validation croisée avec le corpus documentaire officiel.
- Un jeu purement synthétique ne peut mesurer que la capacité du modèle à retrouver son propre générateur, pas sa capacité de généralisation réelle.

## 4. Articulation avec l'enquête terrain

Ce mécanisme ne produit que le **jeu d'entraînement**. Conformément au montage recommandé par le sujet, la **validation et le test** proviennent exclusivement des réponses réelles de l'enquête terrain (étudiants + professionnels), collectées séparément et documentées dans le registre de collecte (livrable 6). Le modèle n'est jamais réévalué sur le jeu synthétique seul : cela mesurerait la fidélité au générateur, pas la capacité à orienter de vrais candidats.

## 5. Fichiers produits (reproductibles à l'identique via `SEED=42`)

- `synthetic_profiles_train.csv` — 3000 profils synthétiques
- `synthetic_profiles_controles_coherence.txt` — rapport de contrôle
- `parcours_catalogue.json` — catalogue des 16 parcours, réutilisable pour le RAG/l'ontologie


# Livrable 4 - Registre des sources pour le RAG

## 1. Objet

Ce document constitue le **registre des sources de connaissances destinées à alimenter le RAG** (Retrieval-Augmented Generation).

Le registre décrit les sources fournies, leur contenu, leur rôle dans la base documentaire, leur niveau de priorité.

Les fichiers sources se trouvent dans le dossier "fichier_sources" et les fichiers .md après leur transformations en markdown se trouvent dans le dossier "documents"

---

## 2. Inventaire des sources

| ID source | Fichier / URL | Type | Format | Rôle dans le RAG | Priorité |
|---|---|---|---|---|---|
| `SRC-001` | `Matieres_par_filiere.xlsx` | Référentiel académique | XLSX | Matières enseignées par filière et niveau (L1 à M2) | Haute |
| `SRC-002` | `Serie_bacc.xlsx` | Référentiel d'admission | XLSX | Correspondance département / filière / série du baccalauréat | Haute |
| `SRC-003` | `https://ispm-edu.com/` | Source institutionnelle | Web | Informations générales sur l'ISPM | Haute |
| `SRC-004` | `https://ispm-edu.com/filieres.php` | Source institutionnelle | Web | Informations sur les filières | Haute |
| `SRC-005` | `https://ispm-edu.com/ispmdixit.php` | Source institutionnelle | Web | Informations institutionnelles / présentation | Moyenne |
| `SRC-006` | `https://ispm-edu.com/inscription.php` | Source institutionnelle | Web | Informations liées à l'inscription | Haute |
| `SRC-007` | `https://www.edm-talent.com/universites-informatiques-madagascar/ispm.html` | Source externe | Web | Informations externes complémentaires sur l'ISPM | Moyenne |
| `SRC-008` | `parcours_catalogue.json` | Référentiel d'orientation | JSON | Caractérisation détaillée des filières (intitulés, bacs, compétences, intérêts, environnement, débouchés) | Haute |

## 3. Description détaillée des sources

### SRC-001 — `Matieres_par_filiere.xlsx`

**Nature :** référentiel des matières par filière et niveau d'étude.

**Structure observée :**
- Mention
- Filière
- Matières L1
- Matières L2
- Matières L3
- Matières M1
- Matières M2

Le fichier contient **6 mentions** et **16 filières**.

**Mentions présentes :**
- Informatique et Télécommunication
- Génie Industriel
- Génie Civil et Architecture
- Biotechnologie et Agronomie
- Tourisme
- Techniques des Affaires

**Filières présentes :**
- IGGLIA
- ESIIA
- IMTICIA
- ISAIA
- EMII
- ICMP
- GCA
- IAA
- AEE
- PIP
- TEH
- CAA
- DTJA
- EMP
- FIC
- BIO (Tronc commun pour les IAA, PIP et AEE de L1 à L2)

**Utilisations RAG possibles :**
- retrouver les matières d'une filière ;
- retrouver les matières associées à un niveau (`L1`, `L2`, `L3`, `M1`, `M2`) ;
- répondre à des questions du type :
  - « Quelles sont les matières de L3 en IGGLIA ? »
  - « Quelles matières sont enseignées en M1 ? »
  - « Quelle filière contient telle matière ? »

---

### SRC-002 — `Serie_bacc.xlsx`

**Nature :** référentiel de correspondance entre les filières et les séries du baccalauréat.

**Structure observée :**
- Départements
- Filières
- Série du bacc

**Départements présents :**
- Informatique et Télécommunication
- Génie Industriel
- Génie Civil et Architecture
- Agronomie et Biotechnologie
- Tourisme

**Utilisations RAG possibles :**
- déterminer les séries de baccalauréat acceptées pour un département ou une filière ;
- répondre à des questions d'orientation et d'admission ;
- filtrer les filières selon une série de baccalauréat donnée.

---

### SRC-003 à SRC-006 — Site institutionnel ISPM

Ces sources correspondent aux pages du domaine officiel `ispm-edu.com`.

| ID | URL | Usage principal |
|---|---|---|
| `SRC-003` | `https://ispm-edu.com/` | Présentation générale |
| `SRC-004` | `https://ispm-edu.com/filieres.php` | Filières / formations |
| `SRC-005` | `https://ispm-edu.com/ispmdixit.php` | Présentation / informations institutionnelles |
| `SRC-006` | `https://ispm-edu.com/inscription.php` | Inscription |

**Priorité :** élevée, car ces pages constituent des sources institutionnelles directes.

**Règle de priorité recommandée dans le RAG :**

```text
Source institutionnelle officielle
    >
Référentiel Excel fourni
    >
Source web externe
```
---

### SRC-007 — Source externe EDM-Talent

**URL :**

```text
https://www.edm-talent.com/universites-informatiques-madagascar/ispm.html
```

**Nature :** source web externe.

**Rôle :**
- compléter les informations publiques disponibles sur l'ISPM ;
- fournir une source secondaire lorsque l'information est absente ou insuffisante dans les sources institutionnelles.

**Priorité :** moyenne.

**Précaution RAG :**

Cette source ne doit pas automatiquement remplacer une information contradictoire issue d'une source institutionnelle. En cas de contradiction, la source officielle doit être privilégiée, sous réserve d'une règle de validation métier.

---

### SRC-008 — parcours_catalogue.json

**Nature :** référentiel de caractérisation des filières et d'aide à l'orientation des étudiants. 

**Structure observée :**
Structure clé-valeur indexée par le code de la filière. Chaque filière contient les attributs suivants :
- departement : Département académique de rattachement  
- intitule : Intitulé complet et officiel de la filière  
- bac_vises : Séries de baccalauréat recommandées ou exigées  
- competences_typiques : Compétences clefs et savoir-faire associés  
- interets_typiques : Centres d'intérêt et domaines d'appétence des étudiants  
- environnement_typique : Cadre et environnement de travail privilégié (ex: bureau, laboratoire, terrain, atelier_chantier, contact_client, mixte)  
- debouches_indicatifs : Métiers, postes et débouchés professionnels cibles  

**Filières couvertes (16 filières) :**
- Informatique et Télécommunication : IGGLIA, ESIIA, IMTICIA, ISAIA  
- Techniques des Affaires : CAA, FIC, DTJA, EMP  
- Biotechnologie et Agronomie : IAA, PIP, AEE  
- Génie Industriel et Génie Civil : EMII, GCA, ICMP  
- Techniques du Tourisme : TEE, TEH  

**Utilisations RAG possibles :**
- Obtenir la signification exacte d'un sigle de filière (ex: IGGLIA = Informatique de Gestion, Génie Logiciel et Intelligence Artificielle).
- Alimenter un moteur de recommandation d'orientation (ex: recommander une filière selon le profil du bac, les appétences ou les compétences).  
- Répondre aux questions des candidats sur les débouchés et carrières après l'ISPM.  
- Répondre à des questions du type : « Quels sont les débouchés après la filière ESIIA ? », « Quelle filière choisir si j'aime la finance et les chiffres ? »,  « Quel est le cadre de travail typique pour un diplômé en GCA ou AEE ? »  

## 4. Taxonomie des sources

Les sources peuvent être classées selon les catégories suivantes :

| Catégorie | Sources | Fonction |
|---|---|---|
| `referentiel_academique` | `SRC-001` | Matières, niveaux, filières |
| `referentiel_admission` | `SRC-002` | Séries du baccalauréat et filières |
| `referentiel_orientation` | `SRC-008` | Profils détaillés des filières, compétences, intérêts et débouchés |
| `institutionnelle_officielle` | `SRC-003` à `SRC-006` | Informations officielles ISPM |
| `web_externe` | `SRC-007` | Informations complémentaires |

---

## 5. Hiérarchie de confiance recommandée

Pour les questions nécessitant une source de référence :

1. **Sources institutionnelles officielles ISPM** — priorité haute
2. **Référentiels structurés fournis par le projet** — priorité haute pour les données correspondantes
3. **Sources web externes** — priorité secondaire

En cas de contradiction, le système devra conserver les deux informations dans les métadonnées de provenance et éviter de masquer automatiquement le conflit.

---

## 6. Objectif du registre

Ce registre doit servir de référence unique pour :

- identifier les sources utilisées par le RAG ;
- assurer la traçabilité des réponses ;
- gérer les priorités entre sources ;
- éviter les doublons ;


# Livrable 5 - Jeu de données utilisé pour le Machine Learning

Ce fichier contient le jeu de données utilisé pour entraîner le(s) modèle(s) de Machine Learning d'ORIENT'IA

```
data/
├── synthetic_profiles_train.csv        ← le dataset (3000 profils)
```

## 1. Résumé

| | |
|---|---|
| **Fichier** | `synthetic_profiles_train.csv` |
| **Nombre de profils** | 3000 |
| **Nombre de colonnes** | 20 |
| **Génération** | Notebook `ORIENTIA_generation_dataset.ipynb`, entièrement paramétrique et reproductible (graine aléatoire fixée) |
| **Nature** | 100 % synthétique |
| **Usage prévu** | **Entraînement uniquement** — la validation et le test doivent provenir de l'enquête terrain (voir section 6) |

## 2. Méthode de génération

Le dataset est produit par un générateur procédural, pas par un jeu de règles déterministes strictes : pour chaque profil, un parcours cible est d'abord tiré (pondéré par un poids par parcours), puis un catalogue d'archétypes (matières fortes, compétences, centres d'intérêt, environnement de travail typiques par parcours) sert de base à la génération des notes et des déclarations de l'étudiant, avec plusieurs sources de bruit contrôlé superposées pour éviter un signal trop parfait.

### Catalogue de référence des 16 parcours

Construit à partir de **ispm-edu.com/filieres.php** (consulté le 26/08/2026), recoupé avec **annuaire.mg/ispm/** pour les séries de bac exigées au concours. Le catalogue encode des associations *plausibles* matière/compétence/intérêt par parcours — il n'invente aucune information officielle, mais ces associations restent des **hypothèses de travail de l'équipe**, non validées formellement auprès de l'ISPM.

### Paramètres de bruit appliqués (graine = 42)

| Paramètre | Valeur | Effet |
|---|---|---|
| `P_LABEL_NOISE` | 10 % | Le parcours étiqueté n'est pas toujours le mieux adapté au profil (bruit d'étiquette réaliste) |
| `P_AMBIGUOUS` | 15 % | Profil hybride, mélangeant l'archétype de deux parcours proches (même département) |
| `NOISE_COMPETENCES_HORS_ARCHETYPE` | 35 % | Part des compétences déclarées tirées hors de l'archétype du parcours |
| `NOISE_INTERETS_HORS_ARCHETYPE` | 35 % | Part des centres d'intérêt tirés hors archétype |
| `P_ENV_MISMATCH` | 25 % | L'environnement de travail souhaité ne correspond pas à l'archétype du parcours |
| `P_MISSING_ANY_FIELD` | 12 % | Fraction de profils avec au moins un champ optionnel manquant |

Les notes (0–20) sont tirées d'une loi normale : moyenne/écart-type propres à chaque matière forte de l'archétype, et une loi de fond (moyenne 11, écart-type 2,8) pour les matières hors spécialité — puis bornées à [4, 20].

### Score d'adéquation

Un score heuristique 0–1 (`score_adequation_parcours_recommande`) est calculé pour chaque profil : 40 % notes sur les matières fortes, 30 % recouvrement des compétences, 20 % recouvrement des centres d'intérêt, 10 % correspondance d'environnement. Il sert à la fois de contrôle de cohérence du jeu généré et de cible potentielle pour un modèle de scoring — **il doit être exclu des features d'entraînement d'un modèle de classification**, sous peine de fuite de données (il encode indirectement le label).

## 3. Description des colonnes

| Colonne | Type | Description |
|---|---|---|
| `id_profil` | identifiant | Identifiant synthétique (`SYN00001`...) |
| `serie_bac` | catégorielle | Série de bac (C, D, S, A2, Techniques_agricoles, Toute_serie) |
| `note_mathematiques` … `note_informatique_nsi` | numérique (8 colonnes) | Notes sur 20 dans les 8 matières évaluées |
| `matieres_preferees` | multi-label (`;`) | Matières fortes déclarées |
| `competences_declarees` | multi-label (`;`) | Compétences déclarées par l'étudiant |
| `centres_interet` | multi-label (`;`) | Centres d'intérêt déclarés |
| `activites_projets` | multi-label (`;`) | Activités/projets extrascolaires |
| `preference_professionnelle` | catégorielle | Type de carrière souhaité |
| `environnement_travail_souhaite` | catégorielle | Environnement de travail préféré |
| `parcours_recommande` | **cible (16 classes)** | Parcours étiqueté pour ce profil |
| `score_adequation_parcours_recommande` | numérique | Score heuristique — **à exclure des features** (fuite de données) |
| `profil_ambigu` | booléen | `True` si le profil a été généré comme hybride entre deux parcours proches |
| `source` | constante | Toujours `"synthetique"` |

## 4. Statistiques du fichier livré

- **3000 lignes, aucune ligne dupliquée par construction**
- **Valeurs manquantes** (uniquement sur champs optionnels, injectées volontairement) :
  `centres_interet` (120), `preference_professionnelle` (112), `environnement_travail_souhaite` (95), `activites_projets` (81)
- **Profils ambigus** : 480 / 3000 (16 %)
- **Répartition de `serie_bac`** : Toute_serie 1148, C 556, D 548, S 498, Techniques_agricoles 181, A2 69 — série **A2 nettement sous-représentée**
- **Score d'adéquation** : moyenne 0,74, écart-type 0,15, min 0,17, max 0,97

### Répartition des 16 classes (`parcours_recommande`)

| Parcours | Effectif | Parcours | Effectif |
|---|---|---|---|
| IGGLIA | 284 | ISAIA | 185 |
| CAA | 277 | TEH | 177 |
| IMTICIA | 228 | IAA | 174 |
| PIP | 198 | DTJA | 158 |
| ESIIA | 197 | EMP | 155 |
| GCA | 195 | AEE | 149 |
| EMII | 193 | ICMP | 134 |
| FIC | 186 | TEE | 110 |

Déséquilibre modéré (ratio classe majoritaire/minoritaire ≈ 2,6 — IGGLIA vs TEE), à prendre en compte dans l'évaluation par classe (F1 par parcours plutôt que seule accuracy globale).

## 5. Biais connus et limites (à assumer explicitement)

- **Jeu 100 % synthétique** : les associations matière/compétence/parcours reflètent les hypothèses de l'équipe, pas des choix réels d'étudiants ou de professionnels. Un modèle évalué uniquement sur ce jeu mesure sa capacité à retrouver la logique du générateur, pas sa capacité de généralisation à de vrais profils.
- **Bruit calibré, pas mesuré empiriquement** : les taux de bruit (10 %, 15 %, 35 %...) sont des choix arbitraires de l'équipe pour éviter un signal trop parfait, non calés sur des données réelles.
- **Série de bac A2 sous-représentée** (69/3000) : risque de performance dégradée du modèle pour cette population, à vérifier dans l'analyse d'erreurs.
- **Score d'adéquation corrélé au label** : à ne jamais utiliser comme feature (voir section 2).
- **Catalogue de parcours non revalidé formellement** : les archétypes matière/compétence par parcours doivent être confrontés au registre des sources officielles de l'équipe avant tout usage au-delà du prototype.

## 6. Utilisation prévue (entraînement / validation / test)

Conformément au sujet (Phase 1, section « Acquisition par enquête ») :

- **Entraînement** → ce fichier synthétique (`synthetic_profiles_train.csv`)
- **Validation / test** → réponses réelles de l'enquête terrain (étudiants + professionnels), collectées séparément et **non incluses dans ce fichier**

Ce montage permet de mesurer ce qui compte réellement : la capacité du modèle à généraliser de profils générés vers des profils déclarés par de vraies personnes. **Ne jamais réévaluer le modèle final uniquement sur ce jeu synthétique.**

## 7. Reproductibilité

Le fichier est intégralement reproductible via `ORIENTIA_generation_dataset.ipynb` (graine aléatoire fixée à 42, `N_PROFILES = 3000`). Le notebook exporte en complément :
- `synthetic_profiles_controles_coherence.txt` — rapport de contrôle de cohérence de la génération
- `parcours_catalogue.json` — catalogue des 16 parcours, réutilisable comme point de départ du corpus RAG et de l'ontologie (sous réserve de vérification humaine face au site officiel)

# Livrable 6 - Le questionnaire d’enquête, son registre de collecte et les réponses
Les fichiers questionnaire_orientia_etudiants.md et questionnaire_orientia_professionnels.md dans le dossier fichiers_sources

# Livrable 7 - Notebook d'analyse et d'entraînement ML

## 1. Présentation

Ce document explique le fonctionnement du notebook :

`ORIENTIA_analyse_entrainement_ML_FINAL.ipynb` dans le dossier notebooks

Ce notebook constitue la partie **Machine Learning** du projet ORIENT'IA. Il a pour objectif d'analyser des profils de candidats, d'entraîner plusieurs approches de classification/recommandation de parcours, de comparer leurs performances et de préparer le modèle pour son intégration dans l'assistant conversationnel.

Le notebook suit la démarche scientifique demandée dans le sujet :

- analyse exploratoire des données (EDA) ;
- nettoyage et préparation ;
- sélection des variables ;
- séparation des données ;
- modèle de référence ;
- comparaison d'au moins deux approches ML ;
- métriques adaptées ;
- analyse des erreurs ;
- étude des biais et des limites ;
- sauvegarde du modèle ;
- préparation de l'intégration dans l'agent.

> **Important :** le sujet indique que le modèle ML doit être utile au système d'orientation et ne doit pas rester isolé dans le notebook. Le modèle doit ensuite être appelé par l'agent comme une composante technique.

---

# 2. Objectif métier

ORIENT'IA est un assistant d'orientation pédagogique.

À partir du profil déclaré d'un candidat, le système cherche à produire une recommandation de parcours parmi les formations considérées dans le projet.

Le profil peut notamment contenir :

- les notes scolaires ;
- la série du baccalauréat ;
- les matières préférées ;
- les compétences déclarées ;
- les centres d'intérêt ;
- les activités ou projets ;
- la préférence professionnelle ;
- l'environnement de travail souhaité.

Le notebook transforme ces informations en variables exploitables par des modèles de Machine Learning.

Le résultat recherché n'est pas une décision officielle d'admission. Il s'agit d'une **aide à l'orientation**.

---

# 3. Rôle du Machine Learning dans ORIENT'IA

Le problème traité dans le notebook est une tâche de **classification/recommandation de parcours**.

Le modèle apprend une relation entre :

```text
Profil du candidat
        ↓
Variables d'entrée
        ↓
Modèle ML
        ↓
Parcours recommandé
```

Le notebook utilise également une logique Top-k afin de pouvoir proposer plusieurs parcours possibles plutôt qu'une seule réponse.

Cette approche est cohérente avec le sujet, qui autorise notamment :

- la classification vers un ou plusieurs parcours ;
- le classement des parcours selon leur compatibilité ;
- la prédiction d'un score d'adéquation ;
- un système de recommandation ;
- une approche hybride modèle + règles.

---

# 4. Données utilisées

## 4.1 Jeu d'entraînement synthétique

L'entrée principale du notebook est :

```text
./orientia_output/synthetic_profiles_train.csv
```

Ce fichier est produit par l'étape précédente de génération des profils synthétiques.

Le notebook réalise son premier découpage `train / holdout` à l'intérieur de ce jeu synthétique.

### Pourquoi utiliser des données synthétiques ?

Le sujet recommande une démarche dans laquelle les données synthétiques peuvent servir à l'entraînement, tandis que les réponses réelles de l'enquête servent ensuite à la validation et au test final.

Cela permet de construire et comparer rapidement les modèles pendant le développement.

### Limite importante

Un bon résultat obtenu sur les profils synthétiques ne signifie pas automatiquement que le modèle fonctionnera aussi bien sur de vrais candidats.

Le test sur les réponses réelles de l'enquête est donc indispensable.

---

# 5. Organisation générale du notebook

Le notebook suit globalement cette chaîne :

```text
Dataset synthétique
        ↓
Analyse exploratoire (EDA)
        ↓
Préparation des données
        ↓
Sélection des variables
        ↓
Train / Holdout
        ↓
Baseline naïve
        ↓
Baseline par règles
        ↓
Régression logistique
        ↓
Random Forest
        ↓
Comparaison des performances
        ↓
Analyse des erreurs
        ↓
Analyse des biais
        ↓
Choix du meilleur modèle
        ↓
Sauvegarde du modèle
        ↓
Intégration dans l'agent ORIENT'IA
```

---

# 6. Bibliothèques utilisées

Le notebook utilise principalement :

```python
pandas
numpy
matplotlib
scikit-learn
joblib
openpyxl
```

### Pandas

Utilisé pour :

- charger les données ;
- manipuler les DataFrames ;
- analyser les variables ;
- nettoyer les données.

### NumPy

Utilisé pour les opérations numériques et la génération/manipulation de valeurs.

### Matplotlib

Utilisé pour les visualisations.

### Scikit-learn

Utilisé pour :

- séparation train/test ;
- prétraitement ;
- encodage ;
- imputation ;
- modèles ML ;
- métriques ;
- matrice de confusion.

### Joblib

Utilisé pour sauvegarder le modèle entraîné.

### Openpyxl

Permet notamment de travailler avec les fichiers Excel si nécessaire.

---

# 7. Configuration

Le notebook définit notamment :

```python
INPUT_CSV = Path("./orientia_output/synthetic_profiles_train.csv")
OUTPUT_DIR = Path("./orientia_output")
RANDOM_STATE = 42
```

## RANDOM_STATE

La valeur `42` permet de rendre certaines opérations aléatoires reproductibles.

Ainsi, lorsque le notebook est relancé avec les mêmes données et les mêmes paramètres, les résultats du découpage et de l'entraînement restent autant que possible reproductibles.

---

# 8. Catalogue des parcours

Le notebook contient un catalogue de référence des parcours utilisés par le projet.

Ce catalogue sert notamment :

1. à structurer les parcours ;
2. à construire la baseline par règles ;
3. à aider la génération/interprétation des profils ;
4. à fournir des informations aux fonctions d'orientation.

Le catalogue ne doit pas être confondu avec les prédictions du modèle.

On distingue :

```text
Informations de référence
        ≠
Prédiction du modèle ML
        ≠
Règle pédagogique
        ≠
Réponse générée par le LLM
```

Cette séparation est importante pour la traçabilité du système.

---

# 9. Analyse exploratoire des données — EDA

La première étape consiste à comprendre le dataset avant l'entraînement.

Le notebook examine notamment :

- le nombre de lignes ;
- le nombre de colonnes ;
- les types de données ;
- les valeurs manquantes ;
- la distribution des variables ;
- la distribution des classes/parcours ;
- les variables catégorielles ;
- les variables numériques.

L'objectif est de répondre à des questions comme :

```text
Combien de profils avons-nous ?
Quelles sont les variables disponibles ?
Existe-t-il des valeurs manquantes ?
Les classes sont-elles équilibrées ?
Certaines variables sont-elles très rares ?
Les données semblent-elles cohérentes ?
```

Cette étape est importante parce qu'un modèle ML ne doit pas être entraîné sans comprendre les données utilisées.

---

# 10. Préparation des données

Le notebook applique les opérations nécessaires pour transformer les données brutes en variables utilisables par les modèles.

Les opérations comprennent notamment :

- imputation des valeurs manquantes ;
- encodage des variables catégorielles ;
- normalisation des variables numériques lorsque nécessaire ;
- transformation des variables multi-étiquettes ;
- construction du jeu de variables `X` ;
- construction de la cible `y`.

Le pipeline de prétraitement utilise les outils de `scikit-learn`.

---

# 11. Variables d'entrée

Le profil d'exemple utilisé dans le notebook contient notamment :

```python
note_mathematiques
note_physique_chimie
note_svt_biologie
note_francais
note_anglais
note_histoire_geo
note_economie_gestion
note_informatique_nsi
serie_bac
matieres_preferees
competences_declarees
centres_interet
activites_projets
preference_professionnelle
environnement_travail_souhaite
```

Ces variables représentent différents aspects du profil candidat.

La sélection définitive des variables doit rester cohérente avec les données réellement disponibles et avec le problème métier.

---

# 12. Variable cible

La variable cible représente le ou les parcours que le modèle doit apprendre à recommander.

Le modèle ne doit pas utiliser directement cette information comme variable d'entrée.

Schématiquement :

```text
X = profil candidat
        ↓
     modèle ML
        ↓
y = parcours recommandé
```

Il faut donc éviter toute fuite d'information entre `X` et `y`.

---

# 13. Séparation des données

Le notebook sépare les données en :

```text
TRAIN
  ↓
utilisé pour apprendre

HOLDOUT
  ↓
utilisé pour comparer les modèles
```

La séparation est stratifiée lorsque cela est applicable afin de conserver une représentation des classes.

Le `holdout` est utile pour comparer les modèles pendant le développement.

## Attention

Le holdout synthétique n'est **pas** le test final du système.

Le notebook prévoit ensuite une étape où les réponses réelles de l'enquête seront utilisées comme jeu de test final.

---

# 14. Baseline naïve

Avant d'utiliser un modèle complexe, le notebook construit une baseline.

La baseline permet d'avoir un point de comparaison simple.

Si un modèle ML ne fait pas mieux qu'une stratégie extrêmement simple, son intérêt doit être remis en question.

Le principe est :

```text
Baseline
     ↓
Performance minimale de référence

Modèle ML
     ↓
Doit apporter une amélioration mesurable
```

---

# 15. Baseline par règles

Le notebook utilise également un moteur de règles lié au catalogue des parcours.

Cette baseline permet de comparer :

```text
Règles pédagogiques
        VS
Machine Learning
```

Cela permet de voir si l'apprentissage statistique apporte réellement une valeur supplémentaire.

Le système final peut également combiner modèle et règles.

---

# 16. Modèle 1 — Régression logistique

Le premier modèle ML est une **régression logistique multiclasse**.

Malgré son nom, elle peut être utilisée pour une tâche de classification.

Elle cherche à estimer la probabilité qu'un profil appartienne à différentes classes/parcours.

Conceptuellement :

```text
Profil candidat
      ↓
Régression logistique
      ↓
Probabilités des parcours
      ↓
Classement
      ↓
Top-1 / Top-k
```

### Avantage

La régression logistique est relativement simple et constitue une bonne référence pour comparer une méthode plus complexe.

---

# 17. Modèle 2 — Random Forest

Le deuxième modèle est un **Random Forest Classifier**.

Il combine plusieurs arbres de décision.

Schéma simplifié :

```text
Profil
 ├── Arbre 1
 ├── Arbre 2
 ├── Arbre 3
 ├── ...
 └── Arbre N
        ↓
  décision combinée
        ↓
 parcours prédit
```

L'intérêt est de disposer d'une seconde approche ML différente de la régression logistique.

---

# 18. Pourquoi comparer deux modèles ?

Le sujet demande une comparaison d'au moins deux approches.

Le notebook compare notamment :

```text
Baseline naïve
Baseline par règles
Régression logistique
Random Forest
```

La comparaison permet de répondre à :

- Quel modèle fonctionne le mieux ?
- Le ML améliore-t-il les baselines ?
- Quel modèle généralise le mieux sur le holdout ?
- Les performances sont-elles équilibrées entre les parcours ?

Le meilleur modèle ne doit pas être choisi uniquement à partir de l'accuracy.

---

# 19. Métriques

Le notebook calcule plusieurs métriques.

## Accuracy

Proportion de prédictions correctes.

```text
Accuracy =
prédictions correctes / nombre total de prédictions
```

Elle donne une vision globale mais n'est pas suffisante seule.

---

## Precision

La précision indique, parmi les prédictions d'une classe, combien sont correctes.

---

## Recall

Le rappel indique la capacité du modèle à retrouver correctement les exemples d'une classe.

---

## F1-score

Le F1 combine précision et rappel.

Le notebook utilise notamment le **F1 macro**, qui donne le même poids à chaque classe.

C'est particulièrement intéressant lorsqu'il existe un déséquilibre entre les parcours.

---

## Top-3 Accuracy

Le modèle peut fournir plusieurs recommandations.

Une prédiction est considérée comme correcte si le bon parcours apparaît parmi les trois premières propositions.

```text
Profil
 ↓
1. ISAIA
2. IGGLIA
3. ...
```

Si le parcours attendu est dans ce Top-3, la recommandation est comptée comme correcte pour cette métrique.

Cette métrique est particulièrement pertinente pour un système d'orientation où plusieurs parcours peuvent être compatibles avec un profil.

---

# 20. Matrice de confusion

La matrice de confusion permet d'observer les erreurs entre les différentes classes.

Elle permet par exemple d'identifier qu'un parcours est souvent confondu avec un autre.

Ce type d'analyse est plus informatif qu'une simple accuracy.

---

# 21. Analyse des erreurs

Le notebook construit également des prédictions du holdout afin d'identifier les erreurs.

Un fichier est exporté :

```text
orientia_output/predictions_holdout.csv
```

Il permet de regarder :

```text
profil
parcours réel
parcours prédit
correct / incorrect
```

L'objectif est de comprendre **pourquoi** le modèle se trompe.

---

# 22. Analyse des biais

Le notebook analyse notamment les performances selon :

- le département/parcours recommandé ;
- la série de baccalauréat.

Cette analyse permet de détecter des différences de performance entre groupes.

Une bonne performance moyenne peut cacher une mauvaise performance pour une classe particulière.

Le projet doit donc documenter les biais et les limites.

---

# 23. Données synthétiques et données réelles

C'est un point essentiel du projet.

Le notebook prévoit :

```text
DONNÉES SYNTHÉTIQUES
       ↓
entraînement
       ↓
comparaison des modèles
       ↓
modèle retenu
       ↓
RÉPONSES RÉELLES
       ↓
test final
```

Le notebook contient une étape à compléter lorsque l'enquête terrain sera gelée.

Elle doit appliquer le même pipeline de préparation aux réponses réelles puis comparer les performances.

Un écart important entre les performances synthétiques et réelles peut révéler un problème de généralisation.

---

# 24. Sauvegarde du modèle

Le notebook sauvegarde le modèle sélectionné avec `joblib`.

Fichier :

```text
orientia_output/modele_orientation.joblib
```

Il sauvegarde également les encodeurs nécessaires :

```text
orientia_output/encodeurs_multilabel.joblib
```

Ces fichiers permettent au reste de l'application d'utiliser le modèle sans devoir réentraîner le modèle à chaque requête.

---

# 25. Export des résultats

Le notebook exporte notamment :

```text
orientia_output/resultats_modeles.csv
orientia_output/predictions_holdout.csv
orientia_output/modele_orientation.joblib
orientia_output/encodeurs_multilabel.joblib
```

### `resultats_modeles.csv`

Contient la comparaison des performances des approches.

### `predictions_holdout.csv`

Contient les prédictions permettant l'analyse des erreurs.

### `modele_orientation.joblib`

Contient le modèle entraîné retenu.

### `encodeurs_multilabel.joblib`

Contient les encodeurs nécessaires pour certaines variables multi-étiquettes.

---

# 26. Intégration dans l'agent conversationnel

Le notebook ne s'arrête pas à l'entraînement.

Il prépare des fonctions utilisables par l'agent :

```text
classer_parcours()
calculer_adequation()
identifier_points_forts()
analyser_profil()
```

## `classer_parcours()`

Utilise le modèle ML pour classer les parcours selon le profil.

## `calculer_adequation()`

Produit un score basé sur les règles pédagogiques prévues dans le notebook.

## `identifier_points_forts()`

Identifie certains points forts à partir du profil et des règles définies.

## `analyser_profil()`

Fonction composite qui combine les résultats du modèle et les règles.

Le résultat distingue explicitement les sources :

```text
Résultat du modèle ML
        +
Règle pédagogique
        +
Informations du profil
```

Cette distinction est importante pour la traçabilité.

---

# 27. Exemple de profil

Le notebook contient un profil fictif de démonstration comprenant par exemple :

```python
profil_exemple = {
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
        "Informatique_NSI"
    ],
    "competences_declarees": [
        "programmation",
        "resolution_de_problemes"
    ],
    "centres_interet": [
        "intelligence_artificielle",
        "nouvelles_technologies"
    ],
    "activites_projets": [
        "Projet informatique personnel"
    ],
    "preference_professionnelle": "Creer sa propre entreprise",
    "environnement_travail_souhaite": "bureau"
}
```

Ce profil est uniquement un exemple permettant de tester le fonctionnement.

---

# 28. Avertissement sur les recommandations

Le résultat du modèle ne doit pas être présenté comme une vérité absolue.

ORIENT'IA est un outil d'aide à l'orientation.

Une recommandation peut dépendre :

- de la qualité des données ;
- du volume du dataset ;
- des biais présents dans les données ;
- de la qualité des données synthétiques ;
- des variables disponibles ;
- de la qualité du test réel ;
- des informations pédagogiques disponibles.

Le système doit reconnaître l'incertitude lorsqu'il manque des informations.

---

# 29. Limites actuelles

## 29.1 Volume des données

Le sujet indique que l'enquête peut ne produire que quelques centaines de réponses au mieux.

Cela limite la précision statistique.

## 29.2 Auto-sélection

Les personnes qui répondent à l'enquête ne représentent pas nécessairement toute la population étudiante.

## 29.3 Étiquette imparfaite

Le parcours choisi historiquement par un étudiant n'est pas forcément le parcours qui lui convenait réellement.

Un modèle entraîné sur ces choix peut donc reproduire certains biais.

## 29.4 Données synthétiques

Les données synthétiques sont utiles pour développer le modèle, mais elles ne remplacent pas la validation sur des profils réels.

## 29.5 Généralisation

Le modèle doit être testé sur les réponses réelles pour mesurer le transfert entre données synthétiques et données réellement collectées.

---

# 30. Ce que le notebook ne fait pas encore

Lorsque les réponses de l'enquête seront gelées, il faudra compléter l'étape de test réel.

Le notebook prévoit notamment :

```python
real_survey = pd.read_csv(
    "./orientia_output/reponses_enquete_test.csv"
)
```

Puis :

```text
réponses réelles
      ↓
même pipeline de préparation
      ↓
modèle retenu
      ↓
prédictions
      ↓
métriques réelles
      ↓
comparaison synthétique / réel
```

Il faudra également reprendre l'analyse des erreurs et des biais sur ce vrai jeu de test.

---

# 31. Protocole d'évaluation global

Le sujet prévoit également un protocole d'au moins **32 cas de test** pour le système complet.

Les catégories comprennent notamment :

- questions factuelles sur les formations ;
- comparaisons entre parcours ;
- profils nécessitant une recommandation ML ;
- questions nécessitant plusieurs sources ou étapes ;
- informations absentes du corpus ;
- questions ambiguës ou profils incomplets ;
- tests de sécurité et prompt injection ;
- cas sensibles aux biais ;
- provenance des données et refus du profilage psychologique.

Le notebook ML constitue donc seulement **une partie** de l'évaluation globale d'ORIENT'IA.

---

# 32. Comment exécuter le notebook

## Étape 1 — Installer les dépendances

Dans le terminal :

```bash
pip install -U pandas numpy scikit-learn matplotlib joblib openpyxl
```

## Étape 2 — Préparer le dataset

Placer :

```text
synthetic_profiles_train.csv
```

dans :

```text
orientia_output/
```

## Étape 3 — Ouvrir le notebook

Ouvrir :

```text
ORIENTIA_analyse_entrainement_ML_FINAL.ipynb
```

avec Jupyter Notebook ou VS Code.

## Étape 4 — Exécuter les cellules dans l'ordre

Le notebook est conçu pour être exécuté de haut en bas.

## Étape 5 — Vérifier les résultats

Vérifier notamment :

```text
resultats_modeles.csv
predictions_holdout.csv
modele_orientation.joblib
encodeurs_multilabel.joblib
```

---

# 33. Résumé du pipeline

```text
                    ORIENT'IA
                        │
                        ▼
          synthetic_profiles_train.csv
                        │
                        ▼
              Analyse exploratoire
                        │
                        ▼
             Prétraitement des données
                        │
                        ▼
                Séparation train
                   / holdout
                        │
          ┌─────────────┼─────────────┐
          ▼             ▼             ▼
       Baseline      Logistic      Random
        naïve        Regression     Forest
          │             │             │
          └─────────────┼─────────────┘
                        ▼
               Comparaison métriques
                        │
                        ▼
                Analyse des erreurs
                        │
                        ▼
                 Analyse des biais
                        │
                        ▼
                  Modèle retenu
                        │
                        ▼
                modèle_orientation.joblib
                        │
                        ▼
              Agent conversationnel
                        │
                        ▼
             Recommandation argumentée
```

---

# 34. Conclusion

Ce notebook constitue le composant ML d'ORIENT'IA.

Il permet de :

1. comprendre les données ;
2. préparer les données ;
3. construire des références simples ;
4. entraîner plusieurs modèles ;
5. comparer leurs performances ;
6. analyser les erreurs ;
7. étudier certains biais ;
8. sauvegarder le modèle ;
9. préparer son utilisation par l'agent conversationnel.

Le résultat du modèle doit être considéré comme une **aide à l'orientation** et non comme une décision officielle d'admission.

La prochaine étape essentielle est de remplacer/compléter le holdout synthétique par les **réponses réelles anonymisées de l'enquête**, puis de mesurer la généralisation du modèle.

# Livrable 8 - Modèle entraîné / script permettant de le reproduire

Le notebook (`ORIENTIA_entrainement_modele_ML.ipynb`) qui est le script permettant reproduire modèle situé dans le dossier notebooks implémente la démarche scientifique attendue pour l'entraînement d'un modèle de recommandation de parcours d'études : EDA, nettoyage, sélection de variables, stratégie de split, modèles de référence, comparaison d'approches ML, métriques, analyse des erreurs, étude des biais, et exposition du modèle comme outil pour l'agent conversationnel.

Les modèles entraînés se trouvent dans le dossier models

## ⚠️ Point important

Le split train/holdout réalisé dans ce notebook reste **interne au jeu de données synthétique** (`synthetic_profiles_train.csv`, généré par un notebook précédent). Il sert à itérer rapidement pendant le hackathon, mais **ne remplace pas** le test final sur les réponses réelles de l'enquête terrain, qui doit être branché en section 8 dès qu'il est disponible.

## Entrée / Sortie

- **Entrée :** `./orientia_output/synthetic_profiles_train.csv`
- **Sorties (dans `./orientia_output/`) :**
  - `modele_orientation.joblib` — le meilleur modèle entraîné (pipeline scikit-learn complet)
  - `encodeurs_multilabel.joblib` — les `MultiLabelBinarizer` utilisés pour les champs multi-labels

## Dépendances

```
pandas, numpy, scikit-learn, matplotlib, joblib
```

## Structure du notebook

1. **Catalogue de référence des parcours** — Dictionnaire `PARCOURS` décrivant les 16 archétypes de filières de l'ISPM (département, bac visés, matières fortes, compétences, intérêts, environnement de travail, débouchés). Sert à la fois de base pour la génération synthétique, de baseline "moteur de règles" (section 5) et pour les outils pédagogiques de l'agent (section 9).

2. **Chargement et analyse exploratoire (EDA)** — Chargement du CSV, vérification des valeurs manquantes, distribution de la variable cible (`parcours_recommande`), histogrammes des notes, taux de profils ambigus/incomplets.

3. **Nettoyage et sélection des variables**
   - Colonnes exclues : `id_profil`, `source` (sans valeur prédictive), `score_adequation_parcours_recommande` (fuite de cible), `profil_ambigu` (métadonnée de génération, gardée pour l'analyse de biais).
   - Features conservées : 8 notes numériques (`note_*`), variables catégorielles (`serie_bac`, `preference_professionnelle`, `environnement_travail_souhaite`), variables multi-labels encodées en multi-hot (`matieres_preferees`, `competences_declarees`, `centres_interet`, `activites_projets`).

4. **Stratégie de séparation des données** — Split stratifié 75/25 sur le jeu synthétique + pipeline de prétraitement (`ColumnTransformer` : imputation + standardisation pour le numérique, imputation + one-hot pour le catégoriel, passthrough pour le multi-label).

5. **Modèles de référence (baselines)**
   - Baseline naïve : classe majoritaire (`DummyClassifier`).
   - Baseline experte : moteur de règles sans ML, qui recalcule un score d'adéquation profil/archétype pour chacun des 16 parcours et retourne l'argmax.

6. **Comparaison de deux approches ML** — Régression logistique multiclasse (linéaire, interprétable) vs Random Forest (non linéaire, capture les interactions). Métriques : accuracy, precision/recall/F1 macro, top-3 accuracy. Le meilleur modèle est sélectionné sur le F1 macro, avec rapport de classification et matrice de confusion.

7. **Analyse des erreurs** — Taux d'erreur global, ventilé par profils ambigus et par score d'adéquation initial faible ; exemples concrets d'erreurs.

8. **Étude des biais et des limites** — Performance par département et par série de bac (détection de biais systématiques). Rappel explicite que toute l'évaluation ci-dessus compare le modèle à un holdout synthétique issu du même générateur que le train : elle mesure la capacité du modèle à retrouver les règles du générateur, **pas** sa capacité de généralisation réelle. Emplacement réservé pour brancher les réponses de l'enquête terrain une fois gelées.

9. **Intégration obligatoire : outils pour l'agent conversationnel** — Sauvegarde du modèle et des encodeurs, puis exposition de 4 fonctions-outils, chacune renvoyant un champ `source` explicite pour distinguer ce qui vient du modèle ML de ce qui vient d'une règle pédagogique :
   - `classer_parcours(profil, top_k)` → top-k parcours par probabilité (source : `modele_ml`)
   - `calculer_adequation(profil, code_parcours)` → score d'adéquation via règle pédagogique explicite (source : `regle_pedagogique`)
   - `identifier_points_forts(profil)` → matières/compétences/intérêts saillants (source : `regle_pedagogique`)
   - `analyser_profil(profil, top_k)` → outil composite combinant les trois précédents, avec avertissement sur les limites du système

## Utilisation rapide

```bash
pip install pandas numpy scikit-learn matplotlib joblib
jupyter notebook ORIENTIA_entrainement_modele_ML.ipynb
```

Puis exécuter les cellules dans l'ordre. Le modèle final et les encodeurs sont sauvegardés automatiquement dans `./orientia_output/`.

## Limites à retenir

- Le holdout est **synthétique** : les métriques obtenues sont optimistes et ne valent pas comme mesure de généralisation à de vrais candidats.
- `score_adequation_parcours_recommande` ne doit jamais être utilisé comme feature (fuite de cible).
- La baseline "règles" utilise les mêmes hypothèses que le générateur de données : sa performance est un plafond optimiste, pas une vraie mesure de qualité.

# Livrable 9 - Jeu d'évaluation
Le fichier Reponses_enquete_validation.csv dans le dossier notebooks

# Livrable 10 - Résultats d'évaluation
Les résultats d'évaluations sont obtenus en exécutant la fonction evaluer_sur_donnees_reelles(csv_path, nom_split) dans le notebook ORIENTIA_entrainement_modele_ML.ipynb

# Livrable 11 - Schéma d’architecture
                    ORIENT'IA
                        │
                        ▼
          synthetic_profiles_train.csv
                        │
                        ▼
              Analyse exploratoire
                        │
                        ▼
             Prétraitement des données
                        │
                        ▼
                Séparation train
                   / holdout
                        │
          ┌─────────────┼─────────────┐
          ▼             ▼             ▼
       Baseline      Logistic      Random
        naïve        Regression     Forest
          │             │             │
          └─────────────┼─────────────┘
                        ▼
               Comparaison métriques
                        │
                        ▼
                Analyse des erreurs
                        │
                        ▼
                 Analyse des biais
                        │
                        ▼
                  Modèle retenu
                        │
                        ▼
                modèle_orientation.joblib
                        │
                        ▼
              Agent conversationnel
                        │
                        ▼
             Recommandation argumentée

# Livrable 12 — Une note présentant les limites, les biais et les risques

Cette note se trouve dans la section 8 du notebook `ORIENTIA_entrainement_modele_ML.ipynb` (« Étude des biais et des limites ») en explicitant les mécanismes en jeu, leurs conséquences possibles, et les actions de mitigation associées. Le fichier est dans le dossier notebooks

---

## 1. Limite fondamentale : l'évaluation repose sur un holdout synthétique

**Constat.** Le split train/holdout (75/25) utilisé pour toutes les métriques du notebook (accuracy, F1 macro, top-3 accuracy, matrice de confusion) est réalisé **au sein du même jeu de données synthétique**, généré par le même processus probabiliste que les données d'entraînement.

**Pourquoi c'est un problème.** Le holdout n'est pas un échantillon indépendant du monde réel : il partage exactement les mêmes règles de génération (associations matière/compétence/intérêt par parcours, distributions de notes, poids des parcours) que le train. Le modèle est donc évalué sur sa capacité à **retrouver les règles du générateur**, pas sur sa capacité à **généraliser à de vrais candidats** dont les profils peuvent s'écarter de ces hypothèses.

**Conséquence concrète.** Les scores obtenus (accuracy, F1 macro, top-3 accuracy) doivent être interprétés comme un **plafond optimiste**, potentiellement très supérieur à la performance réelle sur des réponses d'enquête terrain. Un écart important entre performance synthétique et performance réelle est même l'issue attendue, pas un signe d'anomalie.

**Mitigation prévue / à réaliser.**
- Dès que les réponses de l'enquête terrain sont gelées (fin J1), elles doivent remplacer le holdout synthétique comme unique jeu de test de référence (section 8 du notebook, cellule réservée à cet effet).
- Toute communication de performance du modèle (démo, rapport final, jury) doit mentionner explicitement si les chiffres proviennent du holdout synthétique ou du test réel.

---

## 2. Fuite de cible potentielle : `score_adequation_parcours_recommande`

**Constat.** Cette colonne est calculée à partir du label lui-même au moment de la génération synthétique.

**Risque.** Si elle était utilisée comme feature d'entraînement, le modèle apprendrait essentiellement à lire une information dérivée de la réponse — un cas classique de *data leakage* qui produirait une accuracy artificiellement excellente sur les données synthétiques, totalement inexploitable sur de vrais candidats (cette colonne n'existe pas pour eux).

**Mitigation appliquée.** La colonne est explicitement exclue des features (section 3 du notebook) et n'est réutilisée que comme variable d'**audit** pour l'analyse d'erreurs (section 7) et de biais (section 8) — jamais donnée au modèle en entrée. Ce garde-fou doit être vérifié à chaque évolution du pipeline de features.

---

## 3. Biais lié aux profils ambigus

**Constat.** Une partie des profils synthétiques a été générée comme **hybride** entre deux parcours (`profil_ambigu`), pour simuler des candidats aux intérêts partagés.

**Risque.** Le modèle est structurellement moins fiable sur ces profils : le taux d'erreur mesuré sur les profils ambigus est comparé à celui des profils non ambigus dans le notebook (section 7). Si l'écart est important, cela signifie que le modèle échoue précisément là où l'orientation est la plus utile — chez les candidats indécis, qui sont probablement surreprésentés parmi les vrais utilisateurs de l'outil.

**Conséquence pour le produit final.** Un système qui affiche une seule recommandation avec une fausse confiance sur un profil ambigu peut orienter un candidat vers une voie qui ne lui correspond pas autant que l'alternative écartée de justesse.

**Mitigation.**
- Le top-3 accuracy est déjà suivi en plus de l'accuracy top-1, ce qui est cohérent avec une présentation de plusieurs parcours possibles plutôt qu'un verdict unique.
- Recommandation : dans l'agent conversationnel, toujours présenter au moins 2-3 parcours (via `classer_parcours(top_k=3)`) plutôt qu'un choix unique, en particulier lorsque les probabilités des meilleurs candidats sont proches.

---

## 4. Biais lié à un score d'adéquation initial faible

**Constat.** Le notebook segmente les erreurs selon que le score d'adéquation du profil à son propre label (au moment de la génération) était déjà faible (< 0.4).

**Risque.** Un profil avec un score d'adéquation faible signale un label « limite » dès la génération — le modèle n'a pas vraiment tort de se tromper, c'est le label de référence lui-même qui était incertain. Sans cette ventilation, on risquerait d'imputer au modèle des erreurs qui relèvent en réalité du bruit inhérent au processus de génération.

**Conséquence.** Cela invite à ne pas viser une accuracy proche de 100 % comme objectif : une partie non nulle des cas est intrinsèquement ambiguë même dans les données d'entraînement.

---

## 5. Biais systématiques par département et par série de bac

**Constat.** Le notebook calcule le F1 par département de rattachement des parcours et par série de bac déclarée, pour repérer si certains groupes sont structurellement moins bien servis par le modèle.

**Risque.** Si un département (ex. filières techniques ou agricoles, moins représentées dans le catalogue avec des poids plus faibles — voir `poids` dans `PARCOURS`, certains parcours pèsent 0.04-0.05 contre 0.10 pour IGGLIA) ou une série de bac obtient systématiquement un F1 plus faible, cela peut refléter :
- un déséquilibre de classes (parcours sous-représentés dans les données d'entraînement, donc moins bien appris) ;
- un déséquilibre de features (matières fortes ou compétences moins discriminantes pour certains parcours) ;
- un biais hérité du catalogue de référence lui-même, qui a servi à générer les données.

**Conséquence pour l'équité.** Un candidat de série "Toute_serie" ou orienté vers un parcours à faible poids (ex. TEE, ICMP, DTJA, EMP à 0.04-0.06) pourrait recevoir des recommandations moins fiables qu'un candidat série C/D/S orienté vers un parcours majoritaire (IGGLIA à 0.10), simplement parce que le modèle a vu moins d'exemples de ce profil.

**Mitigation.**
- Documenter systématiquement les métriques par sous-groupe (déjà fait en section 8) dans tout rapport de performance, pas seulement l'accuracy globale.
- Envisager un rééquilibrage (pondération de classes, sur-échantillonnage) si le déséquilibre se confirme sur les données réelles.
- Vérifier si le déséquilibre observé sur synthétique se reproduit sur le test réel — un déséquilibre présent uniquement en synthétique serait un artefact du générateur, pas un vrai problème d'équité.

---

## 6. Biais hérité du catalogue de référence (`PARCOURS`)

**Constat.** Le catalogue de 16 archétypes qui sert à la fois à générer les données synthétiques et à construire la baseline experte a été constitué à partir de deux sources web (site de l'ISPM et un annuaire), recoupées manuellement, avec une note explicite dans le code indiquant que le contenu **doit être vérifié humainement avant toute réutilisation officielle**.

**Risque.** Toute erreur, approximation ou parti pris dans ce catalogue (séries de bac exigées, compétences typiques associées à un parcours, poids relatif de chaque filière) se propage :
- dans les données synthétiques d'entraînement (le modèle apprend des associations qui reflètent le catalogue, pas nécessairement la réalité du terrain) ;
- dans la baseline experte (qui utilise directement ces mêmes hypothèses — sa performance élevée n'est donc pas une preuve de qualité, mais un effet de circularité, comme le notebook le souligne explicitement) ;
- potentiellement dans le graphe de connaissances / RAG s'il est réutilisé tel quel sans revérification.

**Mitigation.** Le code source du catalogue précise déjà qu'il doit être confronté au registre de sources de l'équipe et vérifié face au site officiel avant toute présentation comme prérequis officiel. Cette vérification humaine doit être tracée (qui a vérifié, quand, avec quelle source) avant intégration dans un livrable destiné aux candidats.

---

## 7. Limites propres à la comparaison des modèles ML

**Régression logistique vs Random Forest** : le choix du meilleur modèle se fait uniquement sur le F1 macro obtenu sur le holdout synthétique (section 1 ci-dessus rappelle les limites de cette mesure). Points de vigilance additionnels :
- Le Random Forest, plus flexible, est également plus susceptible de sur-apprendre les régularités spécifiques du générateur synthétique (y compris ses biais), ce qui peut le faire paraître supérieur sur le holdout synthétique sans que cela se vérifie sur données réelles.
- Aucune validation croisée (k-fold) n'est réalisée ; le split unique 75/25 signifie que les métriques peuvent varier selon le tirage aléatoire (`RANDOM_STATE` fixé à 42, donc reproductible mais non représentatif de la variance réelle).

**Mitigation possible.** Ajouter une validation croisée stratifiée pour estimer la variance des métriques, en particulier avant de figer le choix du modèle pour la présentation finale.

---

## 8. Risques liés à l'usage final (orientation de vrais candidats)

Au-delà des limites techniques ci-dessus, l'usage prévu du modèle — orienter de vrais candidats vers une filière — introduit des risques qui dépassent la seule performance statistique :

- **Faux sentiment d'objectivité.** Une recommandation chiffrée (probabilité, score) peut être perçue par un candidat ou sa famille comme plus « scientifique » ou définitive qu'elle ne l'est, alors qu'elle repose en partie sur des données synthétiques et un catalogue non entièrement vérifié.
- **Confusion entre sources d'information.** Le sujet exige explicitement que l'agent distingue ce qui vient du modèle ML, des règles pédagogiques, des documents, et du LLM — c'est pourquoi chaque fonction-outil du notebook (section 9) renvoie un champ `source` (`modele_ml` ou `regle_pedagogique`). Ce garde-fou doit être préservé dans l'interface finale présentée aux utilisateurs, pas seulement dans les logs internes.
- **Absence de valeur décisionnelle officielle.** Le notebook inclut déjà un avertissement dans `analyser_profil()` rappelant que la sortie « ne remplace pas l'avis d'un conseiller pédagogique ni une décision officielle d'admission ». Ce message doit rester visible côté utilisateur final, pas seulement dans le JSON retourné par l'outil.

**Mitigation.** Conserver et renforcer, dans l'interface de l'agent conversationnel, l'affichage systématique : (1) de la source de chaque information, (2) du niveau d'incertitude (probabilités, top-3 plutôt que top-1), (3) de l'avertissement sur la non-substitution à un conseiller humain.

---

## 9. Synthèse des actions de mitigation prioritaires

| # | Limite / biais | Action de mitigation | Statut |
|---|---|---|---|
| 1 | Holdout synthétique optimiste | Remplacer par le test sur l'enquête terrain dès qu'elle est gelée | À faire (section 8, cellule réservée) |
| 2 | Fuite de cible | Exclusion de `score_adequation_parcours_recommande` des features | Fait |
| 3 | Profils ambigus | Toujours présenter un top-3, pas un top-1 | Fait (top-3 déjà implémenté) |
| 4 | Score d'adéquation initial faible | Ne pas viser une accuracy proche de 100 % ; contextualiser les erreurs | Fait (analyse en section 7) |
| 5 | Biais par département / série de bac | Suivre les métriques par sous-groupe sur le test réel | Fait sur synthétique ; à refaire sur réel |
| 6 | Biais du catalogue de référence | Vérification humaine tracée avant réutilisation officielle | À faire |
| 7 | Absence de validation croisée | Ajouter un k-fold stratifié avant de figer le modèle final | À faire |
| 8 | Faux sentiment d'objectivité / confusion des sources | Conserver l'affichage de la source et de l'avertissement dans l'interface finale | À vérifier côté UI |

---

## 10. Conclusion

L'ensemble des biais et limites documentés ici découle d'une même cause racine : **le modèle est entraîné et évalué sur des données synthétiques**, générées à partir d'un catalogue de référence lui-même partiellement vérifié. Cela ne disqualifie pas la démarche — elle est explicitement pensée comme une itération rapide pendant le hackathon — mais impose que **toute performance annoncée soit qualifiée** (synthétique vs réelle) et que **le passage au test sur l'enquête terrain reste la priorité absolue** avant toute présentation du modèle comme fiable pour de vrais candidats.
