import hashlib
import hmac
from typing import List, Optional
from triage.config import settings


def is_valid_signature(body: bytes, header_sig: Optional[str]) -> bool:
    if settings.app_env == "development" and not header_sig:
        return True

    if not header_sig or not header_sig.startswith("sha256="):
        return False

    computed = hmac.new(
        key=settings.webhook_secret.encode("utf-8"),
        msg=body,
        digestmod=hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(f"sha256={computed}", header_sig)


def dispatch_mock_actions(repo: str, issue_number: int, labels: List[str], comment: str) -> dict:
    """Mock simulated GitHub API mutations (labels + reply)."""
    return {
        "repository": repo,
        "issue_number": issue_number,
        "labels_applied": labels,
        "comment_posted": (comment[:80] + "...") if len(comment) > 80 else comment
    }