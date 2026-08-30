from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Component(str, Enum):
    AUTH = "auth"
    DB = "database"
    API = "api"
    UI = "ui"
    DOCS = "documentation"
    INFRA = "infrastructure"
    PERF = "performance"
    UNKNOWN = "unknown"


class IssueType(str, Enum):
    BUG = "bug"
    FEATURE = "feature_request"
    ENHANCEMENT = "enhancement"
    QUESTION = "question"
    SECURITY = "security"


class IssuePayload(BaseModel):
    title: str
    body: str
    author: Optional[str] = "contributor"
    repository: Optional[str] = "org/repo"


class TriageOutput(BaseModel):
    issue_type: IssueType = IssueType.QUESTION
    severity: Severity = Severity.MEDIUM
    component: Component = Component.UNKNOWN
    labels: List[str] = Field(default_factory=list)
    requires_immediate_action: bool = False
    reasoning: str
    preliminary_response: str

    @field_validator("component", mode="before")
    @classmethod
    def clean_component(cls, val: str) -> str:
        if not isinstance(val, str):
            return Component.UNKNOWN.value

        normalized = val.strip().lower()
        synonyms = {
            "oauth": "auth",
            "authentication": "auth",
            "login": "auth",
            "database": "database",
            "db": "database",
            "backend": "api",
            "frontend": "ui",
            "docs": "documentation",
            "infra": "infrastructure",
            "latency": "performance",
        }
        return synonyms.get(normalized, normalized if normalized in {c.value for c in Component} else Component.UNKNOWN.value)

    @field_validator("issue_type", mode="before")
    @classmethod
    def clean_issue_type(cls, val: str) -> str:
        if not isinstance(val, str):
            return IssueType.QUESTION.value
        val = val.strip().lower()
        if "sec" in val or "vuln" in val:
            return IssueType.SECURITY.value
        if "feat" in val:
            return IssueType.FEATURE.value
        if "bug" in val or "fix" in val or "error" in val:
            return IssueType.BUG.value
        return IssueType.QUESTION.value

    @field_validator("severity", mode="before")
    @classmethod
    def clean_severity(cls, val: str) -> str:
        if isinstance(val, str) and val.strip().lower() in {s.value for s in Severity}:
            return val.strip().lower()
        return Severity.MEDIUM.value