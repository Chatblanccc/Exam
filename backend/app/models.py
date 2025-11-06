"""数据库模型定义。"""

from __future__ import annotations

from datetime import date

from sqlalchemy import Date, Float, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Exam(Base):
    """一次考试的基本信息。"""

    __tablename__ = "exams"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str | None] = mapped_column(String(255))
    exam_date: Mapped[date | None] = mapped_column(Date())

    scores: Mapped[list[StudentScore]] = relationship(
        back_populates="exam", cascade="all, delete-orphan", passive_deletes=True
    )

    __table_args__ = (UniqueConstraint("name", "exam_date", name="uix_exam_name_date"),)


class StudentScore(Base):
    """学生单科成绩。"""

    __tablename__ = "student_scores"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    exam_id: Mapped[int] = mapped_column(ForeignKey("exams.id", ondelete="CASCADE"), nullable=False)
    grade: Mapped[str] = mapped_column(String(16), nullable=False)
    class_name: Mapped[str] = mapped_column(String(32), nullable=False)
    student_name: Mapped[str] = mapped_column(String(64), nullable=False)
    subject: Mapped[str] = mapped_column(String(16), nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)

    exam: Mapped[Exam] = relationship(back_populates="scores")

    __table_args__ = (
        UniqueConstraint(
            "exam_id", "grade", "class_name", "student_name", "subject", name="uix_score_unique"
        ),
    )

