"""Compare le découpage par utilisateur et le découpage à date commune."""
import csv
import io
import zipfile

from app.train import collaborative, matrix, popularity, precision, split, top


def load_ratings():
    """Lit les notes avec leur vraie date (celle de MovieLens)."""
    with zipfile.ZipFile("ml-latest-small.zip") as z, z.open("ml-latest-small/ratings.csv") as f:
        rows = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8"))
        return [{"user_id": int(r["userId"]), "movie_id": int(r["movieId"]),
                 "rating": float(r["rating"]), "ts": int(r["timestamp"])} for r in rows]


def split_date(events, share=0.8):
    """Une seule date pour tous : avant = apprentissage, après = test."""
    ordered = sorted(events, key=lambda e: e["ts"])
    cut = ordered[int(len(ordered) * share)]["ts"]
    return ([e for e in ordered if e["ts"] < cut],
            [e for e in ordered if e["ts"] >= cut])


def prepare(old, new, users, movies):
    liked, seen = matrix(old, users, movies)
    truth, _ = matrix(new, users, movies)
    truth[~seen.any(axis=1)] = 0  # personne sans historique : pas évaluée
    return liked, seen, truth


def evaluate(name, cut, events, users, movies):
    train, test = cut(events)
    liked, seen, truth = prepare(*cut(train), users, movies)  # choix d'alpha
    alpha = max([0.0, 0.25, 0.5, 0.75],
                key=lambda a: precision(top(collaborative(liked, a), seen), truth))
    liked, seen, truth = prepare(train, test, users, movies)
    base = precision(top(popularity(liked), seen), truth)
    model = precision(top(collaborative(liked, alpha), seen), truth)
    count = int((truth.sum(axis=1) > 0).sum())
    print(f"{name:16} | populaires {base:.3f} | modèle {model:.3f} "
          f"| alpha {alpha} | {count} utilisateurs évalués")


def main():
    events = load_ratings()
    users = {u: i for i, u in enumerate(sorted({e["user_id"] for e in events}))}
    movies = {m: i for i, m in enumerate(sorted({e["movie_id"] for e in events}))}
    evaluate("Par utilisateur", split, events, users, movies)
    evaluate("Date commune", split_date, events, users, movies)


if __name__ == "__main__":
    main()