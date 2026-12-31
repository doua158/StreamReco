import io
import json
import os
import time
import uuid

import redis
from confluent_kafka import Consumer
from minio import Minio

from app.events import liked_genres, to_jsonl

BATCH = 500


def main():
    consumer = Consumer({"bootstrap.servers": os.getenv("KAFKA_SERVERS", "localhost:9092"),
                         "group.id": "bronze",
                         "auto.offset.reset": "earliest", "enable.auto.commit": False})
    consumer.subscribe(["clicks"])
    cache = redis.Redis(host=os.getenv("REDIS_HOST", "localhost"), decode_responses=True)
    lake = Minio(os.getenv("MINIO_HOST", "localhost:9000"), "minioadmin", "minioadmin", secure=False)
    if not lake.bucket_exists("bronze"):
        lake.make_bucket("bronze")
    batch, last = [], time.time()
    while True:
        msg = consumer.poll(1.0)
        if msg and not msg.error():
            e = json.loads(msg.value())
            key = f"user:{e['user_id']}"
            cache.lpush(f"{key}:recent", e["movie_id"])
            cache.ltrim(f"{key}:recent", 0, 19)
            for genre in liked_genres(e):
                cache.zincrby(f"{key}:genres", 1, genre)
            if not e.get("demo"):
                batch.append(e)
        if batch and (len(batch) >= BATCH or time.time() - last > 10):
            data = to_jsonl(batch)
            name = f"clicks/{time.strftime('%Y-%m-%d')}/{uuid.uuid4().hex}.jsonl"
            lake.put_object("bronze", name, io.BytesIO(data), len(data))
            consumer.commit()  # seulement après écriture dans le lake
            batch, last = [], time.time()


if __name__ == "__main__":
    main()
