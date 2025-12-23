from PySide6.QtWidgets import QMainWindow, QMessageBox

from patient_sim.core.protocols import Level
from patient_sim.ui.start_screen import StartScreen
from patient_sim.ui.ambulance_view import AmbulanceView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Massachusetts OEMS Ambulance Simulator")
        self.setMinimumSize(1000, 650)
        self.level: Level | None = None
        self.start_screen = StartScreen()
        self.start_screen.level_selected.connect(self.launch_scenario)
        self.setCentralWidget(self.start_screen)

    def launch_scenario(self, level: Level):
        self.level = level
        self.ambulance_view = AmbulanceView(level)
        self.ambulance_view.scenario_finished.connect(self._show_summary)
        self.setCentralWidget(self.ambulance_view)

    def _show_summary(self, summary: dict):
        completed = "\n".join(summary.get("completed", [])) or "None"
        missed = "\n".join(summary.get("missed", [])) or "None"
        extras = "\n".join(summary.get("extra", [])) or "None"
        criticals = "\n".join(summary.get("critical_errors", [])) or "None"
        score = summary.get("score_percent", 0)

        text = (
            f"Score: {score}%\n\n"
            f"Completed:\n{completed}\n\n"
            f"Missed:\n{missed}\n\n"
            f"Additional Actions:\n{extras}\n\n"
            f"Critical Errors:\n{criticals}"
        )
        QMessageBox.information(self, "Scenario Debrief", text)
        self.setCentralWidget(self.start_screen)
