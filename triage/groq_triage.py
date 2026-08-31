import json
import re
from groq import Groq
from triage.config import settings
from triage.schemas import IssuePayload, TriageOutput

client = Groq(api_key=settings.groq_api_key)

SYSTEM_PROMPT = """You are a senior maintainer triaging GitHub issues.
Analyze the report and return a single JSON object. No conversational filler or commentary outside JSON."""

SAMPLE_INPUT = """Title: Broken login button on safari
Author: @contributor
Repo: acme/auth
Body: Clicking sign in does nothing on Safari 17."""

SAMPLE_OUTPUT = json.dumps({
    "issue_type": "bug",
    "severity": "medium",
    "component": "auth",
    "labels": ["bug", "auth", "safari"],
    "requires_immediate_action": False,
    "reasoning": "Login button handler fails specifically on Safari 17.",
    "preliminary_response": "Thanks for flagging this! We are reproducing this on Safari 17."
})


def _extract_json(text: str) -> dict:
    text = text.strip()
    # If code fence is present, extract content inside
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        return json.loads(match.group(1))

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return json.loads(text[start:end + 1])

    return json.loads(text)


def triage_issue(issue: IssuePayload) -> TriageOutput:
    user_prompt = f"Title: {issue.title}\nAuthor: @{issue.author}\nRepo: {issue.repository}\nBody:\n{issue.body}"

    response = client.chat.completions.create(
        model=settings.groq_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": SAMPLE_INPUT},
            {"role": "assistant", "content": SAMPLE_OUTPUT},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.0,
        max_tokens=800
    )

    content = response.choices[0].message.content
    parsed = _extract_json(content)
    return TriageOutput.model_validate(parsed)