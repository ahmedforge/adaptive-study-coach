from typing import Literal

from app.models.question import Question
from app.services.question_bank_service import DEFAULT_BANK, read_bank

DATA_PATH = DEFAULT_BANK


def load_questions() -> list[Question]:
    return read_bank(DATA_PATH)


StudyModule = Literal["math", "graph_theory"]


def diagnostic_questions(module: StudyModule):
    questions = load_questions()
    if module == "graph_theory":
        return [q for q in questions if q.topic == module][:5]
    return questions[:12]
