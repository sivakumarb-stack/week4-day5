# Week 4 Day 5 - AI Resume Analyzer

## First Half - FastAPI Integration

### Objective
Build a REST API for resume analysis and job matching
using FastAPI and a local Ollama LLM.

### Technologies Used
- Python
- FastAPI
- Uvicorn
- Ollama
- Qwen2.5:1.5b
- Pydantic
- Swagger UI

### API Endpoints
- GET / - Welcome message
- GET /health - Health check
- POST /analyze - Resume analysis and job matching

### Features
- Resume and job description validation
- AI-based resume analysis
- Candidate matching score
- Matched and missing skills
- Token usage tracking
- Estimated API cost
- Error handling

### How to Run

```bash
pip install -r requirements.txt
```

Copy .env.example to .env and ensure Ollama is running.

```bash
python -m uvicorn First_Half.main:app --reload
```

Swagger UI:
http://127.0.0.1:8000/docs

### Testing Results
- Valid request: 200 OK
- Empty resume: 400 Bad Request
- Empty job description: 400 Bad Request
- Missing required field: 422 Validation Error

### Screenshots
Available in First_Half/screenshots.

### Conclusion
Successfully integrated FastAPI with a local LLM
and tested resume analysis and input validation.
## Second Half - Testing and Evaluation

### Tools Used
- Pytest
- FastAPI TestClient
- unittest.mock
- pytest-cov

### Testing Results
- Total test cases: 9
- Passed: 9
- Failed: 0
- Code coverage: 100%
- Warnings: 1 (Deprecation warning)

### Error Handling Tested
- Empty resume
- Empty job description
- Missing required fields
- LLM timeout
- Ollama connection error
- Invalid LLM response
- Successful resume analysis using mock response

### Coverage Report
- Total statements: 42
- Missing statements: 0
- HTML report: Second_Half/htmlcov/index.html

### Screenshots
Available in Second_Half/screenshots.

### Conclusion
Successfully implemented automated API testing and
achieved 100% statement coverage for main.py.
## Additional Features

- Local LLM integration using Ollama
- Structured JSON output using Pydantic
- PDF and TXT resume upload
- Maximum file size: 5 MB
- Resume token limit: 4000 (estimated using tiktoken)
- Retry mechanism with exponential backoff
- Request ID and logging
- Token usage tracking
- Zero external LLM API cost
- Batch resume analysis (up to 10 resumes)
- Concurrent processing (2 resumes per batch at a time)

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Welcome message |
| GET | /health | Health check |
| POST | /analyze | Resume text analysis |
| POST | /analyze-file | PDF/TXT resume analysis |
| POST | /analyze-batch | Multiple resume analysis |

## Testing Results

- Total tests: 21
- Passed: 21
- Failed: 0
- Warnings: 1
- Statement coverage: 100%
- Execution time: 10.85 seconds

## Run Tests

```bash
python -m pytest Second_Half/test_main.py -v --cov=First_Half.main --cov-report=term-missing --cov-report=html:Second_Half/htmlcov
```

## Run Application

```bash
python -m uvicorn First_Half.main:app --reload
```

Swagger UI: http://127.0.0.1:8000/docs
