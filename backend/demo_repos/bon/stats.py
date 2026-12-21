"""Repo demo 1 : bon etudiant (code clair, lisible)."""


def moyenne(notes: list[float]) -> float:
    return sum(notes) / len(notes)


def mediane(notes: list[float]) -> float:
    triees = sorted(notes)
    n = len(triees)
    milieu = n // 2
    if n % 2 == 1:
        return triees[milieu]
    return (triees[milieu - 1] + triees[milieu]) / 2


def filtrer_valides(notes: list[float]) -> list[float]:
    return [n for n in notes if 0 <= n <= 20]


def mention(note: float) -> str:
    if note >= 16:
        return "Très bien"
    if note >= 14:
        return "Bien"
    if note >= 12:
        return "Assez bien"
    if note >= 10:
        return "Passable"
    return "Ajourné"
