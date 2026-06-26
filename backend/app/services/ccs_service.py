import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.ccs_case import (
    CcsCase, CcsAction, CcsSession, CcsSessionAction, CcsStatus,
)
from app.schemas.ccs import CcsScoreBreakdown

# ---------------------------------------------------------------------------
# Simulated result delays (minutes of case time before a result is available)
# ---------------------------------------------------------------------------
_RESULT_DELAYS: list[tuple[list[str], int]] = [
    (["ecg", "ekg", "12-lead", "electrocardiogram", "fingerstick", "glucometer"], 5),
    (["chest x-ray", "x-ray", "xr ", "portable cxr", "cxr"], 15),
    (["urinalysis", " ua ", "urine culture"], 20),
    (["cbc", "complete blood count", "cmp", "troponin", "d-dimer", "bnp", "pt/ptt",
      "inr", "lft", "lipase", "lactate", "glucose", "hba1c", "magnesium", "phosphorus",
      "crp", "esr", "arterial blood gas", "abg", "bmp"], 45),
    (["ct ", "computed tomography", "ct head", "ct chest", "ct abdomen",
      "ct pulmonary", "ctpa", "ct angio"], 60),
    (["echocardiogram", "echo ", "tte ", "transthoracic", "mri "], 90),
    (["v/q scan", "ventilation", "perfusion scan"], 120),
    (["blood culture", "culture", "sensitivity"], 4320),   # 72 hours
]

# ---------------------------------------------------------------------------
# Generic result templates keyed by keyword fragments
# ---------------------------------------------------------------------------
_RESULT_TEMPLATES: dict[str, str] = {
    "troponin": "Troponin I: 2.8 ng/mL (ref <0.04) ↑↑  — consistent with myocardial injury",
    "ecg": (
        "12-Lead ECG: Normal sinus rhythm at 98 bpm. ST-segment elevation in leads II, III, aVF "
        "and V4–V6. Reciprocal ST depression in aVL. No Q waves. "
        "Impression: Inferior STEMI pattern — cardiology activation recommended."
    ),
    "12-lead": (
        "12-Lead ECG: Normal sinus rhythm at 98 bpm. ST-segment elevation in leads II, III, aVF "
        "and V4–V6. Reciprocal ST depression in aVL. No Q waves. "
        "Impression: Inferior STEMI pattern — cardiology activation recommended."
    ),
    "chest x-ray": (
        "CXR: PA view. Heart size upper limits of normal. Lung fields clear without focal "
        "infiltrate, effusion, or pneumothorax. Mediastinum normal width. Bony thorax intact."
    ),
    "cbc": (
        "CBC:\n"
        "  WBC 11.4 K/uL (ref 4.5–11.0) ↑\n"
        "  Hgb 14.2 g/dL\n"
        "  Hct 42%\n"
        "  Plt 215 K/uL\n"
        "  Differential: 78% PMNs, 14% lymphocytes, 6% monocytes, 2% eosinophils"
    ),
    "cmp": (
        "CMP:\n"
        "  Na 138, K 4.1, Cl 102, CO₂ 24, BUN 18, Cr 1.0, Gluc 142 ↑\n"
        "  AST 34, ALT 28, Alk Phos 88, Total Bili 0.8\n"
        "  Ca 9.1, Alb 4.0\n"
        "  eGFR >60"
    ),
    "d-dimer": "D-dimer: 4,820 ng/mL FEU (ref <500) ↑↑ — markedly elevated, PE cannot be excluded",
    "bnp": "BNP: 580 pg/mL (ref <100) ↑ — elevated, consistent with right heart strain",
    "urinalysis": (
        "UA:\n"
        "  Color: yellow, clear\n"
        "  SG 1.018, pH 6.0\n"
        "  Glucose neg, Protein trace, Blood neg, LE neg, Nitrites neg\n"
        "  Microscopy: 0–2 WBC/hpf, 0–2 RBC/hpf, no casts, no bacteria"
    ),
    "ct pulmonary": (
        "CTPA Report:\n"
        "FINDINGS: Filling defects within the right main pulmonary artery extending into the "
        "right lower lobe segmental arteries. No saddle embolus. No evidence of right heart "
        "strain on CT (normal RV/LV ratio). No pleural effusion. No pneumonia.\n"
        "IMPRESSION: Acute pulmonary embolism involving the right main and right lower lobe "
        "segmental arteries."
    ),
    "ctpa": (
        "CTPA Report:\n"
        "FINDINGS: Filling defects within the right main pulmonary artery extending into the "
        "right lower lobe segmental arteries. No saddle embolus. No evidence of right heart "
        "strain on CT (normal RV/LV ratio). No pleural effusion. No pneumonia.\n"
        "IMPRESSION: Acute pulmonary embolism involving the right main and right lower lobe "
        "segmental arteries."
    ),
    "ct head": (
        "CT Head without contrast:\n"
        "No acute intracranial hemorrhage, mass, or midline shift. No hyperdense lesion. "
        "Gray-white differentiation preserved. Ventricles and sulci normal for age.\n"
        "IMPRESSION: No acute intracranial pathology."
    ),
    "lipase": "Lipase: 1,240 U/L (ref 13–60) ↑↑↑ — markedly elevated, consistent with acute pancreatitis",
    "glucose": "Fingerstick glucose: 42 mg/dL ↓ — hypoglycemia confirmed",
    "blood culture": (
        "Blood cultures × 2 sets (aerobic/anaerobic):\n"
        "PRELIMINARY (48h): No growth to date.\n"
        "Note: Final results pending at 72h."
    ),
    "echocardiogram": (
        "TTE Report:\n"
        "LV: Normal size and systolic function. EF ~55%. No regional wall motion abnormality.\n"
        "RV: Mildly dilated with preserved function. D-sign absent.\n"
        "Valves: No significant valvular disease.\n"
        "Pericardium: No effusion.\n"
        "IMPRESSION: Preserved LV function. Mild RV dilation — correlate with clinical concern "
        "for pulmonary hypertension or PE."
    ),
    "v/q": (
        "V/Q Scan Report:\n"
        "FINDINGS: Multiple segmental perfusion defects with preserved ventilation in the right "
        "lower lobe (high probability pattern).\n"
        "IMPRESSION: High probability for pulmonary embolism per PIOPED II criteria."
    ),
    "abg": (
        "Arterial Blood Gas (room air):\n"
        "  pH 7.49\n"
        "  pCO₂ 28 mmHg ↓\n"
        "  pO₂ 58 mmHg ↓\n"
        "  HCO₃ 21 mEq/L\n"
        "  SaO₂ 89%\n"
        "Interpretation: Acute respiratory alkalosis with hypoxemia"
    ),
    "pt/ptt": (
        "Coagulation studies:\n"
        "  PT 12.1 s (ref 11.0–13.5)\n"
        "  PTT 29.4 s (ref 25–35)\n"
        "  INR 1.0"
    ),
    "inr": "INR: 1.0 (therapeutic anticoagulation not yet achieved — expected with new warfarin dosing)",
    "lactate": "Lactate: 3.8 mmol/L (ref <2.0) ↑ — elevated, possible tissue hypoperfusion",
    "lft": (
        "LFTs:\n"
        "  AST 34, ALT 28, Alk Phos 88, Total Bilirubin 0.8, Direct Bili 0.3\n"
        "  Albumin 4.0 g/dL, Total Protein 7.2 g/dL\n"
        "  GGT 38"
    ),
}


def _get_result_delay(action_text: str) -> int | None:
    """Return simulated minutes until result is available, or None if instant/no result."""
    lower = action_text.lower()
    for keywords, delay in _RESULT_DELAYS:
        if any(kw in lower for kw in keywords):
            return delay
    return None


def _get_result_text(action_text: str) -> str:
    """Return a simulated result string for this order."""
    lower = action_text.lower()
    for key, template in _RESULT_TEMPLATES.items():
        if key in lower:
            return template
    # Generic fallback by category
    if any(w in lower for w in ["ct ", "mri ", "x-ray", "ultrasound", "scan", "imaging"]):
        return "Imaging complete. No acute findings to report. Correlate with clinical presentation."
    if any(w in lower for w in ["cbc", "cmp", "lab", "level", "panel", "test", "culture", "assay"]):
        return "Laboratory result: All values within normal reference ranges."
    return None


class CcsService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_cases(self) -> list[CcsCase]:
        query = select(CcsCase).order_by(CcsCase.created_at.desc())
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_case_by_id(self, case_id: uuid.UUID) -> CcsCase | None:
        query = (
            select(CcsCase)
            .options(joinedload(CcsCase.actions))
            .where(CcsCase.id == case_id)
        )
        result = await self.db.execute(query)
        return result.unique().scalar_one_or_none()

    async def start_case(self, user_id: uuid.UUID, case_id: uuid.UUID) -> CcsSession:
        case = await self.get_case_by_id(case_id)
        if not case:
            raise ValueError("Case not found")

        session = CcsSession(
            user_id=user_id,
            case_id=case_id,
            status=CcsStatus.STABLE,
            score=0,
            simulated_time_minutes=0,
            current_vitals=dict(case.vital_signs),
            started_at=datetime.now(timezone.utc),
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def get_session(self, session_id: uuid.UUID) -> CcsSession | None:
        query = (
            select(CcsSession)
            .options(
                joinedload(CcsSession.actions),
                joinedload(CcsSession.case).joinedload(CcsCase.actions),
            )
            .where(CcsSession.id == session_id)
        )
        result = await self.db.execute(query)
        return result.unique().scalar_one_or_none()

    async def get_session_state(self, session_id: uuid.UUID, user_id: uuid.UUID) -> dict:
        session = await self.get_session(session_id)
        if not session or session.user_id != user_id:
            raise ValueError("Session not found")

        elapsed = 0
        if session.started_at:
            end = session.completed_at or datetime.now(timezone.utc)
            elapsed = int((end - session.started_at).total_seconds())

        case = session.case
        vitals = session.current_vitals or (dict(case.vital_signs) if case else {})

        return {
            "id": session.id,
            "case_id": session.case_id,
            "status": session.status.value,
            "score": session.score,
            "started_at": session.started_at.isoformat() if session.started_at else None,
            "completed_at": session.completed_at.isoformat() if session.completed_at else None,
            "elapsed_seconds": elapsed,
            "simulated_time_minutes": session.simulated_time_minutes,
            "current_vitals": vitals,
            "case": {
                "id": case.id,
                "title": case.title,
                "presenting_complaint": case.presenting_complaint,
                "history": case.history,
                "vital_signs": case.vital_signs,
                "physical_exam": case.physical_exam,
                "expected_diagnosis": case.expected_diagnosis,
                "case_duration_minutes": case.case_duration_minutes,
            } if case else None,
            "actions": [
                {
                    "id": a.id,
                    "action_type": a.action_type,
                    "action_text": a.action_text,
                    "time_elapsed_seconds": a.time_elapsed_seconds,
                    "is_correct": a.is_correct,
                    "created_at": a.created_at.isoformat() if a.created_at else None,
                    "result_available_at_minutes": a.result_available_at_minutes,
                    "result_text": a.result_text if (
                        a.result_available_at_minutes is not None
                        and a.result_available_at_minutes <= session.simulated_time_minutes
                    ) else None,
                }
                for a in session.actions
            ],
        }

    def _evaluate_action(
        self,
        action_type: str,
        action_text: str,
        case: CcsCase,
        elapsed: int,
    ) -> bool:
        action_lower = action_text.lower()

        for expected in case.expected_actions:
            if isinstance(expected, dict):
                expected_text = expected.get("action", "").lower()
                expected_type = expected.get("type", "")
            else:
                expected_text = str(expected).lower()
                expected_type = "order"

            if expected_type == action_type and expected_text in action_lower:
                return True

        is_harmful = any(
            word in action_lower
            for word in ["thrombolytic", "tpa", "nitroprusside"]
        )
        if is_harmful and action_type in ("medication", "order"):
            return False

        correct_categories = {
            "imaging": ["ct", "mri", "x-ray", "ultrasound", "echocardiogram", "v/q"],
            "lab": ["cbc", "cmp", "troponin", "d-dimer", "bnp", "lft", "lipase",
                    "blood culture", "urinalysis", "abg", "lactate", "pt/ptt", "inr"],
            "medication": ["aspirin", "nitroglycerin", "oxygen", "antibiotic", "iv fluid",
                           "insulin", "dextrose", "enoxaparin", "lmwh", "heparin", "morphine",
                           "anticoagul"],
            "procedure": ["ecg", "ekg", "central line", "intubation", "chest tube",
                          "paracentesis", "lumbar puncture", "arterial line"],
            "consult": ["cardiology", "surgery", "icu", "infectious disease", "hematology",
                        "neurology", "nephrology", "gi consult"],
        }

        for cat, keywords in correct_categories.items():
            if cat == action_type or action_type == "order":
                for kw in keywords:
                    if kw in action_lower:
                        return True

        return False

    async def submit_action(
        self,
        session_id: uuid.UUID,
        user_id: uuid.UUID,
        action_type: str,
        action_text: str,
    ) -> dict:
        session = await self.get_session(session_id)
        if not session or session.user_id != user_id:
            raise ValueError("Session not found")

        if session.completed_at:
            raise ValueError("Session already completed")

        elapsed = int((datetime.now(timezone.utc) - session.started_at).total_seconds())
        case = session.case

        is_correct = self._evaluate_action(action_type, action_text, case, elapsed)

        # Compute result timing (None = no pending result for this action type)
        result_delay = _get_result_delay(action_text)
        result_available_at = (
            session.simulated_time_minutes + result_delay
            if result_delay is not None
            else None
        )
        result_text = _get_result_text(action_text) if result_delay is not None else None

        session_action = CcsSessionAction(
            session_id=session_id,
            action_id=None,
            action_type=action_type,
            action_text=action_text,
            time_elapsed_seconds=elapsed,
            is_correct=is_correct,
            result_available_at_minutes=result_available_at,
            result_text=result_text,
        )
        self.db.add(session_action)

        if not is_correct:
            session.score = max(0, session.score - 10)
        else:
            timely_bonus = 5 if elapsed < 120 else 0
            session.score += 5 + timely_bonus

        session.status = self._update_status(session, elapsed)

        await self.db.flush()
        return await self.get_session_state(session_id, user_id)

    async def advance_time(
        self, session_id: uuid.UUID, user_id: uuid.UUID, minutes: int
    ) -> dict:
        """Advance the simulated case clock. Returns newly available results and updated vitals."""
        session = await self.get_session(session_id)
        if not session or session.user_id != user_id:
            raise ValueError("Session not found")
        if session.completed_at:
            raise ValueError("Session already completed")

        old_time = session.simulated_time_minutes
        new_time = old_time + minutes
        session.simulated_time_minutes = new_time

        # Update vitals based on status_updates triggers
        case = session.case
        vitals = dict(session.current_vitals or case.vital_signs)
        for update in (case.status_updates or []):
            trigger_seconds = update.get("time_seconds", 0)
            trigger_minutes = trigger_seconds / 60
            # Apply if we just crossed this threshold
            if old_time < trigger_minutes <= new_time:
                condition = update.get("condition", "")
                # Check if the mitigating action has been taken
                actions_taken = {a.action_text.lower() for a in session.actions}
                condition_mitigated = any(
                    condition.replace("no_", "").replace("_", " ") in a
                    for a in actions_taken
                )
                if not condition_mitigated:
                    change = update.get("change", "")
                    if change == "worsening" and session.status == CcsStatus.STABLE:
                        session.status = CcsStatus.WORSENING
                    elif change == "critical":
                        session.status = CcsStatus.CRITICAL
                    # Update vitals
                    for k, v in update.get("vitals", {}).items():
                        vitals[k] = v

        session.current_vitals = vitals

        # Find newly resulted orders
        new_results = [
            {
                "id": a.id,
                "action_type": a.action_type,
                "action_text": a.action_text,
                "time_elapsed_seconds": a.time_elapsed_seconds,
                "is_correct": a.is_correct,
                "created_at": a.created_at.isoformat() if a.created_at else None,
                "result_available_at_minutes": a.result_available_at_minutes,
                "result_text": a.result_text,
            }
            for a in session.actions
            if (
                a.result_available_at_minutes is not None
                and old_time < a.result_available_at_minutes <= new_time
                and a.result_text is not None
            )
        ]

        await self.db.flush()

        return {
            "simulated_time_minutes": new_time,
            "new_results": new_results,
            "current_vitals": vitals,
            "status": session.status.value,
        }

    def _update_status(self, session: CcsSession, elapsed: int) -> CcsStatus:
        recent_wrong = sum(
            1 for a in session.actions
            if not a.is_correct and a.time_elapsed_seconds > elapsed - 300
        )
        if recent_wrong >= 3:
            return CcsStatus.CRITICAL
        if recent_wrong >= 1 and session.status == CcsStatus.STABLE:
            return CcsStatus.WORSENING
        if session.status == CcsStatus.STABLE and elapsed > 180:
            if not any(a.is_correct for a in session.actions):
                return CcsStatus.WORSENING
        return session.status

    def _check_diagnosis(self, case: CcsCase, session_actions: list[CcsSessionAction]) -> bool:
        for action in session_actions:
            if action.action_type == "diagnosis":
                expected_dx = case.expected_diagnosis.lower()
                submitted_dx = action.action_text.lower()
                if expected_dx in submitted_dx or submitted_dx in expected_dx:
                    return True
        return False

    async def complete_case(self, session_id: uuid.UUID, user_id: uuid.UUID) -> dict:
        session = await self.get_session(session_id)
        if not session or session.user_id != user_id:
            raise ValueError("Session not found")

        session.completed_at = datetime.now(timezone.utc)
        elapsed = int((session.completed_at - session.started_at).total_seconds())

        case = session.case
        breakdown = self._calculate_score(session=session, case=case, elapsed_seconds=elapsed)
        session.score = breakdown.final_score

        await self.db.flush()

        diagnosis_matched = self._check_diagnosis(case, session.actions)

        return {
            "session_id": session.id,
            "final_score": breakdown.final_score,
            "status": session.status.value,
            "total_actions": len(session.actions),
            "correct_actions": sum(1 for a in session.actions if a.is_correct),
            "incorrect_actions": sum(1 for a in session.actions if not a.is_correct),
            "time_taken_seconds": elapsed,
            "expected_diagnosis": case.expected_diagnosis,
            "diagnosis_matched": diagnosis_matched,
            "breakdown": breakdown.model_dump(),
        }

    def _calculate_score(self, session: CcsSession, case: CcsCase, elapsed_seconds: int) -> CcsScoreBreakdown:
        breakdown = CcsScoreBreakdown()

        correct_actions = [a for a in session.actions if a.is_correct]
        incorrect_actions = [a for a in session.actions if not a.is_correct]

        breakdown.incorrect_action_penalty = len(incorrect_actions) * 10
        breakdown.timely_action_bonus = len([
            a for a in correct_actions if a.time_elapsed_seconds < 120
        ]) * 5

        expected_action_types = {
            a["action"].lower() if isinstance(a, dict) else str(a).lower()
            for a in (case.expected_actions if isinstance(case.expected_actions, list) else [])
        }
        taken_correct = {a.action_text.lower() for a in correct_actions}
        critical_missed = {
            ea for ea in expected_action_types
            if not any(ea in ta for ta in taken_correct)
        }
        breakdown.missed_critical_action_penalty = len(critical_missed) * 20

        case_duration_secs = case.case_duration_minutes * 60
        if elapsed_seconds <= case_duration_secs:
            time_remaining = case_duration_secs - elapsed_seconds
            breakdown.time_bonus = int((time_remaining / case_duration_secs) * 20)

        if self._check_diagnosis(case, session.actions):
            breakdown.diagnosis_bonus = 50

        breakdown.final_score = max(
            0,
            breakdown.base_score
            - breakdown.incorrect_action_penalty
            - breakdown.missed_critical_action_penalty
            + breakdown.timely_action_bonus
            + breakdown.time_bonus
            + breakdown.diagnosis_bonus,
        )
        return breakdown

    async def get_score(self, session_id: uuid.UUID, user_id: uuid.UUID) -> dict:
        session = await self.get_session(session_id)
        if not session or session.user_id != user_id:
            raise ValueError("Session not found")
        return {
            "session_id": session.id,
            "score": session.score,
            "status": session.status.value,
            "completed": session.completed_at is not None,
        }
