import csv
import io
import json
import os
import sys
import zipfile

import numpy as np
from minio import Minio


def load_events():
    """Lit tous les fichiers du bucket bronze."""
    lake = Minio("localhost:9000", "minioadmin", "minioadmin", secure=False)
    events = []
    for obj in lake.list_objects("bronze", prefix="clicks/", recursive=True):
        response = lake.get_object("bronze", obj.object_name)
        events += [json.loads(line) for line in response.read().splitlines()]
        response.close()
        response.release_conn()
    return events


def clean(events):
    """Retire les doublons : un seul événement par (utilisateur, film)."""
    seen = {}
    for e in sorted(events, key=lambda e: e["ts"]):
        seen.setdefault((e["user_id"], e["movie_id"]), e)
    return list(seen.values())


def split(events, share=0.8):
    """Par utilisateur : les 80 % les plus anciens d'un côté, le reste de l'autre."""
    users = {}
    for e in sorted(events, key=lambda e: e["ts"]):
        users.setdefault(e["user_id"], []).append(e)
    old, new = [], []
    for history in users.values():
        cut = int(len(history) * share)
        old += history[:cut]
        new += history[cut:]
    return old, new


def matrix(events, users, movies):
    """Tableau utilisateurs x films : 1 si le film a plu (note >= 3,5)."""
    liked = np.zeros((len(users), len(movies)), dtype=np.float32)
    seen = np.zeros(liked.shape, dtype=bool)
    for e in events:
        u, m = users[e["user_id"]], movies[e["movie_id"]]
        seen[u, m] = True
        liked[u, m] = e["rating"] >= 3.5
    return liked, seen


def popularity(liked):
    return np.tile(liked.sum(axis=0), (len(liked), 1))


def collaborative(liked, alpha):
    """Filtrage collaboratif : des films aimés par les mêmes personnes."""
    weighted = liked / np.maximum(liked.sum(axis=0), 1) ** alpha
    return (liked @ weighted.T) @ weighted


def top(scores, seen, k=10):
    scores = np.where(seen, -np.inf, scores)
    return np.argsort(-scores, axis=1, kind="stable")[:, :k]


def precision(recs, truth):
    """Part des 10 films proposés que la personne a vraiment aimés ensuite."""
    active = np.where(truth.sum(axis=1) > 0)[0]
    return float(np.mean([truth[u, recs[u]].mean() for u in active]))


def titles():
    if not os.path.exists("ml-latest-small.zip"):
        return {}
    with zipfile.ZipFile("ml-latest-small.zip") as z, z.open("ml-latest-small/movies.csv") as f:
        rows = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8"))
        return {int(r["movieId"]): r["title"] for r in rows}


def main():
    events = clean(load_events())
    if not events:
        sys.exit("Le bucket bronze est vide.")
    users = {u: i for i, u in enumerate(sorted({e["user_id"] for e in events}))}
    movies = {m: i for i, m in enumerate(sorted({e["movie_id"] for e in events}))}
    print(f"{len(events)} notes, {len(users)} utilisateurs, {len(movies)} films")

    train, test = split(events)
    fit, valid = split(train)  # pour choisir le réglage sans regarder le test

    liked, seen = matrix(fit, users, movies)
    truth, _ = matrix(valid, users, movies)
    alpha = max([0.0, 0.25, 0.5, 0.75],
                key=lambda a: precision(top(collaborative(liked, a), seen), truth))

    liked, seen = matrix(train, users, movies)
    truth, _ = matrix(test, users, movies)
    base = precision(top(popularity(liked), seen), truth)
    model = precision(top(collaborative(liked, alpha), seen), truth)
    print(f"Films populaires : precision@10 = {base:.3f}")
    print(f"Mon modèle       : precision@10 = {model:.3f} (alpha = {alpha})")

    # Recommandations finales, avec tout l'historique
    liked, seen = matrix(events, users, movies)
    scores = collaborative(liked, alpha) if model > base else popularity(liked)
    ids = list(movies)
    recs = {u: [ids[m] for m in top(scores[i:i + 1], seen[i:i + 1], k=50)[0]] for u, i in users.items()}
    os.makedirs("models", exist_ok=True)
    with open("models/recs.json", "w") as f:
        json.dump(recs, f)
    names = titles()
    print("\n10 films pour l'utilisateur", next(iter(users)))
    for movie in recs[next(iter(users))][:10]:
        print(" -", names.get(movie, movie))


if __name__ == "__main__":
    main()