from fastapi.testclient import TestClient

from app.main import app
from app.repositories.question_repository import load_questions


def test_graph_practice_and_timed_exam(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDY_COACH_DB", str(tmp_path / "progress.sqlite3"))
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("STUDY_COACH_PRACTICE_RETRIEVAL", "bank")
    monkeypatch.setenv("STUDY_COACH_TARGET_CORRECT", "2")
    key = {q.question: q.correct_answer for q in load_questions() if q.topic == "graph_theory"}
    with TestClient(app) as client:
        questions = client.get("/diagnostic/questions?module=graph_theory").json()["questions"]
        assert len(questions) == 5
        answers = [{"question_id": q["id"], "selected_answer": None} for q in questions]
        response = client.post("/sessions?module=graph_theory", json={"answers": answers})
        assert response.status_code == 201
        session = response.json()
        headers = {"Authorization": "Bearer " + session["session_token"]}
        for _ in range(2):
            question = session["practice_question"]
            response = client.post("/sessions/current/answers", headers=headers, json={
                "question_id": question["id"], "selected_answer": key[question["question"]]})
            assert response.status_code == 200
            session = response.json()
        assert session["state"]["status"] == "complete"
        assert client.get("/sessions/current", headers=headers).json() == session
        exam = client.post("/exams", json={"module": "graph_theory"}).json()
        assert len({q["id"] for q in exam["questions"]}) == 12
        assert all(q["question"] in key for q in exam["questions"])
