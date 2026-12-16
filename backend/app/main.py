from .ai import generate_tutor_response
from .ai import generate_tutor_response, evaluate_mastery
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .config import settings
from .database import Base, engine, get_db
from .models import Attempt
from datetime import datetime, timezone
from .schemas import (
    AttemptCreate,
    AttemptOut,
    TutorNextRequest,
    TutorNextResponse,
    MasteryCheckRequest,
    MasteryCheckResponse,
)
from . import memory

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Adaptive DSA Tutor API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}
@app.post("/api/attempts", response_model=AttemptOut)
def create_attempt(payload: AttemptCreate, db: Session = Depends(get_db)):
    attempt = Attempt(**payload.model_dump())
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    if not payload.is_correct:
        try:
            extracted_memories = memory.remember(
                student_id=payload.student_id,
                reasoning=payload.reasoning,
                topic=payload.topic,
                misconception=payload.misconception,
                problem_title=payload.problem_title,
                evidence_from_reasoning=payload.evidence_from_reasoning,
            )

            # Link only when exactly one memory was extracted.
            if len(extracted_memories) == 1:
                attempt.geniffy_memory_id = str(extracted_memories[0].id)

                print(
                    "LINKED GENIFFY MEMORY:",
                    attempt.geniffy_memory_id,
                    flush=True
                )

            elif len(extracted_memories) == 0:
                print("NO EXTRACTED MEMORIES FOUND", flush=True)

            else:
                print(
                    "MULTIPLE MEMORIES FOUND:",
                    [item.id for item in extracted_memories],
                    flush=True
                )

            db.commit()
            db.refresh(attempt)

        except Exception as exc:
            db.rollback()
            raise HTTPException(
                status_code=502,
                detail=f"Attempt saved locally, but Geniffy memory save failed: {exc}"
            )

    return attempt



@app.post("/api/tutor/next", response_model=TutorNextResponse)
def next_tutor_step(payload: TutorNextRequest):
    # 1. Retrieve relevant learning history from Geniffy
    try:
        briefing = memory.recall(
            student_id=payload.student_id,
            cue=(
                f"Topic: {payload.topic}. "
                f"Problem: {payload.task}. "
                f"Student reasoning: {payload.student_reasoning}. "
                "Retrieve relevant past misconceptions and learning progress."
            ),
            topic=payload.topic,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Geniffy recall failed: {exc}"
        )

    # 2. Ask Gemini to analyse the student's reasoning using memory
    try:
        ai_result = generate_tutor_response(
            topic=payload.topic,
            task=payload.task,
            student_reasoning=payload.student_reasoning,
            memory_briefing=briefing,
            language=payload.language,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Gemini tutoring failed: {exc}"
        )

    # 3. Return the structured tutoring response
    return TutorNextResponse(
        memory_briefing=briefing,
        **ai_result
    )


@app.get("/api/students/{student_id}/memory")
def get_student_memory(student_id: str):
    try:
        briefing = memory.recall(student_id, "Summarize this student's learning history and misconceptions.")
        return {"student_id": student_id, "memory": briefing}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Geniffy memory view failed: {exc}")

@app.get("/api/students/{student_id}/attempts", response_model=list[AttemptOut])
def list_attempts(student_id: str, db: Session = Depends(get_db)):
    return db.query(Attempt).filter(Attempt.student_id == student_id).order_by(Attempt.created_at.desc()).all()

@app.post("/api/students/{student_id}/forget")
def forget_student(student_id: str):
    try:
        memory.forget(student_id)
        return {"status": "forgotten", "student_id": student_id}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Geniffy forget failed: {exc}")
@app.post(
    "/api/attempts/{attempt_id}/mastery",
    response_model=MasteryCheckResponse
)
def check_mastery(
    attempt_id: int,
    payload: MasteryCheckRequest,
    db: Session = Depends(get_db)
):
    attempt = db.query(Attempt).filter(
        Attempt.id == attempt_id
    ).first()

    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found")

    if attempt.is_correct:
        raise HTTPException(
            status_code=400,
            detail="This attempt has no unresolved misconception."
        )

    if attempt.mastery_status == "mastered":
        return MasteryCheckResponse(
            mastered=True,
            evidence="This misconception was already marked as mastered.",
            feedback="You have already demonstrated understanding."
        )

    if not attempt.geniffy_memory_id:
        raise HTTPException(
            status_code=400,
            detail="No Geniffy memory is linked to this attempt."
        )

    try:
        geniffy_memory = memory.get_memory(
            attempt.student_id,
            attempt.geniffy_memory_id
        )

        evaluation = evaluate_mastery(
         misconception=geniffy_memory.memory.text,
            follow_up_question=payload.follow_up_question,
            student_answer=payload.student_answer,
        )

        if evaluation["mastered"]:
            corrected_text = (
               f"Previously identified misconception: {geniffy_memory.memory.text}. "
                f"The student later demonstrated correct understanding. "
                f"Evidence: {evaluation['evidence']}. "
                f"Student's answer: {payload.student_answer}. "
                f"Status: mastered."
            )

            memory.correct(
                attempt.student_id,
                attempt.geniffy_memory_id,
                corrected_text
            )

            attempt.mastery_status = "mastered"
            attempt.corrected_at = datetime.now(timezone.utc)
            db.commit()

        return MasteryCheckResponse(**evaluation)

    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=502,
            detail=f"Mastery evaluation failed: {exc}"
        )