import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from triage.config import settings
from triage.schemas import IssuePayload, TriageOutput
from triage.groq_triage import triage_issue
from triage.webhook_handler import is_valid_signature, dispatch_mock_actions

app = FastAPI(title="GitHub Issue Triage Agent", version="1.0.0")

# Mount static files folder
STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
def serve_ui():
    """Serves the human-designed interactive dashboard."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok", "model": settings.groq_model, "env": settings.app_env}


@app.post("/api/v1/triage", response_model=TriageOutput)
def manual_triage(issue: IssuePayload):
    try:
        return triage_issue(issue)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Triage error: {str(exc)}")


@app.post("/api/v1/webhook")
async def github_webhook(
        request: Request,
        x_github_event: str = Header(default="issues"),
        x_hub_signature_256: Optional[str] = Header(default=None)
):
    body = await request.body()
    if not is_valid_signature(body, x_hub_signature_256):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    payload = await request.json()
    if payload.get("action") != "opened":
        return {"status": "ignored", "reason": "action was not 'opened'"}

    raw_issue = payload.get("issue", {})
    repo = payload.get("repository", {}).get("full_name", "local/test")

    issue = IssuePayload(
        title=raw_issue.get("title", ""),
        body=raw_issue.get("body") or "No description provided.",
        author=raw_issue.get("user", {}).get("login", "unknown"),
        repository=repo
    )

    triage_result = triage_issue(issue)
    actions = dispatch_mock_actions(
        repo=repo,
        issue_number=raw_issue.get("number", 1),
        labels=triage_result.labels,
        comment=triage_result.preliminary_response
    )

    return {
        "status": "triaged",
        "triage": triage_result.model_dump(),
        "dispatched": actions
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=settings.port, reload=True)