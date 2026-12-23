from app.events import liked_genres, make_event, to_jsonl

ROW = {"userId": "1", "movieId": "10", "rating": "4.0"}


def test_make_event():
    e = make_event(ROW, {10: ["Action"]}, now=0)
    assert (e["user_id"], e["movie_id"], e["genres"]) == (1, 10, ["Action"])


def test_low_rating_ignored():
    assert liked_genres({"rating": 2.0, "genres": ["Action"]}) == []


def test_jsonl():
    assert to_jsonl([{"a": 1}, {"a": 2}]).count(b"\n") == 2
