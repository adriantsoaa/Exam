# Registre des sources pour le RAG

# Registre des sources pour le RAG

## 1. Objet

Ce document constitue le **registre des sources de connaissances destinées à alimenter le RAG** (Retrieval-Augmented Generation).

Le registre décrit les sources fournies, leur contenu, leur rôle dans la base documentaire, leur niveau de priorité.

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
| `SRC-008` | `profils_filieres.json` | Référentiel d'orientation | JSON | Caractérisation détaillée des filières (intitulés, bacs, compétences, intérêts, environnement, débouchés) | Haute |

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

### SRC-008 — profils_filieres.json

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

