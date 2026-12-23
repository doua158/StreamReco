import json
import time


def make_event(row, genres, now=None):
    """Transforme une note MovieLens en événement."""
    return {
        "user_id": int(row["userId"]),
        "movie_id": int(row["movieId"]),
        "rating": float(row["rating"]),
        "genres": genres.get(int(row["movieId"]), []),
        "ts": now if now is not None else time.time(),
    }


def liked_genres(event):
    """Genres à renforcer : seulement si le film a plu."""
    return event["genres"] if event["rating"] >= 3.5 else []


def to_jsonl(events):
    return "".join(json.dumps(e) + "\n" for e in events).encode()
