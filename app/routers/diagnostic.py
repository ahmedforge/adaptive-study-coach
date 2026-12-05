from fastapi import APIRouter

from app.models.diagnostic import DiagnosticResponse, DiagnosticSubmission
from app.services.diagnostic_service import evaluate_diagnostic
from app.repositories.question_repository import StudyModule, diagnostic_questions

router = APIRouter(
    prefix="/diagnostic",
    tags=["diagnostic"],
)


@router.post("/submit", response_model=DiagnosticResponse)
def submit_diagnostic(
    submission: DiagnosticSubmission,
) -> DiagnosticResponse:
    results = evaluate_diagnostic(submission)

    return DiagnosticResponse(results=results)
@router.get("/questions")
def get_diagnostic_questions(module: StudyModule = "math"):
    questions = diagnostic_questions(module)

    return {
        "questions": [
            {
                "id": question.id,
                "question": question.question,
                "options": question.options,
            }
            for question in questions
        ]
    }