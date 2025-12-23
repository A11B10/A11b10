from dataclasses import dataclass
from typing import Dict

from patient_sim.core.protocols import CHEST_PAIN_EXPECTED_STEPS, Level


@dataclass
class Scenario:
    key: str
    name: str
    description: str
    expected_steps: Dict[Level, list]


SCENARIOS: Dict[str, Scenario] = {
    "chest_pain": Scenario(
        key="chest_pain",
        name="Adult Chest Pain (Possible ACS)",
        description=(
            "Adult patient in the back of the ambulance with ischemic chest discomfort, "
            "mild hypotension risk, and anxious demeanor. Follow MA OEMS chest pain flow: "
            "ABCs, oxygen as indicated, aspirin, IV access for AEMT/Paramedic, nitro if not contraindicated, "
            "12-lead for Paramedic, transport and notify."),
        expected_steps=CHEST_PAIN_EXPECTED_STEPS,
    ),
}


def get_scenario(key: str) -> Scenario:
    return SCENARIOS[key]
