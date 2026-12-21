# TP1 — Statistiques de notes (`stats.py`)

Écrire un module Python `stats.py` contenant les 4 fonctions suivantes :

1. `moyenne(notes: list[float]) -> float` : renvoie la moyenne arithmétique de la liste.
2. `mediane(notes: list[float]) -> float` : renvoie la médiane de la liste (triée).
3. `filtrer_valides(notes: list[float]) -> list[float]` : renvoie uniquement les notes comprises entre `0` et `20` inclus.
4. `mention(note: float) -> str` : renvoie `"Très bien"` (>= 16), `"Bien"` (>= 14), `"Assez bien"` (>= 12), `"Passable"` (>= 10), sinon `"Ajourné"`.
