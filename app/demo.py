"""Démo temps réel : une personne note 20 films d'un genre.

Usage : python -m app.demo 1 Sci-Fi   (le consumer doit tourner)
"""
import json
import sys

from confluent_kafka import Producer

from app.events import make_event
from app.producer import load, read


def main():
    user, genre = sys.argv[1], sys.argv[2]
    movies = read(load(), "movies.csv")
    genres = {int(m["movieId"]): m["genres"].split("|") for m in movies}
    chosen = [m for m in movies if genre in genres[int(m["movieId"])]][:20]
    if not chosen:
        sys.exit(f"Genre inconnu : {genre}")
    producer = Producer({"bootstrap.servers": "localhost:9092"})
    for movie in chosen:
        event = make_event({"userId": user, "movieId": movie["movieId"], "rating": "5.0"}, genres)
        event["demo"] = True  # pas enregistré dans le lake : ne fausse pas l'entraînement
        producer.produce("clicks", key=user, value=json.dumps(event))
    producer.flush()
    print(f"{len(chosen)} notes « {genre} » envoyées pour l'utilisateur {user}")


if __name__ == "__main__":
    main()
