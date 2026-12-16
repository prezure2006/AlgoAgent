from datetime import datetime, timezone
from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class Attempt(Base):
    __tablename__ = "attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    student_id: Mapped[str] = mapped_column(String(100), index=True)
    topic: Mapped[str] = mapped_column(String(100), index=True)
    problem_title: Mapped[str] = mapped_column(String(200))
    reasoning: Mapped[str] = mapped_column(Text)
    is_correct: Mapped[bool]
    misconception: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc)
    )
    evidence_from_reasoning: Mapped[str | None] = mapped_column(
    Text, nullable=True
    )

    # Geniffy memory linked to this attempt
    geniffy_memory_id: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    # unresolved / mastered
    mastery_status: Mapped[str] = mapped_column(
        String(30), default="unresolved"
    )

    corrected_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )
    

