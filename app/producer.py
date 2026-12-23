import csv
import io
import json
import os
import time
import urllib.request
import zipfile

import truststore
from confluent_kafka import Producer

from app.events import make_event

truststore.inject_into_ssl()

URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
LOCAL = "ml-latest-small.zip"


def load():
    if os.path.exists(LOCAL):
        return zipfile.ZipFile(LOCAL)
    return zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(URL).read()))


def read(archive, name):
    with archive.open(f"ml-latest-small/{name}") as f:
        return list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")))


def main():
    archive = load()
    genres = {int(m["movieId"]): m["genres"].split("|") for m in read(archive, "movies.csv")}
    ratings = sorted(read(archive, "ratings.csv"), key=lambda r: int(r["timestamp"]))
    producer = Producer({"bootstrap.servers": "localhost:9092"})
    print("Envoi des clics... (Ctrl + C pour arrêter)")
    for row in ratings:
        event = make_event(row, genres)
        producer.produce("clicks", key=str(event["user_id"]), value=json.dumps(event))
        producer.poll(0)
        time.sleep(0.02)
    producer.flush()


if __name__ == "__main__":
    main()