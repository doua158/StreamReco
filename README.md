# StreamReco

Moteur de recommandation de films, avec un pipeline de données en flux, sur MovieLens `ml-latest-small`
(100 836 notes, 610 utilisateurs, 9 724 films).

```
producer ──► Redpanda (Kafka) ──► consumer ──► MinIO (bronze) ──► train.py ──► models/recs.json
                                      └──► Redis (20 derniers films) ──┐             │
                                                                       ▼             ▼
                          Angular ──► Spring Boot ──► FastAPI (réordonne les 50 candidats)
```

## Lancer (Windows PowerShell)

Prérequis : Docker Desktop et Python 3.12 ou 3.13.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    docker compose up -d redpanda redis minio

Collecte (environ 35 minutes), dans deux terminaux :

    .\.venv\Scripts\python.exe -m app.consumer
    .\.venv\Scripts\python.exe -m app.producer

Quand le producer s'arrête, entraînement puis application :

    .\.venv\Scripts\python.exe -m app.train
    docker compose up -d --build

Ouvrir http://localhost:4200.

## Démo temps réel

Avec `app.consumer` lancé :

    .\.venv\Scripts\python.exe -m app.demo 1 Sci-Fi

Puis recharger les films de l'utilisateur 1 : la liste change sans réentraînement.

## Résultats (precision@10)

| Découpage | Films populaires | Modèle | Utilisateurs évalués |
|---|---|---|---|
| Par utilisateur (80 % / 20 %) | 0,069 | 0,096 | 595 |
| Date commune | 0,100 | 0,136 | 28 |

Les deux lignes n'évaluent pas les mêmes personnes : elles ne se comparent pas entre elles.
Reproduire : `python -m app.compare`.

## Limites

- Le découpage par utilisateur permet une fuite temporelle ; le découpage à date commune n'évalue que 28 personnes.
- Le réordonnancement en temps réel n'est pas évalué : les scores ci-dessus portent sur le modèle seul.
- Le modèle n'apprend les nouvelles notes qu'en relançant `train.py`.
- Projet local : identifiants MinIO par défaut, pas d'authentification.

## Tests

`python -m pytest -q`, `mvnw test` (backend), `npm test` (frontend). La CI GitHub Actions lance les trois.

Données : MovieLens, GroupLens.
