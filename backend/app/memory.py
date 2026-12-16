
"""The only module that communicates with Geniffy."""

from functools import lru_cache
import re

from .config import settings

try:
    from geniffy import Geniffy
except ImportError:
    Geniffy = None


@lru_cache(maxsize=1)
def _client():
    if Geniffy is None:
        raise RuntimeError(
            "Geniffy SDK is not installed. Run: pip install -r requirements.txt"
        )

    if not settings.geniffy_api_key:
        raise RuntimeError(
            "GENIFFY_API_KEY is missing. Add it to backend/.env"
        )

    return Geniffy()


def space_for(student_id: str):
    return _client().space(f"user_{student_id}")


def topic_label(topic: str) -> str:
    """Convert a topic into a consistent Geniffy label value."""
    value = re.sub(r"[^a-z0-9]+", "_", topic.lower()).strip("_")
    return value or "general"


def recall(
    student_id: str,
    cue: str,
    topic: str | None = None
) -> str:
    space = space_for(student_id)

    if topic:
        result = space.context(
            cue,
            labels={"topic": topic_label(topic)}
        )
    else:
        result = space.briefing(cue=cue)

    return str(result) if result else "Nothing relevant is known yet."


def remember(
    student_id: str,
    reasoning: str,
    topic: str,
    misconception: str | None,
    problem_title: str,
    evidence_from_reasoning: str | None,
) -> None:
    space = space_for(student_id)

    content = (
        f"Problem: {problem_title}. "
f"Evidence from student's reasoning: "
f"{evidence_from_reasoning or 'insufficient evidence'}."
    )

    source = space.memories.add(
        messages=[
            {"role": "user", "content": content}
        ],
        labels={"topic": topic_label(topic)}
    )

    # Wait until Geniffy has finished learning this source.
    space.sources.wait(source.id)


def forget(student_id: str) -> None:
    _client().forget_space(f"user_{student_id}")


def correct(student_id: str, memory_id: str, corrected_text: str):
    """Correct a memory using its exact Geniffy memory ID."""
    return space_for(student_id).memories.correct(
        memory_id,
        corrected_text
    )
