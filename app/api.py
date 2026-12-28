"""API : renvoie 10 films, réordonnés selon les goûts récents lus dans Redis."""
import csv
import io
import json
import os
import zipfile

import redis
from fastapi import FastAPI, HTTPException

from app.rerank import rerank
from app.train import titles

app = FastAPI(title="StreamReco")

with open("models/recs.json") as f:  # créé par train.py
    recs = json.load(f)
names = titles()
with zipfile.ZipFile("ml-latest-small.zip") as z, z.open("ml-latest-small/movies.csv") as f:
    genres = {int(r["movieId"]): r["genres"].split("|")
              for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8"))}
cache = redis.Redis(host=os.getenv("REDIS_HOST", "localhost"), decode_responses=True,
                    socket_connect_timeout=1, socket_timeout=1)


def recent_movies(user_id):
    try:
        return [int(m) for m in cache.lrange(f"user:{user_id}:recent", 0, 19)]
    except redis.RedisError:
        return []  # Redis indisponible : on garde le classement du modèle


@app.get("/recommendations/{user_id}")
def recommendations(user_id: int):
    candidates = recs.get(str(user_id))
    if candidates is None:
        raise HTTPException(status_code=404, detail="Utilisateur inconnu")
    movies = rerank(candidates, recent_movies(user_id), genres)
    return {"user_id": user_id, "films": [names.get(m, str(m)) for m in movies]}
