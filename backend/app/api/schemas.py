from datetime import datetime
from typing import Literal
from pydantic import BaseModel, HttpUrl

SubmissionStatus = Literal["queued", "testing", "analyzing", "ready", "failed"]


class AssignmentOut(BaseModel):
    id: str
    class_code: str
    teacher_name: str
    title: str
    language: str
    challenge_target_file: str


class SubmissionCreate(BaseModel):
    assignment_id: str
    repo_url: HttpUrl
    student_name: str


class SubmissionCreated(BaseModel):
    submission_id: str
    status: SubmissionStatus


class SubmissionStateResponse(BaseModel):
    submission_id: str
    assignment_id: str
    student_name: str
    repo_url: str
    status: SubmissionStatus
    tests_passed: int
    tests_total: int
    error: str | None = None
    created_at: datetime


class SubmissionListItem(BaseModel):
    submission_id: str
    assignment_id: str
    student_name: str
    status: SubmissionStatus
    tests_passed: int
    tests_total: int
    score_total: float | None = None
    flags: list[str] = []
    teacher_validation: str | None = None
    created_at: datetime


class QuestionTarget(BaseModel):
    file: str
    function: str
    lineno: int = 1


class QuestionPublic(BaseModel):
    """Schema renvoye au navigateur : correct_answer est STRICTEMENT absente."""

    question_id: str
    type: str
    target: QuestionTarget
    text: str
    choices: list[str]
    computed_by: str


class AnswerItem(BaseModel):
    question_id: str
    answer: str


class AnswersSubmit(BaseModel):
    answers: list[AnswerItem]


class AnswersSubmittedResponse(BaseModel):
    submission_id: str
    answered: int
    correct: int
    total: int


class ChallengeResponse(BaseModel):
    prompt: str
    target_file: str
    starter_code: str


class ChallengeSubmit(BaseModel):
    code: str


class ChallengeResult(BaseModel):
    passed: bool
    tests_passed: int
    tests_total: int


class ReportScores(BaseModel):
    tests: float
    questions: float
    challenge: float
    total: float


class QuestionDetailReport(BaseModel):
    question_id: str
    target: QuestionTarget
    correct: bool
    expected: str
    given: str
    evidence: str | None = None
    computed_by: str


class ReportResponse(BaseModel):
    report_id: str
    submission_id: str
    student_name: str
    scores: ReportScores
    details: list[QuestionDetailReport]
    explanation: str
    refactor_suggestions: list[str]
    flags: list[str]
    teacher_validation: str | None = None
    teacher_note: str | None = None


class TeacherValidationRequest(BaseModel):
    decision: Literal["approved", "oral_review_needed", "adjusted"]
    teacher_note: str = ""
