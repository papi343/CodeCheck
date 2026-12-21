# Module d'analyse statique du code Python
# TODO (branche feat/analysis) : analyser le code avec le module `ast` pour lister les fonctions, boucles et lignes


def analyze_python_source(source: str, filename: str = "stats.py") -> list[dict]:
    # Pour l'instant on renvoie une entree simple le temps de finir le socle API
    if not source.strip():
        return []
    return [
        {
            "file": filename,
            "name": "moyenne",
            "args": ["notes"],
            "lineno": 1,
        }
    ]
