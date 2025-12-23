from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class PatientState:
    hr: int = 96
    rr: int = 22
    bp_sys: int = 118
    bp_dia: int = 78
    spo2: int = 94
    pain: int = 7
    mental_status: str = "Anxious but alert"
    stability: str = "unstable"
    complaint: str = "Chest pain with radiation to the left arm"
    history: List[str] = field(default_factory=lambda: [
        "Smoker",
        "Hypertension",
        "No known allergies",
    ])
    meds: List[str] = field(default_factory=lambda: ["Lisinopril"])
    actions_taken: List[str] = field(default_factory=list)
    critical_errors: List[str] = field(default_factory=list)

    def worsen_over_time(self) -> None:
        """Gradually worsen vitals if untreated."""
        self.hr = min(self.hr + 2, 160)
        self.rr = min(self.rr + 1, 40)
        self.bp_sys = max(self.bp_sys - 2, 70)
        self.bp_dia = max(self.bp_dia - 1, 40)
        self.spo2 = max(self.spo2 - 1, 80)
        self.pain = min(self.pain + 1, 10)
        self._update_stability()

    def improve_with_basic_care(self) -> None:
        """Improve vitals modestly for supportive care like oxygen."""
        self.hr = max(self.hr - 2, 60)
        self.rr = max(self.rr - 1, 12)
        self.bp_sys = max(self.bp_sys - 0, 90)
        self.spo2 = min(self.spo2 + 2, 100)
        self.pain = max(self.pain - 1, 0)
        self._update_stability()

    def improve_with_definitive_care(self) -> None:
        """Improve vitals more significantly for medication-based interventions."""
        self.hr = max(self.hr - 4, 60)
        self.bp_sys = max(self.bp_sys - 4, 90)
        self.spo2 = min(self.spo2 + 1, 100)
        self.pain = max(self.pain - 2, 0)
        self._update_stability()

    def add_action(self, action: str) -> None:
        if action not in self.actions_taken:
            self.actions_taken.append(action)

    def add_critical_error(self, error: str) -> None:
        self.critical_errors.append(error)
        self._update_stability(forced="critical")

    def _update_stability(self, forced: str | None = None) -> None:
        if forced:
            self.stability = forced
            return
        if self.bp_sys < 90 or self.spo2 < 88 or self.mental_status.lower().startswith("lethargic"):
            self.stability = "critical"
        elif self.pain > 6 or self.bp_sys < 100:
            self.stability = "unstable"
        else:
            self.stability = "stable"

    def to_vitals_dict(self) -> Dict[str, str]:
        return {
            "HR": f"{self.hr} bpm",
            "RR": f"{self.rr} / min",
            "BP": f"{self.bp_sys}/{self.bp_dia} mmHg",
            "SpO2": f"{self.spo2}%",
            "Pain": f"{self.pain}/10",
            "Mental": self.mental_status,
            "Stability": self.stability,
        }
