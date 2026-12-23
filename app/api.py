"""API : renvoie les 10 films recommandés à un utilisateur."""
import json

from fastapi import FastAPI, HTTPException

from app.train import titles

app = FastAPI(title="StreamReco")

with open("models/recs.json") as f:  # créé par train.py
    recs = json.load(f)
names = titles()


@app.get("/recommendations/{user_id}")
def recommendations(user_id: int):
    movies = recs.get(str(user_id))
    if movies is None:
        raise HTTPException(status_code=404, detail="Utilisateur inconnu")
    return {"user_id": user_id, "films": [names.get(m, str(m)) for m in movies]}