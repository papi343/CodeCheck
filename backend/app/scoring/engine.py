# Module de calcul de la note finale
# TODO (branche feat/scoring) : ajouter la vraie formule fixe (40% tests + 30% questions + 30% defi) et les flags


def compute_scores(
    tests_passed: int,
    tests_total: int,
    questions_correct: int,
    questions_total: int,
    challenge_passed: int,
    challenge_total: int,
) -> dict:
    # Placeholder temporaire sur main en attendant la branche de notation
    return {
        "scores": {
            "tests": 0.0,
            "questions": 0.0,
            "challenge": 0.0,
            "total": 0.0,
        },
        "flags": [],
        "formula": "pending",
    }
