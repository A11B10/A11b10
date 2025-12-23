from typing import List, Tuple
from PySide6.QtCore import QTimer, Signal, QObject

from patient_sim.core.patient_state import PatientState
from patient_sim.core.protocols import Level, apply_intervention, get_allowed_actions
from patient_sim.core.scoring import ScoreTracker
from patient_sim.data.scenarios import Scenario, get_scenario


class SimulationEngine(QObject):
    vitals_updated = Signal(PatientState)
    log_updated = Signal(str)
    scenario_complete = Signal(dict)

    def __init__(self, level: Level, scenario_key: str = "chest_pain") -> None:
        super().__init__()
        self.level = level
        self.patient: PatientState = PatientState()
        self.scenario: Scenario = get_scenario(scenario_key)
        self.score_tracker = ScoreTracker(expected_steps=self.scenario.expected_steps[level])
        self.timer = QTimer()
        self.timer.timeout.connect(self._on_tick)
        self.timer.start(6000)  # degrade every 6 seconds to simulate time pressure
        self.tick_count = 0

    def _on_tick(self) -> None:
        self.tick_count += 1
        self.patient.worsen_over_time()
        self.vitals_updated.emit(self.patient)
        self.log_updated.emit("Time passes; patient is worsening without decisive care.")

    def get_allowed_actions(self) -> List[str]:
        return get_allowed_actions(self.level)

    def handle_action(self, action: str) -> Tuple[bool, str]:
        success, feedback = apply_intervention(self.level, self.patient, action)
        if success:
            self.score_tracker.record_action(action)
        self.vitals_updated.emit(self.patient)
        self.log_updated.emit(feedback)
        return success, feedback

    def end_scenario(self) -> dict:
        self.timer.stop()
        summary = self.score_tracker.summarize(actions_taken=self.patient.actions_taken,
                                               critical_errors=self.patient.critical_errors)
        self.scenario_complete.emit(summary)
        return summary
