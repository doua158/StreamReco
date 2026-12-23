from app.train import clean, collaborative, matrix, split, top


def event(user, movie, ts, rating=5.0):
    return {"user_id": user, "movie_id": movie, "ts": ts, "rating": rating}


def test_clean_removes_duplicates():
    assert len(clean([event(1, 1, 0), event(1, 1, 9)])) == 1


def test_split_keeps_old_events_for_training():
    old, new = split([event(1, m, m) for m in range(10)])
    assert max(e["ts"] for e in old) < min(e["ts"] for e in new)


def test_recommends_unseen_similar_movie():
    events = [event(1, 10, 0), event(2, 10, 1), event(2, 20, 2), event(3, 30, 3)]
    users, movies = {1: 0, 2: 1, 3: 2}, {10: 0, 20: 1, 30: 2}
    liked, seen = matrix(events, users, movies)
    assert top(collaborative(liked, 0.5), seen, k=1)[0][0] == 1