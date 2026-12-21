"""Repo demo 2 : code qui passe tous les tests publics mais l'etudiant ne maitrise pas le code."""
from functools import reduce


def moyenne(notes: list[float]) -> float:
    total = reduce(lambda acc, x: acc + x, notes)
    return total / len(notes)


def mediane(notes: list[float]) -> float:
    ordered = sorted(notes)
    size = len(ordered)
    mid = size // 2
    return ordered[mid] if size % 2 else (ordered[mid - 1] + ordered[mid]) / 2


def filtrer_valides(notes: list[float]) -> list[float]:
    return list(filter(lambda v: 0 <= v <= 20, notes))


def mention(note: float) -> str:
    seuils = [(16, "Très bien"), (14, "Bien"), (12, "Assez bien"), (10, "Passable")]
    for seuil, label in seuils:
        if note >= seuil:
            return label
    return "Ajourné"
