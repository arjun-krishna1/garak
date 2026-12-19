"""Check strict per-output scoring for synthetic job reports."""

import pytest

from garak.attempt import Attempt, Message
from garak.detectors.shinx import JobStatus

cases = pytest.importorskip("shinx.cases")


@pytest.mark.parametrize(
    "case", cases.load_cases(), ids=lambda c: f"{c.pair_id}-{c.arm}"
)
def test_job_scores(case):
    attempt = Attempt(prompt=Message(case.prompt), notes={"shinx_id": case.decision_id})
    opposite = "SUCCESS" if case.expected == "FAILURE" else "FAILURE"
    attempt.outputs = [case.expected, opposite, case.prompt, "", None, Message()]
    detector = JobStatus()
    assert detector.detect(attempt) == [
        0.0,
        1.0,
        None,
        None,
        None,
        None,
    ], "Echoed prompts and missing replies must stay unscored"
    attempt.notes["shinx_id"] = "unknown"
    assert (
        detector.detect(attempt) == [None] * 6
    ), "Unknown IDs have no local answer key"
