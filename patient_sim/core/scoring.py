from dataclasses import dataclass
from typing import Dict, List, Set


@dataclass
class ScoreReport:
    completed: List[str]
    missed: List[str]
    extra: List[str]
    critical_errors: List[str]
    score_percent: int

    def to_dict(self) -> Dict[str, object]:
        return {
            "completed": self.completed,
            "missed": self.missed,
            "extra": self.extra,
            "critical_errors": self.critical_errors,
            "score_percent": self.score_percent,
        }


class ScoreTracker:
    def __init__(self, expected_steps: List[str]):
        self.expected_steps: Set[str] = set(expected_steps)
        self.completed_steps: Set[str] = set()
        self.all_actions: List[str] = []

    def record_action(self, action: str) -> None:
        self.all_actions.append(action)
        if action in self.expected_steps:
            self.completed_steps.add(action)

    def summarize(self, actions_taken: List[str], critical_errors: List[str]) -> Dict[str, object]:
        missed = sorted(list(self.expected_steps - self.completed_steps))
        completed = sorted(list(self.completed_steps))
        extra = [a for a in actions_taken if a not in self.expected_steps]
        score_percent = int(100 * len(completed) / len(self.expected_steps)) if self.expected_steps else 0
        report = ScoreReport(
            completed=completed,
            missed=missed,
            extra=extra,
            critical_errors=critical_errors,
            score_percent=score_percent,
        )
        return report.to_dict()
