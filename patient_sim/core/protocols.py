from enum import Enum
from typing import Dict, List, Tuple

from patient_sim.core.patient_state import PatientState


class Level(str, Enum):
    EMT = "EMT"
    AEMT = "AEMT"
    PARAMEDIC = "Paramedic"


CHEST_PAIN_EXPECTED_STEPS: Dict[Level, List[str]] = {
    Level.EMT: [
        "Primary Assessment",
        "Secondary Assessment",
        "Apply O2 (Nasal Cannula)",
        "Aspirin 324mg PO",
        "Transport Decision",
        "Notify Hospital",
    ],
    Level.AEMT: [
        "Primary Assessment",
        "Secondary Assessment",
        "Apply O2 (Nasal Cannula)",
        "Aspirin 324mg PO",
        "Establish IV/IO",
        "Nitroglycerin 0.4mg SL",
        "Transport Decision",
        "Notify Hospital",
    ],
    Level.PARAMEDIC: [
        "Primary Assessment",
        "Secondary Assessment",
        "Apply O2 (Nasal Cannula)",
        "Aspirin 324mg PO",
        "Establish IV/IO",
        "12-Lead Acquisition",
        "Nitroglycerin 0.4mg SL",
        "Transport Decision",
        "Notify Hospital",
    ],
}


ALLOWED_ACTIONS: Dict[Level, List[str]] = {
    Level.EMT: [
        "Primary Assessment",
        "Secondary Assessment",
        "Apply O2 (Nasal Cannula)",
        "Apply O2 (NRB)",
        "Place OPA",
        "Place NPA",
        "Bag-Valve Ventilation",
        "Aspirin 324mg PO",
        "Transport Decision",
        "Notify Hospital",
        "Reassess Vitals",
    ],
    Level.AEMT: [
        "Primary Assessment",
        "Secondary Assessment",
        "Apply O2 (Nasal Cannula)",
        "Apply O2 (NRB)",
        "Place OPA",
        "Place NPA",
        "Bag-Valve Ventilation",
        "Aspirin 324mg PO",
        "Establish IV/IO",
        "Nitroglycerin 0.4mg SL",
        "Transport Decision",
        "Notify Hospital",
        "Reassess Vitals",
    ],
    Level.PARAMEDIC: [
        "Primary Assessment",
        "Secondary Assessment",
        "Apply O2 (Nasal Cannula)",
        "Apply O2 (NRB)",
        "Place OPA",
        "Place NPA",
        "Bag-Valve Ventilation",
        "Aspirin 324mg PO",
        "Establish IV/IO",
        "12-Lead Acquisition",
        "Nitroglycerin 0.4mg SL",
        "Transport Decision",
        "Notify Hospital",
        "Reassess Vitals",
    ],
}


def get_allowed_actions(level: Level) -> List[str]:
    return ALLOWED_ACTIONS[level]


def apply_intervention(level: Level, patient: PatientState, intervention: str) -> Tuple[bool, str]:
    if intervention not in ALLOWED_ACTIONS[level]:
        return False, "Out of scope for this certification level under Massachusetts OEMS."

    feedback = ""
    successful = True

    if intervention == "Primary Assessment":
        feedback = "Primary survey completed: airway patent, breathing labored, circulation adequate."\
            " Continue focused assessment per MA chest pain protocol."
        patient.add_action(intervention)

    elif intervention == "Secondary Assessment":
        feedback = "Secondary survey notes chest pain radiating to left arm, onset at rest, no trauma."
        patient.add_action(intervention)

    elif intervention == "Apply O2 (Nasal Cannula)":
        patient.improve_with_basic_care()
        feedback = "Oxygen via nasal cannula applied at 2-4 LPM, SpO2 improving."
        patient.add_action(intervention)

    elif intervention == "Apply O2 (NRB)":
        patient.improve_with_basic_care()
        feedback = "High-flow oxygen via NRB applied at 12-15 LPM. Monitor for need to downgrade."
        patient.add_action(intervention)

    elif intervention == "Place OPA":
        feedback = "OPA placed; airway maintained."
        patient.add_action(intervention)

    elif intervention == "Place NPA":
        feedback = "NPA placed; airway maintained."
        patient.add_action(intervention)

    elif intervention == "Bag-Valve Ventilation":
        feedback = "BVM support provided with appropriate rate; oxygenation supported."
        patient.improve_with_basic_care()
        patient.add_action(intervention)

    elif intervention == "Aspirin 324mg PO":
        feedback = "Aspirin administered per MA chest pain protocol after confirming no contraindications."
        patient.improve_with_definitive_care()
        patient.add_action(intervention)

    elif intervention == "Establish IV/IO":
        feedback = "IV established; ready for medication or fluid bolus per protocol."
        patient.add_action(intervention)

    elif intervention == "12-Lead Acquisition":
        feedback = "12-lead ECG obtained; ST elevations concerning for STEMI noted, notify early."
        patient.add_action(intervention)

    elif intervention == "Nitroglycerin 0.4mg SL":
        if patient.bp_sys < 100:
            feedback = "Nitro contraindicated: systolic BP < 100. Treat hypotension first and consult medical control."
            patient.add_critical_error("Improper nitroglycerin administration attempt with low BP")
            successful = False
        else:
            feedback = "Nitroglycerin given sublingually after confirming SBP > 100 and no recent PDE5 use. Pain easing."
            patient.improve_with_definitive_care()
            patient.add_action(intervention)

    elif intervention == "Transport Decision":
        feedback = "Transport initiated with cardiac monitor, ready for early notification."
        patient.add_action(intervention)

    elif intervention == "Notify Hospital":
        feedback = "Hospital notified with ACS alert and ETA provided per MA protocol."
        patient.add_action(intervention)

    elif intervention == "Reassess Vitals":
        feedback = "Vitals reassessed; trending documented." \
            f" HR {patient.hr}, BP {patient.bp_sys}/{patient.bp_dia}, SpO2 {patient.spo2}."
        patient.add_action(intervention)

    else:
        feedback = "Action noted."
        patient.add_action(intervention)

    patient._update_stability()
    return successful, feedback
