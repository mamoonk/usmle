# USMLE Prep Platform — Master Plan (Revised v2)

> **What changed in this revision:** Corrected three stale facts that broke existing features (Step 1 is pass/fail; the test interface is the NBME driver, redesigned in 2026; Step 2 CK passing standard rose to 218). Reworked the value proposition and roadmap around Step 2 CK as the high-stakes scored exam. Added the sections most product plans in this space are missing: realistic content economics, a competitive wedge, an AI quality/eval layer, and a go-to-market plan.
>
> **Verify before locking specs:** Exam structure and standards change. Confirm current details against the official USMLE Bulletin of Information and usmle.org before finalizing any simulator or benchmark logic.

---

## Phase 0: Reality Check (read this first)

Three facts that must propagate through every feature:

1. **Step 1 is pass/fail** (for exams on/after Jan 26, 2022). There is no 3-digit Step 1 score for students to chase. The scored, high-stakes exam is now **Step 2 CK** — that is where residency-relevant numbers, score prediction, and peer comparison belong.
2. **The test interface is the NBME test-delivery software**, not Pearson VUE, and it was **redesigned in 2026**: shorter 30-minute blocks, more of them, plus a settings menu, per-image contrast adjustment, and improved keyboard navigation. Rollout: Step 3 on Mar 10, 2026; Step 2 CK on May 7, 2026; Step 1 on May 14, 2026.
3. **Benchmarks must pull current standards.** Step 2 CK's passing standard rose to **218 on July 1, 2025**. Hardcoding old thresholds will mislead users.

---

## Phase 1: Product Vision & Scope

### Target Audience
- **2nd-year med students** — USMLE Step 1 (basic sciences), now a **pass/fail** gateway to clinical rotations.
- **3rd/4th-year students** — Step 2 CK (clinical knowledge), the **primary scored exam** programs use to screen applicants. This is the commercial center of gravity.
- **Graduates / residents** — Step 3 (two-day exam: FIP day 1, ACM day 2 with CCS).
- **IMGs** — additional need for U.S. system-based care context, clinical guidelines, and structural-gap support (IMGs sit further from the passing line and benefit most from adaptive remediation).

### Core Value Proposition (revised)
Rather than "replace 5 subscriptions" — a positioning that asks students to abandon tools they already trust — the wedge is a **best-in-class Step 2 CK scored-prep experience plus an adaptive layer** (AI tutor + dynamic scheduling + auto-generated review) that compounds with use. The differentiator is not breadth of content; it is the **adaptive engine and the data flywheel** that make predictions and remediation sharper the more the platform is used.

> **Strategic note:** Being adequate at five things loses to best-in-class point tools. Pick a wedge, win it, then expand. Two viable wedges: (a) *the* Step 2 CK QBank, or (b) the AI tutoring + scheduling + spaced-repetition layer that sits on top of resources students already own (with Anki export/interop instead of trying to displace AnKing).

---

## Phase 2: Core Feature Modules

### 1. Courseware (High-Yield Reference Library)
- **Systems × disciplines:** organized by organ system and integrated across Pathology, Pharmacology, Microbiology, Immunology, and Behavioral Sciences.
- **Rapid-review format:** bullets, bolded keywords, summary tables.
- **Visual medicine:** illustrations, histology, radiology (X-ray/CT/MRI), gross pathology — with the same **contrast-adjustment** affordance students now see on the real exam.
- **Step 3 specifics:** CCS guidance, biostatistics formulas, ethics/communication scenarios.

### 2. Q-Bank (Test Prep & Practice)
- **Question types:** single-best-answer, "next best step," abstract/research-based.
- **Structured explanations:** why right is right; why each distractor is wrong; one-sentence **Educational Objective**; high-yield **Major Takeaway**.
- **Modes:** Tutor vs. Timed; custom tests by system, discipline, difficulty, or unanswered/incorrect-only.
- **Practice block length matches the 2026 exam:** default timed blocks of **20 questions / 30 minutes** so pacing rehearsal transfers to test day.

### 3. Practice Exams & Simulation
- **Interface clone = NBME test-delivery software (2026 design),** including highlight, strike-through, lab-value reference, on-screen calculator, settings menu, and **per-image contrast adjustment**. Provide an **old-vs-new interface toggle** for students testing across the transition window.
- **Full-length mocks matching current structure:**
  - Step 1: **14 blocks × 20 questions, 30 min each**, ~8-hour day.
  - Step 2 CK: **16 blocks × ~18–20 questions, 30 min each**, ~9-hour day.
- **Accommodation-aware timing:** configurable per-block time/breaks so students with approved extra time can rehearse their actual exam conditions.
- **Step 3 CCS simulator:** interactive patient cases (diagnosis, orders, timing) mimicking the **Primum** software, reflecting Step 3's two-day structure.
- **Readiness predictor (reframed):** for **Step 1, output probability of passing** (CBSSA-style), not a 3-digit score. For **Step 2 CK and Step 3, output a predicted scaled score** with a confidence interval — and **validate predictions against real reported outcomes** before making any claim. An unvalidated predictor is a credibility and liability risk.

### 4. Tools & Memory Retention
- **Spaced repetition with a modern scheduler (FSRS), not legacy SM-2.** Include **Anki export/import** rather than trying to replace AnKing.
- **Weakness Tracker:** auto-convert missed Q-Bank items into review cards — the headline differentiator; lead with it.
- **Visual mnemonics / sketch tools** for pathways (e.g., glycogen storage diseases, urea cycle).
- **Pomodoro focus timer** with break reminders.

### 5. Techniques & Strategy
- **Vignette dissection:** identifying the "pivot" phrase in the stem.
- **"Next best step" framework:** Stabilize → Diagnose → Treat.
- **Biostatistics mastery:** PPV/NPV, odds ratios, confidence intervals, study-design evaluation.
- **Mental & physical prep:** sleep, nutrition, test-day anxiety — plus **endurance pacing for the new 30-minute-block rhythm**, which is a real, underrated adjustment.

---

## Phase 3: AI & Personalization

- **Dynamic Study Schedule (DSS):** test date + weak areas + weekly hours → daily plan that **auto-adjusts** when the user falls behind.
- **AI Tutor (RAG) with a real quality layer:** RAG reduces but does not eliminate hallucination, and wrong medical content carries real downside. Required around it:
  - **Per-answer citations** back to verified internal content.
  - **Human-in-the-loop review** of AI explanations before they reach students.
  - **Flag/feedback loop** and confidence signaling.
  - **Explicit framing** that outputs are a study aid, not medical or clinical advice; guardrails to prevent drift into advice when a question reads like a real patient scenario.
  - **Ongoing eval set** measuring accuracy against expert-graded answers; treat regressions as release blockers.
- **Comparative analytics (Step 2 CK / Step 3 only):** compare against peers targeting the same score. For Step 1, compare pass-readiness, not scores.

---

## Phase 4: Technology Stack

- **Frontend:** React / Next.js; **mobile is core, not an afterthought** — ship a real mobile experience (PWA or native) early, since questions and flashcards are consumed on phones daily.
- **Backend:** Python (FastAPI/Django) recommended for the data/AI ecosystem; Node.js acceptable.
- **Database:** PostgreSQL (users, structured Q-bank) + Redis (caching, fast card retrieval). A dedicated analytics store/warehouse for the predictor and adaptive engine.
- **Cloud:** AWS or GCP, sized for peak study seasons.
- **AI:** Anthropic Claude or OpenAI behind the **RAG + eval** architecture above. Keep a model-agnostic abstraction so you can swap providers.

---

## Phase 5: Content Strategy (the make-or-break section)

> **This is the line item that kills QBank startups.** UWorld/Amboss libraries — thousands of dual-reviewed questions refined over years — *are* the moat. Underbudget here and the product fails regardless of how good the software is.

- **Authoring team:** current U.S. residents and attendings.
- **Dual-layer review:** every item passes a medical editor **and** a recent test-taker for NBME-style wording and feel.
- **Realistic economics:** model content as the **largest budget line**. Each UWorld-grade vignette (full distractor rationales + objective + takeaway) is hours of expert time. "500 questions in 2 months" is not realistic for that quality bar.
- **MVP scope (revised):** a smaller set of **genuinely excellent** questions concentrated in one or two high-yield systems, deep enough to prove quality — not a thin spread across everything. Treat "thousands of validated questions" as a **multi-year program**.
- **CMS for continuous updates:** push instant changes when guidelines move (e.g., new ADA diabetes or AHA CPR guidance) or when exam structure/standards change.
- **Content security:** watermarking, anti-scraping, and account-sharing prevention — paid QBank content is a constant theft target.

---

## Phase 6: Monetization & Business Model

- **Freemium:** Free = study planner, a sample question set, open courseware, **and a free pass-probability self-assessment** (top-of-funnel hook). Pro = full Q-bank, mocks, AI tutor, advanced analytics.
- **Step-specific tiers:** buy Step 1 only, Step 2 CK only, or an "Ultimate Match Bundle." Given the market, **price and market Step 2 CK as the flagship.**
- **Institutional licenses:** bulk sales to Caribbean/international schools and residency programs (also opens FERPA obligations — see Phase 8).
- **Subscription compliance:** PCI-DSS via Stripe; clear **auto-renewal disclosures** (California's law is the strict benchmark); transparent refund policy. Account for **seasonal cohorts and churn** in unit economics.

---

## Phase 7: Go-to-Market (new — the plan had none)

- **Distribution reality:** this market is won on Reddit/SDN word-of-mouth, school reps, and free-tier virality (how Sketchy and AnKing grew) — not ads alone.
- **Top of funnel:** a free, genuinely useful tool (the pass-probability assessment, or a free high-yield flashcard deck) that students share.
- **Student ambassador program:** paid/perk'd reps at target schools.
- **Institutional pilots:** free cohort access in exchange for outcome data and case studies, feeding the predictor's validation.
- **Track CAC vs. LTV** from day one; med-student LTV is high (multi-step, multi-month) but acquisition is trust-gated.

---

## Phase 8: 12-Month Roadmap (rebalanced)

> Rebalanced toward Step 2 CK (the scored exam) and toward earlier mobile + AI-QA. The original 10-month scope was aggressive for the content volume implied; 12 months is more honest, and content remains an ongoing program beyond it.

- **Months 1–2 (MVP foundation):** auth, dashboard, Q-bank infrastructure, mobile shell. Begin a **focused, high-quality** question set in 1–2 high-yield systems (quality over count).
- **Months 3–4 (interface & explanations):** build the **2026 NBME-style** test interface (20-question/30-min blocks, contrast tool, old/new toggle); structured explanations; core courseware.
- **Months 5–6 (analytics & AI):** weakness tracking, **pass-probability** engine, RAG tutor **with eval/QA layer**, dynamic study schedule.
- **Months 7–8 (Step 2 CK push):** prioritize Step 2 CK content and scored-prediction analytics (validate against outcomes); FSRS spaced repetition with auto-card generation; deepen mobile.
- **Month 9 (Step 1 completion):** round out Step 1 for pass-readiness; full-length mocks in current block structure.
- **Month 10 (beta):** closed cohort (~100 students) for question quality, AI accuracy, UX, and **predictor validation**.
- **Months 11–12 (launch + Step 3):** Step 1 and Step 2 CK live; begin Step 3 CCS (Primum) simulator, reflecting the two-day structure.

---

## Phase 9: Legal, Compliance & Accessibility

- **Copyright/trademark:** USMLE® is copyrighted by NBME/FSMB; never use real past items, all vignettes originally authored. Use nominative phrasing ("Prep for the USMLE®"). Add a clear **non-affiliation disclaimer**: *not affiliated with or endorsed by the NBME or FSMB.*
- **Accessibility:** target **WCAG 2.1/2.2 AA** (the concrete standard behind "ADA compliance") — screen-reader support, high-contrast modes, keyboard-only navigation. Add **Section 508** if selling to public institutions. Tie this to product: support **accommodation-aware exam timing** so students with approved extra time can rehearse real conditions.
- **Data privacy:** comply with CCPA/GDPR; encrypt student data and performance metrics. **HIPAA generally does not apply** (no PHI, not a covered entity) — correct as originally noted. **FERPA applies only if** you operate as a "school official" under an institutional contract.
- **AI terms:** make explicit that AI outputs are study aids, may be inaccurate, and are not medical or clinical advice.
- **Payments:** PCI-DSS (via processor), auto-renewal disclosure law compliance.

---

## Summary of changes from the original plan

| Area | Original | Revised |
|---|---|---|
| Step 1 scoring | 3-digit score predictor & peer comparison | Pass/fail → probability-of-passing; scored analytics moved to Step 2 CK |
| Test interface | "Pearson VUE clone," 7-block/8-hr | NBME 2026 driver; 14×20-question/30-min (Step 1), 16 blocks (Step 2 CK); contrast tool; old/new toggle |
| Benchmarks | unspecified | Pull current standards (e.g., Step 2 CK passing standard 218 as of Jul 1, 2025) |
| Positioning | "replace 5 subscriptions" | Win a wedge (Step 2 CK or the adaptive layer); Anki interop, not replacement |
| Content | 500 Qs in 2 months | Largest budget line; quality-first MVP; thousands of Qs = multi-year program |
| AI | "uses RAG" | RAG + citations + human review + eval set + advice guardrails |
| Mobile | month-7 "responsive" | core from MVP |
| GTM | absent | free-tier virality, ambassadors, institutional pilots, CAC/LTV |
| SRS | "Anki-like" (SM-2 implied) | FSRS scheduler + Anki export |
| Timeline | 10 months | 12 months, rebalanced toward Step 2 CK + content reality |
