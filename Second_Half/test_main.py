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
def test_empty_file():
    response = client.post(
        "/analyze-file",
        files={"file": ("resume.txt", b"", "text/plain")},
        data={"job_description": "Python Developer"}
    )

    assert response.status_code == 400


def test_wrong_file_type():
    response = client.post(
        "/analyze-file",
        files={"file": ("resume.jpg", b"image", "image/jpeg")},
        data={"job_description": "Python Developer"}
    )

    assert response.status_code == 415


def test_file_size_limit():
    response = client.post(
        "/analyze-file",
        files={
            "file": (
                "resume.txt",
                b"a" * (5 * 1024 * 1024 + 1),
                "text/plain"
            )
        },
        data={"job_description": "Python Developer"}
    )

    assert response.status_code == 413    
def test_unreadable_file():
    response = client.post(
        "/analyze-file",
        files={"file": ("resume.txt", b"\xff\xfe", "text/plain")},
        data={"job_description": "Python Developer"}
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Unable to read resume file"


def test_whitespace_file():
    response = client.post(
        "/analyze-file",
        files={"file": ("resume.txt", b"   ", "text/plain")},
        data={"job_description": "Python Developer"}
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "No readable text found"


def test_valid_text_file():
    mock_response = MagicMock()

    mock_response.json.return_value = {
        "response": json.dumps({
            "candidate_name": "Arun",
            "score": 80,
            "matched_skills": ["Python"],
            "missing_skills": ["SQL"],
            "reasoning": "Relevant Python skills"
        })
    }

    with patch(
        "First_Half.main.requests.post",
        return_value=mock_response
    ):
        response = client.post(
            "/analyze-file",
            files={"file": ("resume.txt", b"Arun knows Python", "text/plain")},
            data={"job_description": "Python and SQL"}
        )

    assert response.status_code == 200
    assert response.json()["score"] == 80
def test_valid_pdf_file():
    mock_pdf = MagicMock()
    mock_page = MagicMock()
    mock_page.extract_text.return_value = "Arun knows Python"
    mock_pdf.pages = [mock_page]

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "response": json.dumps({
            "candidate_name": "Arun",
            "score": 80,
            "matched_skills": ["Python"],
            "missing_skills": ["SQL"],
            "reasoning": "Relevant Python skills"
        })
    }

    with patch(
        "First_Half.main.PdfReader",
        return_value=mock_pdf
    ), patch(
        "First_Half.main.requests.post",
        return_value=mock_response
    ):
        response = client.post(
            "/analyze-file",
            files={
                "file": (
                    "resume.pdf",
                    b"sample pdf",
                    "application/pdf"
                )
            },
            data={
                "job_description": "Python and SQL"
            }
        )

    assert response.status_code == 200
    assert response.json()["score"] == 80    
def test_resume_token_limit():
    response = client.post("/analyze", json={
        "resume_text": "Python " * 5000,
        "job_description": "Python Developer"
    })

    assert response.status_code == 413
    assert response.json()["detail"] == "Resume exceeds token limit"


def test_llm_rate_limit():
    mock_response = MagicMock()
    mock_response.status_code = 429

    error = requests.exceptions.HTTPError(
        response=mock_response
    )

    with patch("First_Half.main.time.sleep"):
        with patch(
            "First_Half.main.requests.post",
            side_effect=error
        ) as mock_post:

            response = client.post("/analyze", json={
                "resume_text": "Python Developer",
                "job_description": "Python and SQL"
            })

    assert response.status_code == 503
    assert response.json()["detail"] == "LLM rate limit exceeded"
    assert mock_post.call_count == 3


def test_llm_service_error():
    mock_response = MagicMock()
    mock_response.status_code = 500

    error = requests.exceptions.HTTPError(
        response=mock_response
    )

    with patch("First_Half.main.time.sleep"):
        with patch(
            "First_Half.main.requests.post",
            side_effect=error
        ):
            response = client.post("/analyze", json={
                "resume_text": "Python Developer",
                "job_description": "Python and SQL"
            })

    assert response.status_code == 502
    assert response.json()["detail"] == "LLM service error"


def test_llm_json_decode_error():
    error = requests.exceptions.JSONDecodeError(
        "Invalid JSON", "", 0
    )

    with patch("First_Half.main.time.sleep"):
        with patch(
            "First_Half.main.requests.post",
            side_effect=error
        ):
            response = client.post("/analyze", json={
                "resume_text": "Python Developer",
                "job_description": "Python and SQL"
            })

    assert response.status_code == 502
    assert response.json()["detail"] == "Invalid LLM response"    
def test_batch_analysis():
    mock_response = MagicMock()

    mock_response.json.return_value = {
        "response": json.dumps({
            "candidate_name": "Arun",
            "score": 80,
            "matched_skills": ["Python"],
            "missing_skills": ["SQL"],
            "reasoning": "Relevant Python skills"
        }),
        "prompt_eval_count": 100,
        "eval_count": 50
    }

    with patch(
        "First_Half.main.requests.post",
        return_value=mock_response
    ):
        response = client.post(
            "/analyze-batch",
            json={
                "resumes": [
                    "Arun knows Python",
                    "Priya knows Python",
                    ""
                ],
                "job_description": "Python and SQL"
            }
        )

    assert response.status_code == 200

    result = response.json()

    assert result["total_resumes"] == 3
    assert len(result["results"]) == 3
    assert result["results"][0]["score"] == 80
    assert result["results"][2]["status_code"] == 400    