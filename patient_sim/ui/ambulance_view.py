from typing import List

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QGroupBox,
    QGridLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QHBoxLayout,
)

from patient_sim.core.protocols import Level
from patient_sim.core.simulation_engine import SimulationEngine


class AmbulanceView(QWidget):
    scenario_finished = Signal(dict)

    def __init__(self, level: Level):
        super().__init__()
        self.level = level
        self.engine = SimulationEngine(level)
        self.engine.vitals_updated.connect(self._refresh_vitals)
        self.engine.log_updated.connect(self._append_log)
        self.engine.scenario_complete.connect(self.scenario_finished.emit)

        self._build_ui()
        self._refresh_vitals(self.engine.patient)
        self._append_log(self.engine.scenario.description)

    def _build_ui(self) -> None:
        layout = QGridLayout()

        # Monitor and patient info panel
        monitor_box = QGroupBox("Monitor")
        monitor_layout = QVBoxLayout()
        self.vitals_label = QLabel()
        self.vitals_label.setStyleSheet("font-family: Consolas, monospace; font-size: 14px;")
        monitor_layout.addWidget(self.vitals_label)
        self.stability_label = QLabel()
        monitor_layout.addWidget(self.stability_label)
        monitor_box.setLayout(monitor_layout)

        # Action lists
        actions_box = QGroupBox("Interventions & Assessment")
        actions_layout = QVBoxLayout()
        self.action_list = QListWidget()
        for action in self.engine.get_allowed_actions():
            QListWidgetItem(action, self.action_list)
        self.action_list.itemClicked.connect(self._handle_action_clicked)
        actions_layout.addWidget(self.action_list)
        actions_box.setLayout(actions_layout)

        # Log area
        log_box = QGroupBox("Action Log")
        log_layout = QVBoxLayout()
        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        log_layout.addWidget(self.log_view)
        log_box.setLayout(log_layout)

        # Control buttons
        controls = QWidget()
        controls_layout = QHBoxLayout()
        self.reassess_btn = QPushButton("Reassess Vitals")
        self.reassess_btn.clicked.connect(lambda: self._handle_direct_action("Reassess Vitals"))
        self.end_btn = QPushButton("End Call / Debrief")
        self.end_btn.clicked.connect(self._finish_scenario)
        controls_layout.addWidget(self.reassess_btn)
        controls_layout.addWidget(self.end_btn)
        controls.setLayout(controls_layout)

        layout.addWidget(monitor_box, 0, 0)
        layout.addWidget(actions_box, 0, 1)
        layout.addWidget(log_box, 1, 0, 1, 2)
        layout.addWidget(controls, 2, 0, 1, 2)

        self.setLayout(layout)

    def _refresh_vitals(self, state) -> None:
        vitals = state.to_vitals_dict()
        text_lines: List[str] = [f"{k}: {v}" for k, v in vitals.items()]
        self.vitals_label.setText("\n".join(text_lines))
        stability_text = f"Current stability: {state.stability.upper()}"
        if state.stability == "critical":
            style = "color: red; font-weight: bold;"
        elif state.stability == "unstable":
            style = "color: darkorange; font-weight: bold;"
        else:
            style = "color: darkgreen; font-weight: bold;"
        self.stability_label.setText(stability_text)
        self.stability_label.setStyleSheet(style)

    def _append_log(self, message: str) -> None:
        self.log_view.append(f"• {message}")
        self.log_view.moveCursor(self.log_view.textCursor().End)

    def _handle_action_clicked(self, item: QListWidgetItem) -> None:
        action = item.text()
        self.engine.handle_action(action)

    def _handle_direct_action(self, action: str) -> None:
        self.engine.handle_action(action)

    def _finish_scenario(self) -> None:
        summary = self.engine.end_scenario()
        self.scenario_finished.emit(summary)
