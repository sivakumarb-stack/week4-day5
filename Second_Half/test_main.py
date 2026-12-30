import json
from fastapi.testclient import TestClient
from First_Half.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_empty_resume():
    response = client.post("/analyze", json={
        "resume_text": "",
        "job_description": "Python Developer"
    })

    assert response.status_code == 400
    assert response.json()["detail"] == "Resume text cannot be empty"


def test_empty_job_description():
    response = client.post("/analyze", json={
        "resume_text": "Python and SQL skills",
        "job_description": ""
    })

    assert response.status_code == 400


def test_missing_field():
    response = client.post("/analyze", json={
        "resume_text": "Python Developer"
    })

    assert response.status_code == 422

    import json
from unittest.mock import patch, MagicMock


def test_analyze_success():
    mock_response = MagicMock()

    mock_response.json.return_value = {
        "response": json.dumps({
            "candidate_name": "Arun Kumar",
            "score": 80,
            "matched_skills": ["Python", "SQL", "Flask"],
            "missing_skills": ["Git"],
            "reasoning": "Candidate matches most required skills."
        }),
        "prompt_eval_count": 147,
        "eval_count": 105
    }

    with patch("First_Half.main.requests.post",
               return_value=mock_response):

        response = client.post("/analyze", json={
            "resume_text": "Arun Kumar knows Python, SQL and Flask.",
            "job_description": "Python, SQL, Flask and Git"
        })

    assert response.status_code == 200
    assert response.json()["score"] == 80
    assert response.json()["candidate_name"] == "Arun Kumar"

import requests

def test_llm_timeout():
    with patch(
        "First_Half.main.requests.post",
        side_effect=requests.exceptions.Timeout
    ):
        response = client.post("/analyze", json={
            "resume_text": "Python Developer",
            "job_description": "Python and SQL"
        })

    assert response.status_code == 503    
def test_ollama_connection_error():
    with patch(
        "First_Half.main.requests.post",
        side_effect=requests.exceptions.ConnectionError
    ):
        response = client.post("/analyze", json={
            "resume_text": "Python Developer",
            "job_description": "Python and SQL"
        })

    assert response.status_code == 502    
def test_invalid_llm_response():
    with patch(
        "First_Half.main.requests.post",
        side_effect=ValueError("Invalid LLM response")
    ):
        response = client.post("/analyze", json={
            "resume_text": "Python Developer",
            "job_description": "Python and SQL"
        })

    assert response.status_code == 502
    assert response.json()["detail"] == "Invalid LLM response"    
