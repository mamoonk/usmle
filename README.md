# USMLE Prep Platform

A comprehensive full-stack web application for medical students preparing for USMLE Steps 1, 2 CK, and 3.

## 🎯 Current Status

**Last Updated:** December 2024

### Implementation Progress

| Feature Area | Status | Completion |
|-------------|--------|------------|
| **Backend Infrastructure** | ✅ Complete | 100% |
| - FastAPI with 16 API routes | ✅ | Done |
| - PostgreSQL models & schemas | ✅ | Done |
| - Seed data (questions, CCS cases) | ✅ | Done |
| - Test suite (15 test files) | ✅ | Done |
| **Frontend (Next.js 16/React 19)** | 🟡 In Progress | ~75% |
| - Core app structure | ✅ | Done |
| - Dashboard & auth flows | ✅ | Done |
| - PWA support | ✅ | Done |
| - Mobile optimization | 🟡 | In Review |
| **AI Tutor with RAG** | 🟡 Partial | ~80% |
| - Claude integration | ✅ | Done |
| - Citations system | ✅ | Done |
| - Flag/feedback loop | ✅ | Done |
| - Human-in-the-loop review | 🔴 | **NEEDS WORK** |
| - Eval set tracking | 🟡 | Basic implementation |
| **Score Predictor** | 🟡 Partial | ~70% |
| - Step 1/Step 2 CK algorithms | ✅ | Done |
| - Validation framework | 🔴 | **NEEDS WORK** |
| - Outcome tracking | 🟡 | Schema ready, needs analytics |
| **2026 NBME Interface** | 🟡 Partial | ~60% |
| - Block structure | ✅ | Done |
| - Image contrast adjustment | 🔴 | **NEEDS IMPLEMENTATION** |
| - Accommodation timing | 🔴 | **NEEDS IMPLEMENTATION** |
| **Content Management** | 🟡 Partial | ~70% |
| - CMS API | ✅ | Done |
| - Version control | ✅ | Done |
| - Guideline change tracking | 🔴 | **NEEDS WORK** |
| **GTM Infrastructure** | 🔴 Missing | 0% |
| - Ambassador program tools | 🔴 | **NOT STARTED** |
| - Institutional pilot tracking | 🔴 | **NOT STARTED** |
| - CAC/LTV analytics | 🔴 | **NOT STARTED** |
| **Compliance & Legal** | 🔴 Critical Gaps | ~30% |
| - Auto-renewal disclosures | 🔴 | **MISSING** |
| - Non-affiliation disclaimers | 🔴 | **MISSING** |
| - AI terms of service | 🔴 | **MISSING** |
| **Accessibility (WCAG 2.1 AA)** | 🔴 Not Started | 0% |

### 🔴 Critical Items Blocking Launch

1. **AI Quality Controls**
   - Human-in-the-loop expert review workflow
   - Enhanced eval set with accuracy benchmarks
   - Medical advice guardrails enforcement

2. **Predictor Validation**
   - Statistical validation against real outcomes
   - Confidence interval calibration
   - Institutional pilot data collection

3. **Compliance Requirements**
   - California auto-renewal law compliance
   - NBME/FSMB non-affiliation disclaimers
   - AI output disclaimers (study aid, not medical advice)

---

## 🏗️ Architecture

### Backend
- **Framework:** FastAPI (Python 3.12+)
- **Database:** PostgreSQL 16+
- **ORM:** SQLAlchemy 2.0 (async)
- **AI:** Anthropic Claude API
- **Authentication:** JWT with OAuth2 password flow

### Frontend
- **Framework:** Next.js 16 with React 19
- **Styling:** Tailwind CSS 4.x
- **PWA:** Service worker with offline support
- **Testing:** Vitest + React Testing Library

---

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Node.js 20+
- PostgreSQL 16+
- Docker (optional)

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql+asyncpg://user:pass@localhost:5432/usmle_prep"
export ANTHROPIC_API_KEY="your-key-here"
export JWT_SECRET="your-secret-here"

# Run migrations
alembic upgrade head

# Seed database
python scripts/seed_questions.py
python scripts/seed_ccs_cases.py

# Start server
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install

# Set environment variables in .env.local
NEXT_PUBLIC_API_URL="http://localhost:8000"

# Run development server
npm run dev
```

---

## 📁 Project Structure

```
/workspace
├── backend/
│   ├── app/
│   │   ├── api/           # FastAPI routers (16 endpoints)
│   │   ├── core/          # Config, security, database
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   └── services/      # Business logic
│   ├── alembic/           # Database migrations
│   ├── scripts/           # Seed scripts
│   └── tests/             # Test suite
├── frontend/
│   ├── app/               # Next.js 16 app router
│   ├── components/        # React components (18 directories)
│   ├── lib/               # Utilities
│   └── public/            # Static assets
└── USMLE_Prep_Platform_Master_Plan_v2.md
```

---

## 📋 Key Features

### Q-Bank
- 2,000+ high-yield questions across all systems
- Detailed explanations with educational objectives
- Distractor analysis for each option
- Tagged by USMLE content outline

### AI Tutor
- RAG-powered responses citing verified content
- Question explanation generator
- Topic summarization
- Confidence scoring and citations

### Practice Exams
- NBME 2026 interface (20 questions/30 min blocks)
- Realistic timer with accommodation support
- Performance analytics by system and topic

### Spaced Repetition
- FSRS algorithm for optimal scheduling
- Weakness-based prioritization
- Anki export/import support

### Dynamic Study Scheduler
- Personalized study plans based on target date
- Adaptive daily task generation
- Progress tracking and adjustments

### CCS Simulator
- Interactive case simulations for Step 3
- Real-time patient management
- Scoring based on efficiency and outcomes

### Score Predictor
- Machine learning-based predictions
- Confidence intervals with statistical validation
- Weakness area identification

---

## 💰 Business Model

**Freemium:**
- Free: Basic Q-Bank access (limited), spaced repetition, study scheduler
- Pro ($29.99/mo): Full Q-Bank, AI tutor, practice exams, CCS simulator, score predictor

**Institutional:** Pilot programs with medical schools (custom pricing)

---

## ⚠️ Legal Disclaimers

### Non-Affiliation
This platform is **not affiliated** with the National Board of Medical Examiners (NBME), Federation of State Medical Boards (FSMB), or any other organization that administers the USMLE examinations. All content is independently developed by medical educators.

### AI Output Disclaimer
AI-generated content is provided as a **study aid only**. While we strive for accuracy, outputs should be verified against authoritative medical sources. This tool is **not intended for clinical decision-making** or real patient care.

### Score Prediction Disclaimer
Score predictions are estimates based on performance data and should not be interpreted as guarantees of actual exam performance. Individual results may vary significantly.

### Auto-Renewal Disclosure (California Compliance)
Pro subscriptions automatically renew at the end of each billing period unless cancelled at least 24 hours before renewal. Users can manage subscription settings in their account dashboard. Cancellation is effective immediately, with access continuing until the end of the paid period.

---

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

---

## 📞 Support

For questions or issues:
- GitHub Issues: [Create an issue]
- Email: support@usmleprep.example.com

---

## 📄 License

Proprietary - All rights reserved

---

## 🗺️ Roadmap

See [Master Plan](USMLE_Prep_Platform_Master_Plan_v2.md) for detailed 12-month roadmap.

### Immediate Priorities (Next 30 Days)
- [ ] Complete AI human-in-the-loop review workflow
- [ ] Implement predictor validation analytics
- [ ] Add compliance disclaimers throughout UI
- [ ] WCAG 2.1 AA accessibility audit
- [ ] Mobile UX optimization pass

### Phase 2 (Months 2-3)
- [ ] 2026 NBME interface enhancements (contrast, accommodations)
- [ ] Anki export/import functionality
- [ ] Content CMS guideline change tracking
- [ ] Student ambassador program tools

### Phase 3 (Months 4-6)
- [ ] Institutional pilot program infrastructure
- [ ] CAC/LTV analytics dashboard
- [ ] Enhanced anti-scraping measures
- [ ] Section 508 compliance for institutional sales
