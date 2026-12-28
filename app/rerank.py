"""Réordonne les candidats selon les derniers films notés (temps réel)."""
from collections import Counter

WEIGHT = 4.0  # importance des goûts récents face au classement du modèle


def rerank(candidates, recent, genres, k=10):
    """candidates : films du modèle, du meilleur au moins bon.
    recent : derniers films notés par la personne.
    genres : {film: [genres]}."""
    taste = Counter(g for movie in recent for g in genres.get(movie, []))
    total = sum(taste.values())

    def score(item):
        rank, movie = item
        names = genres.get(movie, [])
        affinity = sum(taste[g] for g in names) / (total * len(names)) if total and names else 0
        return (1 - rank / len(candidates)) + WEIGHT * affinity

    unseen = [(rank, m) for rank, m in enumerate(candidates) if m not in recent]
    return [m for _, m in sorted(unseen, key=score, reverse=True)][:k]
