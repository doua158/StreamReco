"""Informations affichées sur chaque film : genres, note moyenne, affiche."""
import csv
import io
import json
import os
import urllib.request
import zipfile
from functools import lru_cache

TMDB_KEY = os.getenv("TMDB_KEY", "")


def _lire(archive, nom):
    with archive.open(f"ml-latest-small/{nom}") as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8"))


with zipfile.ZipFile("ml-latest-small.zip") as z:
    genres = {int(r["movieId"]): r["genres"].split("|") for r in _lire(z, "movies.csv")}
    tmdb_ids = {int(r["movieId"]): r["tmdbId"] for r in _lire(z, "links.csv")}
    _sommes = {}
    for r in _lire(z, "ratings.csv"):
        total, nombre = _sommes.get(int(r["movieId"]), (0.0, 0))
        _sommes[int(r["movieId"])] = (total + float(r["rating"]), nombre + 1)
moyennes = {m: round(total / nombre, 1) for m, (total, nombre) in _sommes.items()}


@lru_cache(maxsize=2000)
def _chemin_affiche(tmdb_id):
    url = f"https://api.themoviedb.org/3/movie/{tmdb_id}?api_key={TMDB_KEY}"
    with urllib.request.urlopen(url, timeout=3) as reponse:
        return json.load(reponse).get("poster_path")


def affiche(movie_id):
    """Adresse de l'affiche, ou None (pas de clé, film absent, réseau coupé)."""
    if not TMDB_KEY or not tmdb_ids.get(movie_id):
        return None
    try:
        chemin = _chemin_affiche(tmdb_ids[movie_id])
    except (OSError, ValueError):
        return None
    return f"https://image.tmdb.org/t/p/w342{chemin}" if chemin else None


def fiche(movie_id, titre):
    return {"id": movie_id, "titre": titre,
            "genres": [g for g in genres.get(movie_id, []) if g != "(no genres listed)"],
            "note": moyennes.get(movie_id), "affiche": affiche(movie_id)}
