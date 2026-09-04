FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --no-cache-dir \
    fastapi \
    uvicorn \
    groq \
    pydantic \
    pydantic-settings \
    python-dotenv \
    requests \
    pytest

COPY triage/ ./triage/
COPY tests/ ./tests/
COPY main.py .

EXPOSE 8000

CMD ["python", "main.py"]