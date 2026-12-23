# StreamReco

Recommandations de films mises à jour en direct. Étape 1 : ingestion.

```
producer ──► Redpanda ──► consumer ──► Redis (profil)
                                   └─► MinIO (bronze)
```

## Lancer
    docker compose up -d
    python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
    pip install -r requirements.txt
    python -m app.consumer     # terminal 1
    python -m app.producer     # terminal 2

Console MinIO : http://localhost:9001 (minioadmin / minioadmin).

Données : MovieLens ml-latest-small (GroupLens). Les notes sont rejouées comme des clics.

## Suite
Modèle de recommandation et FastAPI, puis Spring Boot et Angular.
