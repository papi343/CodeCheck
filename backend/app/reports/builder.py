import json
import uuid
from sqlalchemy.orm import Session

from app.db.models import Report, Submission
from app.llm.base import LLMClient
from app.scoring.engine import compute_scores


# Cree ou met a jour le rapport final d'une soumission dans la base
def build_or_refresh_report(db: Session, submission: Submission, llm: LLMClient) -> Report:
    correct_count = sum(1 for q in submission.questions if q.answer and q.answer.is_correct)

    # Appel au module scoring (placeholder pour l'instant, vraie formule sur feat/scoring)
    calc = compute_scores(
        tests_passed=submission.tests_passed,
        tests_total=submission.tests_total,
        questions_correct=correct_count,
        questions_total=len(submission.questions),
        challenge_passed=submission.challenge_passed,
        challenge_total=submission.challenge_total,
    )

    explanation = llm.generate_explanation({"scores": calc["scores"], "flags": calc["flags"]})
    suggestions = [
        "Gérer explicitement les listes vides (ex. lever ValueError au lieu de ZeroDivisionError).",
        "Ajouter des docstrings courtes sur chaque fonction pour clarifier le comportement attendu.",
    ]

    report = submission.report
    if report is None:
        report = Report(
            id=str(uuid.uuid4()),
            submission_id=submission.id,
            score_tests=calc["scores"]["tests"],
            score_questions=calc["scores"]["questions"],
            score_challenge=calc["scores"]["challenge"],
            score_total=calc["scores"]["total"],
            flags_json=json.dumps(calc["flags"], ensure_ascii=False),
            explanation_text=explanation,
            refactor_suggestions_json=json.dumps(suggestions, ensure_ascii=False),
        )
        db.add(report)
    else:
        report.score_tests = calc["scores"]["tests"]
        report.score_questions = calc["scores"]["questions"]
        report.score_challenge = calc["scores"]["challenge"]
        report.score_total = calc["scores"]["total"]
        report.flags_json = json.dumps(calc["flags"], ensure_ascii=False)
        report.explanation_text = explanation
        report.refactor_suggestions_json = json.dumps(suggestions, ensure_ascii=False)

    db.commit()
    db.refresh(report)
    return report
