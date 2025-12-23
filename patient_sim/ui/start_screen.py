from PySide6.QtCore import Signal
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget

from patient_sim.core.protocols import Level


class StartScreen(QWidget):
    level_selected = Signal(Level)

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        title = QLabel("Massachusetts OEMS Ambulance Training Simulator")
        title.setStyleSheet("font-size: 22px; font-weight: bold; margin-bottom: 10px;")
        intro = QLabel(
            "Choose your certification level and launch the Adult Chest Pain scenario. "
            "Scope of practice and MA OEMS protocol expectations are enforced.")
        intro.setWordWrap(True)

        layout.addWidget(title)
        layout.addWidget(intro)

        for level in Level:
            btn = QPushButton(f"Start as {level.value}")
            btn.clicked.connect(lambda checked=False, lvl=level: self.level_selected.emit(lvl))
            layout.addWidget(btn)

        self.setLayout(layout)
