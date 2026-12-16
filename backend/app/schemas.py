from datetime import datetime
from pydantic import BaseModel, Field

class AttemptCreate(BaseModel):
    # Demo identity only. Replace with authenticated identity before real use.
    student_id: str = Field(min_length=1, max_length=100)
    topic: str = Field(min_length=1, max_length=100)
    problem_title: str = Field(min_length=1, max_length=200)
    reasoning: str = Field(min_length=1, max_length=5000)
    is_correct: bool
    # Demo-only assessment input; next phase derives this from validated AI assessment.
    misconception: str | None = Field(default=None, max_length=2000)

class AttemptOut(BaseModel):
    id: int
    student_id: str
    topic: str
    problem_title: str
    reasoning: str
    is_correct: bool
    misconception: str | None
    created_at: datetime

    model_config = {"from_attributes": True}

class TutorNextRequest(BaseModel):
    student_id: str = Field(min_length=1, max_length=100)
    topic: str = Field(min_length=1, max_length=100)
    task: str = Field(min_length=1, max_length=2000)
    student_reasoning: str = Field(min_length=1, max_length=5000)
    language: str = "English"


class TutorNextResponse(BaseModel):
    memory_briefing: str
    suspected_misconception: str
    evidence_from_reasoning: str
    explanation: str
    hint: str
    follow_up_question: str
    difficulty: str
