"""Seed the database with CCS cases for development."""

import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.database import Base
from app.models.ccs_case import CcsCase, CcsAction, CcsStatus
from app.core.config import settings


CCS_CASES = [
    {
        "title": "Chest Pain / Acute Coronary Syndrome",
        "presenting_complaint": "55-year-old male with crushing substernal chest pain radiating to left arm, associated with diaphoresis and nausea for 2 hours.",
        "history": "PMH: hypertension, hyperlipidemia, type 2 diabetes. 30-pack-year smoking history. Family history of MI in father at age 50. No prior cardiac history. Medications: lisinopril 10mg daily, atorvastatin 20mg daily, metformin 500mg BID.",
        "vital_signs": {"hr": 98, "bp": "155/95", "rr": 20, "temp": 37.0, "o2sat": 97},
        "physical_exam": "Patient is anxious and diaphoretic. CV: regular rate and rhythm, no murmurs/rubs/gallops. Lungs: clear bilaterally. Abdomen: soft, non-tender. No JVD or peripheral edema.",
        "expected_diagnosis": "Acute ST-elevation myocardial infarction (STEMI)",
        "expected_actions": [
            {"action": "Aspirin 325mg", "type": "medication"},
            {"action": "ECG", "type": "procedure"},
            {"action": "Troponin", "type": "lab"},
            {"action": "Oxygen", "type": "medication"},
            {"action": "Nitroglycerin", "type": "medication"},
            {"action": "Cardiology consult", "type": "consult"},
            {"action": "Chest X-ray", "type": "imaging"},
        ],
        "case_duration_minutes": 25,
        "status_updates": [
            {"time_seconds": 300, "condition": "no_ecg", "change": "worsening", "vitals": {"hr": 110, "bp": "145/90"}},
            {"time_seconds": 600, "condition": "no_aspirin", "change": "critical", "vitals": {"hr": 120, "bp": "130/85", "o2sat": 94}},
        ],
        "actions": [
            {"action_type": "medication", "description": "Aspirin 325mg PO/chewed", "category": "medication", "is_correct": True, "order": 1},
            {"action_type": "procedure", "description": "12-lead ECG", "category": "procedure", "is_correct": True, "order": 2},
            {"action_type": "medication", "description": "Oxygen via nasal cannula", "category": "medication", "is_correct": True, "order": 3},
            {"action_type": "medication", "description": "Nitroglycerin 0.4mg SL q5min", "category": "medication", "is_correct": True, "order": 4},
            {"action_type": "lab", "description": "High-sensitivity troponin I", "category": "lab", "is_correct": True, "order": 5},
            {"action_type": "lab", "description": "CBC, CMP, coagulation panel", "category": "lab", "is_correct": True, "order": 6},
            {"action_type": "imaging", "description": "Chest X-ray (portable)", "category": "imaging", "is_correct": True, "order": 7},
            {"action_type": "consult", "description": "Cardiology consult for emergent catheterization", "category": "consult", "is_correct": True, "order": 8},
            {"action_type": "medication", "description": "Morphine 2-4mg IV for pain", "category": "medication", "is_correct": True, "order": 9},
            {"action_type": "medication", "description": "Thrombolytics (tPA)", "category": "medication", "is_correct": False, "order": 10},
            {"action_type": "medication", "description": "Heparin IV bolus", "category": "medication", "is_correct": False, "order": 11},
        ],
    },
    {
        "title": "Acute Shortness of Breath / Pulmonary Embolism",
        "presenting_complaint": "A 62-year-old female presents with sudden-onset shortness of breath and pleuritic chest pain. She recently returned from a 10-hour flight 3 days ago.",
        "history": "PMH: obesity, hypertension, history of DVT 5 years ago. Current medications: amlodipine 5mg daily. No known allergies. Surgical history: cholecystectomy 10 years ago.",
        "vital_signs": {"hr": 112, "bp": "130/85", "rr": 28, "temp": 37.2, "o2sat": 89},
        "physical_exam": "Patient appears anxious and tachypneic. Lungs: clear to auscultation bilaterally. CV: tachycardia, no murmurs. Left calf slightly swollen and tender to palpation. No JVD.",
        "expected_diagnosis": "Acute pulmonary embolism (PE)",
        "expected_actions": [
            {"action": "CT angiography chest", "type": "imaging"},
            {"action": "D-dimer", "type": "lab"},
            {"action": "Anticoagulation", "type": "medication"},
            {"action": "ECG", "type": "procedure"},
            {"action": "Chest X-ray", "type": "imaging"},
            {"action": "Oxygen", "type": "medication"},
        ],
        "case_duration_minutes": 25,
        "status_updates": [
            {"time_seconds": 240, "condition": "no_o2", "change": "worsening", "vitals": {"o2sat": 85, "rr": 32}},
            {"time_seconds": 480, "condition": "no_anticoagulation", "change": "critical", "vitals": {"hr": 125, "bp": "100/70", "o2sat": 82}},
        ],
        "actions": [
            {"action_type": "imaging", "description": "Chest X-ray (portable)", "category": "imaging", "is_correct": True, "order": 1},
            {"action_type": "medication", "description": "Oxygen via nasal cannula to maintain O2 sat >92%", "category": "medication", "is_correct": True, "order": 2},
            {"action_type": "procedure", "description": "12-lead ECG", "category": "procedure", "is_correct": True, "order": 3},
            {"action_type": "lab", "description": "D-dimer assay", "category": "lab", "is_correct": True, "order": 4},
            {"action_type": "imaging", "description": "CT pulmonary angiography (CTPA)", "category": "imaging", "is_correct": True, "order": 5},
            {"action_type": "lab", "description": "CBC, CMP, PT/PTT, troponin, BNP", "category": "lab", "is_correct": True, "order": 6},
            {"action_type": "medication", "description": "LMWH (enoxaparin) 1mg/kg SC BID", "category": "medication", "is_correct": True, "order": 7},
            {"action_type": "consult", "description": "Hematology/Thromboembolism consult", "category": "consult", "is_correct": True, "order": 8},
            {"action_type": "medication", "description": "IV heparin bolus + infusion", "category": "medication", "is_correct": False, "order": 9},
            {"action_type": "imaging", "description": "Ventilation-perfusion (V/Q) scan", "category": "imaging", "is_correct": True, "order": 10},
        ],
    },
    {
        "title": "Altered Mental Status / Hypoglycemia",
        "presenting_complaint": "A 68-year-old male with diabetes found confused and diaphoretic by family. Unable to provide history. Last known well 2 hours ago.",
        "history": "PMH: type 2 diabetes on insulin, coronary artery disease, CKD stage 3. Medications: insulin glargine 30U qHS, insulin aspart sliding scale, metoprolol 50mg BID, atorvastatin 40mg daily. Family reports he has been eating poorly recently due to GI illness.",
        "vital_signs": {"hr": 88, "bp": "140/88", "rr": 16, "temp": 36.8, "o2sat": 96},
        "physical_exam": "Patient is confused, oriented only to self. Skin: diaphoretic, warm. CV: regular rate and rhythm. Lungs: clear. Neuro: lethargic but withdraws to pain bilaterally. No focal deficits. Pupils equal and reactive.",
        "expected_diagnosis": "Severe hypoglycemia (due to insulin therapy with decreased oral intake)",
        "expected_actions": [
            {"action": "Fingerstick glucose", "type": "lab"},
            {"action": "D50 IV", "type": "medication"},
            {"action": "Glucagon IM", "type": "medication"},
            {"action": "CBC BMP", "type": "lab"},
            {"action": "CT head", "type": "imaging"},
        ],
        "case_duration_minutes": 25,
        "status_updates": [
            {"time_seconds": 120, "condition": "no_glucose_check", "change": "critical", "vitals": {"hr": 55, "bp": "110/70"}},
            {"time_seconds": 300, "condition": "no_dextrose", "change": "critical", "vitals": {"hr": 50, "bp": "100/60", "o2sat": 92}},
        ],
        "actions": [
            {"action_type": "lab", "description": "Fingerstick blood glucose (stat)", "category": "lab", "is_correct": True, "order": 1},
            {"action_type": "medication", "description": "D50W 1 amp (25g) IV push", "category": "medication", "is_correct": True, "order": 2},
            {"action_type": "medication", "description": "Glucagon 1mg IM (if no IV access)", "category": "medication", "is_correct": True, "order": 3},
            {"action_type": "lab", "description": "CBC, CMP, magnesium, phosphorus", "category": "lab", "is_correct": True, "order": 4},
            {"action_type": "imaging", "description": "Non-contrast CT head", "category": "imaging", "is_correct": True, "order": 5},
            {"action_type": "medication", "description": "IV fluids (D5NS) maintenance", "category": "medication", "is_correct": True, "order": 6},
            {"action_type": "lab", "description": "Hemoglobin A1c", "category": "lab", "is_correct": True, "order": 7},
            {"action_type": "medication", "description": "Insulin sliding scale", "category": "medication", "is_correct": False, "order": 8},
        ],
    },
    {
        "title": "Post-Operative Fever / Wound Infection",
        "presenting_complaint": "A 45-year-old female with fever and increasing pain at surgical incision site 3 days after open cholecystectomy.",
        "history": "PMH: obesity, GERD. Surgical history: open cholecystectomy 3 days ago for symptomatic cholelithiasis. No known drug allergies. Tolerating clear liquids. Has been ambulating. Incision noted to be erythematous with serosanguinous drainage.",
        "vital_signs": {"hr": 102, "bp": "128/76", "rr": 18, "temp": 38.9, "o2sat": 97},
        "physical_exam": "Patient awake, uncomfortable. Abdomen: soft, mild diffuse tenderness. Surgical wound in RUQ with 5cm area of erythema, warmth, and moderate serosanguinous drainage. No purulence. Lungs: clear. CV: tachycardic, regular.",
        "expected_diagnosis": "Surgical site infection / wound cellulitis",
        "expected_actions": [
            {"action": "Wound culture", "type": "procedure"},
            {"action": "Blood cultures", "type": "lab"},
            {"action": "CBC with differential", "type": "lab"},
            {"action": "Start broad-spectrum antibiotics", "type": "medication"},
            {"action": "Wound exploration", "type": "procedure"},
            {"action": "Infectious disease consult", "type": "consult"},
        ],
        "case_duration_minutes": 25,
        "status_updates": [
            {"time_seconds": 300, "condition": "no_cultures", "change": "worsening", "vitals": {"temp": 39.2, "hr": 108}},
            {"time_seconds": 600, "condition": "no_antibiotics", "change": "critical", "vitals": {"temp": 39.5, "hr": 115, "bp": "110/70"}},
        ],
        "actions": [
            {"action_type": "lab", "description": "CBC with differential", "category": "lab", "is_correct": True, "order": 1},
            {"action_type": "lab", "description": "Blood cultures (2 sets)", "category": "lab", "is_correct": True, "order": 2},
            {"action_type": "procedure", "description": "Wound culture (aerobic and anaerobic)", "category": "procedure", "is_correct": True, "order": 3},
            {"action_type": "procedure", "description": "Wound exploration and bedside I&D", "category": "procedure", "is_correct": True, "order": 4},
            {"action_type": "medication", "description": "Vancomycin + Piperacillin-tazobactam (Zosyn)", "category": "medication", "is_correct": True, "order": 5},
            {"action_type": "imaging", "description": "CT abdomen with IV contrast", "category": "imaging", "is_correct": True, "order": 6},
            {"action_type": "consult", "description": "Infectious Disease consult", "category": "consult", "is_correct": True, "order": 7},
            {"action_type": "lab", "description": "CRP and ESR", "category": "lab", "is_correct": True, "order": 8},
            {"action_type": "medication", "description": "Ceftriaxone alone", "category": "medication", "is_correct": False, "order": 9},
            {"action_type": "medication", "description": "Antipyretics (acetaminophen)", "category": "medication", "is_correct": True, "order": 10},
        ],
    },
    {
        "title": "Abdominal Pain / Acute Cholecystitis",
        "presenting_complaint": "A 38-year-old female with acute-onset right upper quadrant abdominal pain radiating to the right shoulder, associated with nausea and vomiting. Pain started after eating a fatty meal.",
        "history": "PMH: obesity, prior similar episodes that resolved spontaneously. G2P1. Medications: oral contraceptive. No known allergies. Family history: gallstones in mother.",
        "vital_signs": {"hr": 104, "bp": "138/86", "rr": 18, "temp": 38.2, "o2sat": 98},
        "physical_exam": "Patient in moderate distress, holding RUQ. Abdomen: tender to palpation in RUQ with positive Murphy sign. No rebound or guarding. Bowel sounds present. No jaundice. Lungs: clear.",
        "expected_diagnosis": "Acute cholecystitis due to cholelithiasis",
        "expected_actions": [
            {"action": "RUQ ultrasound", "type": "imaging"},
            {"action": "CBC CMP lipase", "type": "lab"},
            {"action": "IV fluids", "type": "medication"},
            {"action": "NPO", "type": "order"},
            {"action": "Antibiotics", "type": "medication"},
            {"action": "General surgery consult", "type": "consult"},
        ],
        "case_duration_minutes": 25,
        "status_updates": [
            {"time_seconds": 240, "condition": "no_imaging", "change": "worsening", "vitals": {"temp": 38.5, "pain": "increasing"}},
            {"time_seconds": 480, "condition": "no_antibiotics", "change": "critical", "vitals": {"temp": 39.0, "hr": 115, "bp": "125/80"}},
        ],
        "actions": [
            {"action_type": "lab", "description": "CBC with differential", "category": "lab", "is_correct": True, "order": 1},
            {"action_type": "lab", "description": "CMP, lipase, total/direct bilirubin", "category": "lab", "is_correct": True, "order": 2},
            {"action_type": "imaging", "description": "RUQ ultrasound with gallbladder series", "category": "imaging", "is_correct": True, "order": 3},
            {"action_type": "medication", "description": "IV fluids (NS or LR)", "category": "medication", "is_correct": True, "order": 4},
            {"action_type": "medication", "description": "NPO status", "category": "order", "is_correct": True, "order": 5},
            {"action_type": "medication", "description": "IV antibiotics (ceftriaxone + metronidazole)", "category": "medication", "is_correct": True, "order": 6},
            {"action_type": "medication", "description": "Analgesics (ketorolac or hydromorphone)", "category": "medication", "is_correct": True, "order": 7},
            {"action_type": "consult", "description": "General surgery consult", "category": "consult", "is_correct": True, "order": 8},
            {"action_type": "medication", "description": "Antiemetics (ondansetron)", "category": "medication", "is_correct": True, "order": 9},
            {"action_type": "imaging", "description": "HIDA scan", "category": "imaging", "is_correct": False, "order": 10},
            {"action_type": "lab", "description": "Amylase", "category": "lab", "is_correct": True, "order": 11},
        ],
    },
]

CASE_ACTION_CATEGORIES = {
    "imaging": ["CT", "MRI", "Ultrasound", "X-ray", "V/Q scan", "HIDA scan", "Echocardiogram"],
    "lab": ["CBC", "CMP", "Troponin", "D-dimer", "BNP", "LFTs", "Lipase", "Blood cultures", "Urinalysis", "Glucose", "PT/PTT/INR"],
    "medication": ["Aspirin", "Nitroglycerin", "Oxygen", "Antibiotics", "IV fluids", "Analgesics", "Antiemetics", "Insulin", "Anticoagulation"],
    "procedure": ["ECG", "Central line", "Intubation", "Chest tube", "I&D", "Wound culture", "Lumbar puncture"],
    "consult": ["Cardiology", "Surgery", "ICU", "Infectious Disease", "Hematology", "GI", "Neurology"],
    "disposition": ["Admit to floor", "Admit to ICU", "Discharge home", "Transfer", "Observation"],
}


async def seed():
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_maker() as session:
        existing = await session.execute(
            __import__("sqlalchemy").select(CcsCase).limit(1)
        )
        if existing.scalar_one_or_none():
            print("CCS cases already exist, skipping seed.")
            return

        for case_data in CCS_CASES:
            actions_data = case_data.pop("actions")
            case = CcsCase(
                id=uuid.uuid4(),
                **case_data,
            )

            for i, action_data in enumerate(actions_data):
                action = CcsAction(
                    id=uuid.uuid4(),
                    case_id=case.id,
                    **action_data,
                )
                session.add(action)

            session.add(case)

        await session.commit()
        print(f"Seeded {len(CCS_CASES)} CCS cases.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
