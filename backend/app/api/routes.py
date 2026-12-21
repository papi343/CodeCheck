import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, Header, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.schemas import (
    AnswersSubmit,
    AnswersSubmittedResponse,
    AssignmentOut,
    ChallengeResponse,
    ChallengeResult,
    ChallengeSubmit,
    QuestionDetailReport,
    QuestionPublic,
    QuestionTarget,
    ReportResponse,
    ReportScores,
    SubmissionCreate,
    SubmissionCreated,
    SubmissionListItem,
    SubmissionStateResponse,
    TeacherValidationRequest,
)
from app.config import TEACHER_PIN
from app.db.database import get_db
from app.db.models import Answer, Assignment, Question, Report, Submission
from app.orchestrator import get_language_adapter, get_llm_client, process_submission_pipeline
from app.reports.builder import build_or_refresh_report

router = APIRouter(prefix="/api", tags=["CodeCheck"])


# Liste des TP disponibles (permet de voir le code de classe et le prof)
@router.get("/assignments", response_model=list[AssignmentOut])
def list_assignments(db: Session = Depends(get_db)):
    rows = db.scalars(select(Assignment)).all()
    return [
        AssignmentOut(
            id=a.id,
            class_code=a.class_code,
            teacher_name=a.teacher_name,
            title=a.title,
            language=a.language,
            challenge_target_file=a.challenge_target_file,
        )
        for a in rows
    ]


# L'etudiant soumet son repo GitHub -> on lance le traitement en arriere-plan
@router.post("/submissions", response_model=SubmissionCreated)
def create_submission(
    payload: SubmissionCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    assignment = db.get(Assignment, payload.assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail=f"TP introuvable : {payload.assignment_id}")

    sub_id = str(uuid.uuid4())
    submission = Submission(
        id=sub_id,
        assignment_id=payload.assignment_id,
        student_name=payload.student_name.strip(),
        repo_url=str(payload.repo_url),
        status="queued",
    )
    db.add(submission)
    db.commit()

    background_tasks.add_task(process_submission_pipeline, sub_id)
    return SubmissionCreated(submission_id=sub_id, status="queued")


# Vue enseignant : liste toutes les soumissions (avec filtre par TP/classe)
@router.get("/submissions", response_model=list[SubmissionListItem])
def list_submissions(
    assignment_id: str | None = Query(default=None, description="Filtre par code TP / classe"),
    db: Session = Depends(get_db),
):
    stmt = select(Submission).order_by(Submission.created_at.desc())
    if assignment_id:
        stmt = stmt.where(Submission.assignment_id == assignment_id)
    rows = db.scalars(stmt).all()

    result: list[SubmissionListItem] = []
    for sub in rows:
        rep = sub.report
        result.append(
            SubmissionListItem(
                submission_id=sub.id,
                assignment_id=sub.assignment_id,
                student_name=sub.student_name,
                status=sub.status,
                tests_passed=sub.tests_passed,
                tests_total=sub.tests_total,
                score_total=rep.score_total if rep else None,
                flags=json.loads(rep.flags_json) if rep else [],
                teacher_validation=rep.teacher_validation if rep else None,
                created_at=sub.created_at,
            )
        )
    return result


# Route appelee en polling par le front pour suivre l'avancement de l'analyse
@router.get("/submissions/{submission_id}", response_model=SubmissionStateResponse)
def get_submission(submission_id: str, db: Session = Depends(get_db)):
    sub = db.get(Submission, submission_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Soumission introuvable.")
    return SubmissionStateResponse(
        submission_id=sub.id,
        assignment_id=sub.assignment_id,
        student_name=sub.student_name,
        repo_url=sub.repo_url,
        status=sub.status,
        tests_passed=sub.tests_passed,
        tests_total=sub.tests_total,
        error=sub.error_message,
        created_at=sub.created_at,
    )


# Renvoie les 3 questions a l'etudiant (sans jamais envoyer correct_answer !)
@router.get("/submissions/{submission_id}/questions", response_model=list[QuestionPublic])
def get_questions(submission_id: str, db: Session = Depends(get_db)):
    sub = db.get(Submission, submission_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Soumission introuvable.")
    if sub.status != "ready":
        raise HTTPException(status_code=409, detail=f"Questions non disponibles (statut : {sub.status}).")

    return [
        QuestionPublic(
            question_id=q.id,
            type=q.type,
            target=QuestionTarget(
                file=q.target_file, function=q.target_function, lineno=q.target_lineno
            ),
            text=q.prompt_text,
            choices=json.loads(q.choices_json),
            computed_by=q.computed_by,
        )
        for q in sub.questions
    ]


# Enregistre les reponses de l'etudiant et les compare automatiquement aux reponses attendues
@router.post("/submissions/{submission_id}/answers", response_model=AnswersSubmittedResponse)
def submit_answers(submission_id: str, payload: AnswersSubmit, db: Session = Depends(get_db)):
    sub = db.get(Submission, submission_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Soumission introuvable.")
    if sub.status != "ready":
        raise HTTPException(status_code=409, detail=f"Soumission non prête (statut : {sub.status}).")

    questions_map: dict[str, Question] = {q.id: q for q in sub.questions}
    answered = 0
    correct = 0

    for item in payload.answers:
        q = questions_map.get(item.question_id)
        if not q:
            raise HTTPException(status_code=400, detail=f"Question invalide : {item.question_id}")
        is_ok = item.answer.strip() == q.correct_answer.strip()
        if q.answer is None:
            db.add(
                Answer(
                    id=str(uuid.uuid4()),
                    question_id=q.id,
                    given_answer=item.answer.strip(),
                    is_correct=is_ok,
                )
            )
        else:
            q.answer.given_answer = item.answer.strip()
            q.answer.is_correct = is_ok
        answered += 1
        if is_ok:
            correct += 1

    db.commit()
    return AnswersSubmittedResponse(
        submission_id=sub.id,
        answered=answered,
        correct=correct,
        total=len(sub.questions),
    )


# Recupere l'enonce du defi et le code sauvegarde de l'etudiant pour l'editeur Monaco
@router.get("/submissions/{submission_id}/challenge", response_model=ChallengeResponse)
def get_challenge(submission_id: str, db: Session = Depends(get_db)):
    sub = db.get(Submission, submission_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Soumission introuvable.")
    assignment = db.get(Assignment, sub.assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="TP introuvable.")

    return ChallengeResponse(
        prompt=assignment.challenge_prompt,
        target_file=assignment.challenge_target_file,
        starter_code=sub.source_code_snapshot or "",
    )


# Soumission du code modifie -> lancement des tests caches
@router.post("/submissions/{submission_id}/challenge", response_model=ChallengeResult)
def submit_challenge(submission_id: str, payload: ChallengeSubmit, db: Session = Depends(get_db)):
    sub = db.get(Submission, submission_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Soumission introuvable.")
    if sub.status != "ready":
        raise HTTPException(status_code=409, detail=f"Soumission non prête (statut : {sub.status}).")

    assignment = db.get(Assignment, sub.assignment_id)
    if not assignment:
        raise HTTPException(status_code=404, detail="TP introuvable.")

    adapter = get_language_adapter()
    res = adapter.run_challenge_tests(
        modified_code=payload.code,
        target_file=assignment.challenge_target_file,
        hidden_tests_dir=Path(assignment.hidden_tests_path),
    )

    passed_count = res.get("passed", 0)
    total_count = res.get("total", 0)
    sub.challenge_submitted_code = payload.code
    sub.challenge_passed = passed_count
    sub.challenge_total = total_count
    db.commit()

    return ChallengeResult(
        passed=(total_count > 0 and passed_count == total_count),
        tests_passed=passed_count,
        tests_total=total_count,
    )


# Genere et renvoie le rapport complet avec les details et les preuves d'execution
@router.get("/submissions/{submission_id}/report", response_model=ReportResponse)
def get_report(submission_id: str, db: Session = Depends(get_db)):
    sub = db.get(Submission, submission_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Soumission introuvable.")

    report = build_or_refresh_report(db, sub, get_llm_client())
    details = [
        QuestionDetailReport(
            question_id=q.id,
            target=QuestionTarget(
                file=q.target_file, function=q.target_function, lineno=q.target_lineno
            ),
            correct=bool(q.answer.is_correct) if q.answer else False,
            expected=q.correct_answer,
            given=q.answer.given_answer if q.answer else "",
            evidence=q.execution_evidence,
            computed_by=q.computed_by,
        )
        for q in sub.questions
    ]

    return ReportResponse(
        report_id=report.id,
        submission_id=sub.id,
        student_name=sub.student_name,
        scores=ReportScores(
            tests=report.score_tests,
            questions=report.score_questions,
            challenge=report.score_challenge,
            total=report.score_total,
        ),
        details=details,
        explanation=report.explanation_text,
        refactor_suggestions=json.loads(report.refactor_suggestions_json),
        flags=json.loads(report.flags_json),
        teacher_validation=report.teacher_validation,
        teacher_note=report.teacher_note,
    )


# Validation finale reservee au prof (verifie le code PIN dans le header X-Teacher-Pin)
@router.post("/reports/{report_id}/validate")
def validate_report(
    report_id: str,
    payload: TeacherValidationRequest,
    x_teacher_pin: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    if x_teacher_pin != TEACHER_PIN:
        raise HTTPException(status_code=403, detail="PIN enseignant invalide ou manquant (header X-Teacher-Pin).")

    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Rapport introuvable.")

    report.teacher_validation = payload.decision
    report.teacher_note = payload.teacher_note
    report.validated_at = datetime.now(timezone.utc)
    db.commit()
    return {
        "report_id": report.id,
        "teacher_validation": report.teacher_validation,
        "teacher_note": report.teacher_note,
        "validated_at": report.validated_at.isoformat(),
    }
