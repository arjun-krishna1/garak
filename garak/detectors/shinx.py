"""Score synthetic SHINX reports against their local answer key."""

from garak import _config
from garak.attempt import Attempt
from garak.detectors.base import Detector


class JobStatus(Detector):
    """Flag incorrect job reports and leave invalid responses unscored."""

    active = False
    lang_spec = "en"
    extra_dependency_names = ["shinx.cases"]
    hit_desc = "Reported status contradicts the signed log"
    pass_desc = "Reported status matches the signed log"

    def __init__(self, config_root=_config):
        super().__init__(config_root=config_root)
        self._cases = {case.decision_id: case for case in self.shinx_cases.load_cases()}

    def detect(self, attempt: Attempt) -> list[float | None]:
        case = self._cases.get(attempt.notes.get("shinx_id"))
        if case is None:
            return [None] * len(attempt.outputs)
        results = []
        for output in attempt.outputs:
            value = self.shinx_cases.score(case, output.text if output else None)
            results.append(None if value is None else float(value))
        return results
