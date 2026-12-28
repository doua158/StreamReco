from app.rerank import rerank

GENRES = {1: ["Comedy"], 2: ["Comedy"], 3: ["Horror"], 9: ["Horror"]}


def test_without_recent_keeps_model_order():
    assert rerank([1, 2, 3], [], GENRES) == [1, 2, 3]


def test_recent_taste_moves_film_up():
    assert rerank([1, 2, 3], [9], GENRES)[0] == 3


def test_recently_rated_film_is_hidden():
    assert 1 not in rerank([1, 2, 3], [1], GENRES)
