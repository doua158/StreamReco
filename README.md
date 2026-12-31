# StreamReco

Moteur de recommandation de films en temps réel, construit sur le jeu de données MovieLens
`ml-latest-small` (100 836 notes, 610 utilisateurs, 9 724 films).

Quand un utilisateur note de nouveaux films, sa liste de recommandations se réorganise en quelques
secondes, sans réentraîner le modèle.

## Fonctionnalités

- Pipeline de données en flux : Redpanda (Kafka), Redis, MinIO
- Filtrage collaboratif écrit avec NumPy
- Réordonnancement en temps réel selon les genres récemment appréciés
- Interface Angular : film à la une, affiches TMDB, fiche détaillée, filtres par genre, recherche,
  liste personnelle, graphique des genres, thème clair ou sombre, affichage mobile
- Docker Compose et intégration continue avec GitHub Actions

## Architecture

```
producer ──► Redpanda ──► consumer ──► MinIO (bronze) ──► train.py ──► models/recs.json
                             │                                               │
                             └──► Redis (20 derniers films) ──┐              │
                                                              ▼              ▼
                  Angular ──► Spring Boot ──► FastAPI (réordonne les 50 candidats)
```

| Dossier | Contenu | Technologie |
|---|---|---|
| `app/` | collecte, entraînement, API de recommandation | Python 3.12, FastAPI |
| `backend/` | API publique | Java 21, Spring Boot |
| `frontend/` | interface web | Angular 22 |
| `tests/` | tests Python | pytest |

## Installation (Windows PowerShell)

Prérequis : Docker Desktop, Git et Python 3.12 ou 3.13.

```powershell
git clone https://github.com/doua158/StreamReco.git
cd StreamReco
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Invoke-WebRequest https://files.grouplens.org/datasets/movielens/ml-latest-small.zip -OutFile ml-latest-small.zip
```

### Affiches des films (facultatif)

Créer une clé sur [TMDB](https://www.themoviedb.org/settings/api), puis un fichier `.env` à la racine :

```
TMDB_KEY=votre_cle
```

Ce fichier est ignoré par Git. Sans clé, les cartes s'affichent avec un fond coloré.

## Premier lancement

1. Démarrer les services de données et le consumer :

```powershell
docker compose up -d --build redpanda redis minio consumer
```

2. Envoyer les notes (environ 35 minutes) :

```powershell
.\.venv\Scripts\python.exe -m app.producer
```

3. Quand le producer s'arrête, entraîner le modèle puis lancer l'application :

```powershell
.\.venv\Scripts\python.exe -m app.train
docker compose up -d --build
```

4. Ouvrir http://localhost:4200.

## Utilisation courante

```powershell
docker compose up -d    # démarrer
docker compose stop     # arrêter
```

## Démo temps réel

1. Sur la page, choisir l'utilisateur 1 et cliquer sur **Activer le direct**.
2. Simuler 20 notes dans un genre :

```powershell
.\.venv\Scripts\python.exe -m app.demo 1 Horror
```

La liste et le graphique des genres se mettent à jour. Les genres s'écrivent en anglais
(`Comedy`, `Animation`, `Sci-Fi`...). Les notes de démonstration ne sont pas utilisées pour
l'entraînement.

## Résultats (precision@10)

| Découpage | Films populaires | Modèle | Utilisateurs évalués |
|---|---|---|---|
| Par utilisateur (80 % / 20 %) | 0,069 | 0,096 | 595 |
| Date commune | 0,100 | 0,136 | 28 |

Les deux lignes n'évaluent pas les mêmes personnes : elles ne se comparent pas entre elles.
Pour les reproduire : `.\.venv\Scripts\python.exe -m app.compare`.

## Limites

- Le découpage par utilisateur permet une fuite temporelle ; le découpage à date commune n'évalue
  que 28 personnes.
- Le réordonnancement en temps réel est une règle écrite à la main et n'est pas évalué : les scores
  portent sur le modèle seul.
- Le modèle n'apprend les nouvelles notes qu'en relançant `train.py`.
- Projet local : identifiants MinIO par défaut, pas d'authentification.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q          # Python
cd backend; .\mvnw.cmd test; cd ..               # backend (Java 21)
cd frontend; npm ci; npm test; cd ..             # frontend (Node 22)
```

## Crédits

Données : [MovieLens](https://grouplens.org/datasets/movielens/) (GroupLens).
Affiches : [TMDB](https://www.themoviedb.org/). This product uses the TMDB API but is not endorsed
or certified by TMDB.
