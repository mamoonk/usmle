"""Seed the database with sample questions for development."""

import asyncio
import uuid
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.database import Base
from app.models.question import (
    Question, QuestionOption, QuestionExplanation,
    QuestionDifficulty, QuestionSystem, QuestionDiscipline, QuestionExam,
)
from app.models.user import User, UserRole
from app.core.security import hash_password
from app.core.config import settings


SAMPLE_QUESTIONS = [
    {
        "stem": "A 65-year-old man with a 40-pack-year smoking history presents with a 3-month history of cough and weight loss. Chest X-ray shows a 4 cm hilar mass. Biopsy reveals small cell carcinoma. Which paraneoplastic syndrome is most commonly associated with this malignancy?",
        "system": QuestionSystem.PULMONOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": "C",
        "options": [
            {"label": "A", "text": "Hypercalcemia", "order": 1},
            {"label": "B", "text": "Cushing syndrome", "order": 2},
            {"label": "C", "text": "SIADH", "order": 3},
            {"label": "D", "text": "Lambert-Eaton syndrome", "order": 4},
            {"label": "E", "text": "Peripheral neuropathy", "order": 5},
        ],
        "explanation": {
            "correct_rationale": "Small cell lung carcinoma (SCLC) is most commonly associated with SIADH (syndrome of inappropriate antidiuretic hormone) among paraneoplastic syndromes. SCLC cells can produce ectopic ADH, leading to hyponatremia. Lambert-Eaton syndrome is also associated with SCLC but is less common than SIADH.",
            "distractors_rationale": {
                "A": "Hypercalcemia is more commonly associated with squamous cell carcinoma of the lung due to PTHrP secretion.",
                "B": "Cushing syndrome (ectopic ACTH) can occur with SCLC but is less common than SIADH.",
                "D": "Lambert-Eaton myasthenic syndrome is associated with SCLC but is less common than SIADH.",
                "E": "Peripheral neuropathy can occur as a paraneoplastic effect but is not the most common association."
            },
            "educational_objective": "Identify the most common paraneoplastic syndrome associated with small cell lung carcinoma.",
            "major_takeaway": "SCLC → SIADH (most common), then Lambert-Eaton and Cushing. Squamous cell → Hypercalcemia (PTHrP).",
        }
    },
    {
        "stem": "A 72-year-old woman with a history of hypertension and type 2 diabetes presents with acute-onset chest pain that radiates to her back. BP is 190/110 mmHg in the right arm and 140/85 mmHg in the left arm. Chest X-ray shows a widened mediastinum. What is the next best step in management?",
        "system": QuestionSystem.CARDIOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": "D",
        "options": [
            {"label": "A", "text": "Start thrombolytics", "order": 1},
            {"label": "B", "text": "Obtain serial troponins and observe", "order": 2},
            {"label": "C", "text": "Start labetalol and order a CT angiogram", "order": 3},
            {"label": "D", "text": "Start IV nitroprusside and order a CT angiogram", "order": 4},
            {"label": "E", "text": "Start heparin and transfer for cardiac catheterization", "order": 5},
        ],
        "explanation": {
            "correct_rationale": "This presentation is classic for aortic dissection: tearing chest pain radiating to the back, pulse differential, hypertension, and widened mediastinum. The immediate management is blood pressure control with IV nitroprusside (or esmolol) to reduce shear stress, followed by imaging (CT angiogram) for definitive diagnosis. Beta-blockers should be given BEFORE vasodilators to prevent reflex tachycardia.",
            "distractors_rationale": {
                "A": "Thrombolytics are contraindicated in aortic dissection as they would worsen bleeding.",
                "B": "Observation without imaging is inappropriate given the high suspicion for dissection.",
                "C": "Labetalol alone does not provide sufficient BP control in acute dissection; nitroprusside is preferred. Also, the order matters: beta-blockade first, then vasodilator.",
                "E": "Heparin and catheterization are for ACS, not dissection. Anticoagulation would be harmful."
            },
            "educational_objective": "Recognize the presentation of aortic dissection and initiate appropriate emergency management.",
            "major_takeaway": "Aortic dissection: BP control with beta-blocker FIRST, then nitroprusside. CT angiogram for diagnosis. NO anticoagulation/thrombolytics.",
        }
    },
    {
        "stem": "A 28-year-old woman presents with fatigue, weight gain, cold intolerance, and constipation. On exam, she has dry skin, delayed deep tendon reflexes, and a palpable, nontender thyroid. Laboratory studies show elevated TSH and low free T4. Which of the following is the most likely cause?",
        "system": QuestionSystem.ENDOCRINOLOGY,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": "B",
        "options": [
            {"label": "A", "text": "Graves disease", "order": 1},
            {"label": "B", "text": "Hashimoto thyroiditis", "order": 2},
            {"label": "C", "text": "De Quervain thyroiditis", "order": 3},
            {"label": "D", "text": "Postpartum thyroiditis", "order": 4},
            {"label": "E", "text": "Iodine deficiency", "order": 5},
        ],
        "explanation": {
            "correct_rationale": "Hashimoto thyroiditis is an autoimmune disorder causing chronic lymphocytic infiltration of the thyroid, leading to primary hypothyroidism. It is the most common cause of hypothyroidism in iodine-sufficient regions. Presentation includes fatigue, weight gain, cold intolerance, constipation, dry skin, delayed reflexes, and elevated TSH with low free T4.",
            "distractors_rationale": {
                "A": "Graves disease causes hyperthyroidism (low TSH, high T4).",
                "C": "De Quervain (subacute) thyroiditis causes transient hyperthyroidism followed by hypothyroidism, with a painful, tender thyroid.",
                "D": "Postpartum thyroiditis typically occurs within 6 months of delivery and has a biphasic course.",
                "E": "Iodine deficiency is rare in the US due to iodized salt."
            },
            "educational_objective": "Differentiate causes of hypothyroidism based on clinical presentation and laboratory findings.",
            "major_takeaway": "Primary hypothyroidism + palpable goiter = Hashimoto thyroiditis until proven otherwise. Anti-TPO antibodies confirm the diagnosis.",
        }
    },
]


async def seed():
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    async_session_maker = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_maker() as session:
        existing_q = await session.execute(
            __import__("sqlalchemy").select(Question).limit(1)
        )
        if existing_q.scalar_one_or_none():
            print("Questions already exist, skipping seed.")
            return

        admin = User(
            id=uuid.uuid4(),
            email="admin@usmleprep.com",
            password_hash=hash_password("admin123"),
            name="Admin User",
            role=UserRole.ADMIN,
            is_verified=True,
        )
        session.add(admin)

        for q_data in SAMPLE_QUESTIONS:
            correct_option = next(o for o in q_data["options"] if o["label"] == q_data["correct_label"])

            question = Question(
                id=uuid.uuid4(),
                stem=q_data["stem"],
                system=q_data["system"],
                discipline=q_data["discipline"],
                exam=q_data["exam"],
                difficulty=q_data["difficulty"],
                correct_option_id=uuid.uuid4(),
                tags={"source": "seed"},
            )

            options = []
            for opt_data in q_data["options"]:
                opt_id = uuid.uuid4()
                if opt_data["label"] == q_data["correct_label"]:
                    question.correct_option_id = opt_id
                options.append(QuestionOption(
                    id=opt_id,
                    question_id=question.id,
                    label=opt_data["label"],
                    text=opt_data["text"],
                    order=opt_data["order"],
                ))

            explanation = QuestionExplanation(
                id=uuid.uuid4(),
                question_id=question.id,
                correct_rationale=q_data["explanation"]["correct_rationale"],
                distractors_rationale=q_data["explanation"]["distractors_rationale"],
                educational_objective=q_data["explanation"]["educational_objective"],
                major_takeaway=q_data["explanation"]["major_takeaway"],
            )

            session.add(question)
            for opt in options:
                session.add(opt)
            session.add(explanation)

        await session.commit()
        print(f"Seeded {len(SAMPLE_QUESTIONS)} questions and 1 admin user.")
        print("Admin login: admin@usmleprep.com / admin123")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
