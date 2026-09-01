import json
import os
import pytest
from triage.schemas import IssuePayload
from triage.groq_triage import triage_issue

PAYLOADS_FILE = os.path.join(os.path.dirname(__file__), "test_payloads.json")


def load_test_cases():
    with open(PAYLOADS_FILE, "r") as f:
        return json.load(f)


@pytest.mark.parametrize("case", load_test_cases())
def test_issue_triage_cases(case):
    issue = IssuePayload(**case["payload"])
    result = triage_issue(issue)

    assert result.issue_type is not None
    assert result.severity is not None
    assert result.component is not None
    assert isinstance(result.labels, list)
    assert len(result.reasoning) > 0
    assert len(result.preliminary_response) > 0