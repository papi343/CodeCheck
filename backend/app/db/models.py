from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


# Table des TP (chaque TP appartient a une classe / un prof)
class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    class_code: Mapped[str] = mapped_column(String(40))
    teacher_name: Mapped[str] = mapped_column(String(120))
    title: Mapped[str] = mapped_column(String(200))
    language: Mapped[str] = mapped_column(String(30), default="python")
    public_tests_path: Mapped[str] = mapped_column(String(300))
    hidden_tests_path: Mapped[str] = mapped_column(String(300))
    challenge_prompt: Mapped[str] = mapped_column(Text)
    challenge_target_file: Mapped[str] = mapped_column(String(120))


# Table des soumissions d'etudiants (1 TP -> 0..* soumissions)
class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    assignment_id: Mapped[str] = mapped_column(ForeignKey("assignments.id", ondelete="CASCADE"))
    student_name: Mapped[str] = mapped_column(String(120))
    repo_url: Mapped[str] = mapped_column(String(500))
    status: Mapped[str] = mapped_column(String(20), default="queued")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # On garde une copie du fichier cible pour l'afficher dans l'editeur du defi
    source_code_snapshot: Mapped[str | None] = mapped_column(Text, nullable=True)

    tests_passed: Mapped[int] = mapped_column(Integer, default=0)
    tests_total: Mapped[int] = mapped_column(Integer, default=0)
    tests_raw_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    challenge_submitted_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    challenge_passed: Mapped[int] = mapped_column(Integer, default=0)
    challenge_total: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    questions: Mapped[list["Question"]] = relationship(
        back_populates="submission", cascade="all, delete-orphan"
    )
    report: Mapped["Report | None"] = relationship(
        back_populates="submission", uselist=False, cascade="all, delete-orphan"
    )


# Table des questions posees sur le code de l'etudiant (1 soumission -> 0..* questions)
class Question(Base):
    __tablename__ = "questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    submission_id: Mapped[str] = mapped_column(ForeignKey("submissions.id", ondelete="CASCADE"))
    type: Mapped[str] = mapped_column(String(40))
    target_file: Mapped[str] = mapped_column(String(120))
    target_function: Mapped[str] = mapped_column(String(120))
    target_lineno: Mapped[int] = mapped_column(Integer, default=1)
    prompt_text: Mapped[str] = mapped_column(Text)
    choices_json: Mapped[str] = mapped_column(Text)
    # Reste uniquement cote serveur (jamais renvoyee dans GET /questions)
    correct_answer: Mapped[str] = mapped_column(String(300))
    execution_evidence: Mapped[str | None] = mapped_column(Text, nullable=True)
    computed_by: Mapped[str] = mapped_column(String(30), default="execution")

    submission: Mapped["Submission"] = relationship(back_populates="questions")
    answer: Mapped["Answer | None"] = relationship(
        back_populates="question", uselist=False, cascade="all, delete-orphan"
    )


# Reponse de l'etudiant a une question (UNIQUE sur question_id -> relation 1 a 0..1)
class Answer(Base):
    __tablename__ = "answers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    question_id: Mapped[str] = mapped_column(
        ForeignKey("questions.id", ondelete="CASCADE"), unique=True
    )
    given_answer: Mapped[str] = mapped_column(String(300))
    is_correct: Mapped[bool] = mapped_column(Boolean)
    answered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    question: Mapped["Question"] = relationship(back_populates="answer")


# Rapport final pour l'enseignant (UNIQUE sur submission_id -> relation 1 a 0..1)
class Report(Base):
    __tablename__ = "reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    submission_id: Mapped[str] = mapped_column(
        ForeignKey("submissions.id", ondelete="CASCADE"), unique=True
    )
    score_tests: Mapped[float] = mapped_column(Float)
    score_questions: Mapped[float] = mapped_column(Float)
    score_challenge: Mapped[float] = mapped_column(Float)
    score_total: Mapped[float] = mapped_column(Float)
    flags_json: Mapped[str] = mapped_column(Text, default="[]")
    explanation_text: Mapped[str] = mapped_column(Text, default="")
    refactor_suggestions_json: Mapped[str] = mapped_column(Text, default="[]")

    # Validation humaine finale par le prof
    teacher_validation: Mapped[str | None] = mapped_column(String(30), nullable=True)
    teacher_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    validated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    submission: Mapped["Submission"] = relationship(back_populates="report")
