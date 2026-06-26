import uuid
from datetime import datetime, timezone, timedelta

import anthropic
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.config import settings
from app.models.question import Question, QuestionExplanation, UserQuestionAttempt
from app.models.ai_tutor import AiInteraction, AiEvalResult


_SYSTEM_PROMPT = """You are a USMLE study tutor helping medical students prepare for Step 1, Step 2 CK, and Step 3 licensing exams.

CRITICAL RULES:
- Answer ONLY based on the verified content in the [CONTEXT] section — never add facts not present there
- If the context is insufficient, say so explicitly rather than guessing or hallucinating
- You are a STUDY AID only — never provide medical or clinical advice for real patient care decisions
- If a user's question resembles a real patient scenario, remind them you are a study tool only and they should consult a licensed physician
- Always cite the specific source concept or question when drawing on the provided context

Teaching approach:
- Explain the "why" — mechanisms, pathophysiology, and high-yield patterns that matter for USMLE
- Connect concepts to common question stem patterns and why distractors are wrong
- Be organized and appropriately concise
- Highlight what makes this concept high-yield for exam day"""


class AiTutorService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self._client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def _call_claude(self, user_message: str, max_tokens: int = 1024) -> tuple[str, bool]:
        """
        Call Claude and return (text, success). Returns a fallback message on error.
        """
        try:
            response = await self._client.messages.create(
                model="claude-opus-4-8",
                max_tokens=max_tokens,
                thinking={"type": "adaptive"},
                system=_SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_message}],
            )
            text = next((b.text for b in response.content if b.type == "text"), "")
            return text, True
        except anthropic.APIError as exc:
            return (
                f"I'm unable to answer right now (API error: {exc.status_code}). Please try again.",
                False,
            )

    async def explain_question(
        self, question_id: uuid.UUID, user_id: uuid.UUID, user_answer: str | None = None
    ) -> dict:
        result = await self.db.execute(
            select(Question)
            .options(
                joinedload(Question.options),
                joinedload(Question.explanation),
            )
            .where(Question.id == question_id)
        )
        question = result.unique().scalar_one_or_none()
        if not question:
            raise ValueError("Question not found")

        correct_option = next(
            (o for o in question.options if o.id == question.correct_option_id), None
        )
        correct_answer = correct_option.text if correct_option else "Unknown"

        explanation = question.explanation
        if not explanation:
            return {
                "question_id": str(question_id),
                "stem": question.stem,
                "correct_answer": correct_answer,
                "correct_rationale": "No detailed explanation available.",
                "distractors_rationale": {},
                "educational_objective": "",
                "major_takeaway": "",
                "references": None,
                "confidence": "low",
            }

        selected_label = None
        selected_text = None
        is_correct = None
        if user_answer:
            selected = next(
                (o for o in question.options if str(o.id) == user_answer), None
            )
            if selected:
                selected_label = selected.label
                selected_text = selected.text
                is_correct = selected.id == question.correct_option_id

        distractors = explanation.distractors_rationale
        distractor_analysis = {}
        for opt in question.options:
            label = opt.label
            distractor_analysis[label] = {
                "text": opt.text,
                "is_correct": opt.id == question.correct_option_id,
                "rationale": distractors.get(label, ""),
            }

        interaction = AiInteraction(
            user_id=user_id,
            interaction_type="explain",
            question_id=question_id,
            query=user_answer,
            response=f"Explanation for question: {question.stem}",
            citations=[{"question_id": str(question_id), "source": "question_explanation"}],
            confidence="high",
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(interaction)

        return {
            "question_id": str(question_id),
            "stem": question.stem,
            "correct_answer": correct_answer,
            "correct_rationale": explanation.correct_rationale,
            "distractors_rationale": distractor_analysis,
            "educational_objective": explanation.educational_objective,
            "major_takeaway": explanation.major_takeaway,
            "references": explanation.references,
            "confidence": "high",
            "selected_label": selected_label,
            "selected_text": selected_text,
            "was_correct": is_correct,
        }

    async def answer_query(
        self,
        user_id: uuid.UUID,
        query: str,
        context_question_ids: list[uuid.UUID] | None = None,
    ) -> dict:
        # --- Retrieve context from DB ---
        citations: list[dict] = []
        context_parts: list[str] = []

        if context_question_ids:
            result = await self.db.execute(
                select(Question)
                .options(joinedload(Question.explanation), joinedload(Question.options))
                .where(Question.id.in_(context_question_ids))
            )
            questions = result.unique().scalars().all()
        else:
            # Keyword-based retrieval for free-form queries
            keywords = [w for w in query.lower().split() if len(w) > 3]
            result = await self.db.execute(
                select(Question)
                .options(joinedload(Question.explanation), joinedload(Question.options))
                .limit(10)
            )
            all_qs = result.unique().scalars().all()
            scored = sorted(
                all_qs,
                key=lambda q: sum(1 for kw in keywords if kw in q.stem.lower()),
                reverse=True,
            )
            questions = [q for q in scored if any(kw in q.stem.lower() for kw in keywords)][:5]

        for q in questions:
            if not q.explanation:
                continue
            context_parts.append(
                f"---\n"
                f"Question: {q.stem}\n"
                f"Correct Answer: {next((o.text for o in q.options if o.id == q.correct_option_id), 'N/A')}\n"
                f"Rationale: {q.explanation.correct_rationale}\n"
                f"Educational Objective: {q.explanation.educational_objective}\n"
                f"High-Yield Takeaway: {q.explanation.major_takeaway}"
            )
            citations.append({
                "question_id": str(q.id),
                "question_stem": q.stem[:150],
                "source": "question_explanation",
            })

        # --- Build Claude prompt ---
        if context_parts:
            context_block = "\n\n".join(context_parts)
            user_message = (
                f"[CONTEXT]\n{context_block}\n\n"
                f"[STUDENT QUESTION]\n{query}"
            )
            confidence = "high"
        else:
            user_message = (
                f"[CONTEXT]\nNo verified content found for this topic yet.\n\n"
                f"[STUDENT QUESTION]\n{query}"
            )
            confidence = "low"

        full_response, success = await self._call_claude(user_message, max_tokens=1024)
        if not success:
            confidence = "low"
            citations = []

        # --- Persist interaction ---
        interaction = AiInteraction(
            user_id=user_id,
            interaction_type="query",
            query=query,
            response=full_response,
            citations=citations,
            confidence=confidence,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(interaction)
        await self.db.flush()

        return {
            "response": full_response,
            "citations": citations,
            "confidence": confidence,
            "interaction_id": str(interaction.id),
        }

    async def generate_summary(
        self, user_id: uuid.UUID, topic: str, system: str | None = None
    ) -> dict:
        # --- Retrieve relevant questions ---
        query = select(Question).options(joinedload(Question.explanation))
        if system:
            from app.models.question import QuestionSystem
            try:
                system_enum = QuestionSystem(system)
                query = query.where(Question.system == system_enum)
            except ValueError:
                query = query.where(Question.tags.contains(topic))
        else:
            query = query.where(Question.tags.contains(topic))
        query = query.limit(20)

        result = await self.db.execute(query)
        questions = result.unique().scalars().all()

        if not questions:
            fallback = select(Question).options(joinedload(Question.explanation)).limit(10)
            result = await self.db.execute(fallback)
            questions = result.unique().scalars().all()

        # --- Build context ---
        context_parts: list[str] = []
        for q in questions:
            if not q.explanation:
                continue
            context_parts.append(
                f"- Q: {q.stem[:200]}\n"
                f"  Takeaway: {q.explanation.major_takeaway}\n"
                f"  Objective: {q.explanation.educational_objective}"
            )

        if context_parts:
            context_block = "\n".join(context_parts)
            user_message = (
                f"[CONTEXT]\nThe following questions and takeaways are from the USMLE question bank "
                f"for the topic '{topic}'" + (f" (system: {system})" if system else "") + ":\n\n"
                f"{context_block}\n\n"
                f"[TASK]\nGenerate a concise high-yield USMLE study summary for '{topic}'. "
                f"Structure your response as:\n"
                f"1. A 2-3 sentence overview of the topic\n"
                f"2. 4-6 bullet-point high-yield facts drawn directly from the context above\n"
                f"3. One sentence on the most common USMLE question pattern for this topic\n"
                f"Base everything strictly on the context provided."
            )
            confidence = "high" if len(questions) >= 5 else "medium"
        else:
            user_message = (
                f"[CONTEXT]\nNo verified content found for '{topic}'.\n\n"
                f"[TASK]\nExplain that you don't have enough verified content for this topic yet "
                f"and suggest the student review their Q-Bank for related questions."
            )
            confidence = "low"

        summary_text, success = await self._call_claude(user_message, max_tokens=1500)
        if not success:
            confidence = "low"

        # Extract bullet-point key_points from the response for backward compat
        key_points = [
            line.lstrip("•-* ").strip()
            for line in summary_text.splitlines()
            if line.strip().startswith(("•", "-", "*", "2.", "3.", "4.", "5.", "6.", "7."))
        ][:6]

        interaction = AiInteraction(
            user_id=user_id,
            interaction_type="summarize",
            query=f"Summarize {topic}",
            response=summary_text,
            citations=[],
            confidence=confidence,
            created_at=datetime.now(timezone.utc),
        )
        self.db.add(interaction)

        return {
            "topic": topic,
            "summary": summary_text,
            "key_points": key_points,
            "confidence": confidence,
        }

    async def flag_response(
        self, response_id: str, user_id: uuid.UUID, issue_type: str
    ) -> dict:
        result = await self.db.execute(
            select(AiInteraction).where(
                AiInteraction.id == uuid.UUID(response_id),
                AiInteraction.user_id == user_id,
            )
        )
        interaction = result.scalar_one_or_none()
        if not interaction:
            raise ValueError("Interaction not found")

        interaction.flagged = True
        interaction.flag_type = issue_type
        interaction.review_status = "pending"

        return {"detail": "Response flagged for review. Thank you for your feedback."}

    async def get_flagged_queue(self, limit: int = 50) -> list[dict]:
        """Get flagged interactions awaiting expert review."""
        result = await self.db.execute(
            select(AiInteraction)
            .where(
                AiInteraction.flagged == True,
                AiInteraction.reviewed == False,
            )
            .order_by(AiInteraction.created_at)
            .limit(limit)
        )
        interactions = result.scalars().all()
        
        return [
            {
                "id": str(i.id),
                "user_id": str(i.user_id),
                "interaction_type": i.interaction_type,
                "query": i.query[:200] if i.query else None,
                "response": i.response[:500] if i.response else None,
                "flag_type": i.flag_type,
                "confidence": i.confidence,
                "citations": i.citations,
                "created_at": i.created_at.isoformat(),
            }
            for i in interactions
        ]

    async def review_interaction(
        self, interaction_id: str, reviewer_id: uuid.UUID, 
        status: str, notes: str | None = None
    ) -> dict:
        """Expert review of a flagged AI interaction."""
        if status not in ["approved", "corrected", "rejected"]:
            raise ValueError("Invalid review status")
            
        result = await self.db.execute(
            select(AiInteraction).where(
                AiInteraction.id == uuid.UUID(interaction_id),
            )
        )
        interaction = result.scalar_one_or_none()
        if not interaction:
            raise ValueError("Interaction not found")

        interaction.reviewed = True
        interaction.reviewer_id = reviewer_id
        interaction.review_status = status
        interaction.review_notes = notes

        return {"detail": f"Interaction reviewed and marked as {status}"}

    async def get_eval_metrics(self) -> dict:
        result = await self.db.execute(
            select(
                func.count(AiEvalResult.id),
                func.avg(AiEvalResult.accuracy_score),
            )
        )
        row = result.one()
        total = row[0] or 0
        avg_accuracy = round((row[1] or 0.0) * 100, 1)

        questions_result = await self.db.execute(
            select(AiEvalResult).order_by(desc(AiEvalResult.created_at)).limit(50)
        )
        eval_rows = questions_result.scalars().all()

        return {
            "total_evaluations": total,
            "average_accuracy": avg_accuracy,
            "by_question": [
                {
                    "id": str(e.id),
                    "question_id": str(e.question_id),
                    "accuracy_score": round(e.accuracy_score * 100, 1),
                    "created_at": e.created_at.isoformat(),
                }
                for e in eval_rows
            ],
        }

    async def get_interaction_history(
        self, user_id: uuid.UUID, limit: int = 20
    ) -> list[dict]:
        result = await self.db.execute(
            select(AiInteraction)
            .where(AiInteraction.user_id == user_id)
            .order_by(desc(AiInteraction.created_at))
            .limit(limit)
        )
        interactions = result.scalars().all()

        return [
            {
                "id": str(i.id),
                "interaction_type": i.interaction_type,
                "query": i.query,
                "response": i.response[:500] if i.response else None,
                "confidence": i.confidence,
                "user_rating": i.user_rating,
                "created_at": i.created_at,
            }
            for i in interactions
        ]
