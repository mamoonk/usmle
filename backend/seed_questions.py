"""Seed the database with 100+ high-quality USMLE-style vignettes."""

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
    # ========================================================================
    # Cardiology (7 questions)
    # ========================================================================
    {
        "stem": 'A 68-year-old man with hypertension and diabetes presents with acute onset of tearing chest pain radiating to the back. BP is 200/110 mmHg in the right arm and 150/90 mmHg in the left arm. CXR shows widened mediastinum. After initiating IV beta-blockade, which vasodilator should be added?',
        "system": QuestionSystem.CARDIOLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Hydralazine', "order": 1},
            {"label": 'B', "text": 'Nitroprusside', "order": 2},
            {"label": 'C', "text": 'Nitroglycerin', "order": 3},
            {"label": 'D', "text": 'Labetalol alone (no vasodilator needed)', "order": 4},
            {"label": 'E', "text": 'Enalaprilat', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'In acute aortic dissection, after achieving heart rate control with a beta-blocker (to reduce dP/dt), IV nitroprusside is the vasodilator of choice to reduce afterload. Beta-blockade must precede vasodilator administration to prevent reflex tachycardia, which could propagate the dissection.',
            "distractors_rationale": {
                'A': 'Hydralazine causes reflex tachycardia and is not first-line in acute dissection.',
                'C': 'Nitroglycerin is primarily a venodilator and may not provide sufficient afterload reduction.',
                'D': 'Labetalol alone may be insufficient for blood pressure control in acute dissection; a vasodilator is typically needed.',
                'E': 'Enalaprilat is an ACE inhibitor that can be used but is not the first-line vasodilator in acute dissection.',
            },
            "educational_objective": 'Select the appropriate vasodilator for management of acute aortic dissection after beta-blockade.',
            "major_takeaway": 'Aortic dissection: beta-blocker FIRST, then nitroprusside. NEVER give vasodilator alone due to reflex tachycardia risk.',
        }
    },
    {
        "stem": 'A 55-year-old man presents with substernal chest pressure radiating to the left arm associated with diaphoresis and nausea for 2 hours. ECG shows ST-segment elevation in leads V1-V4. Which coronary artery is most likely occluded?',
        "system": QuestionSystem.CARDIOLOGY,
        "discipline": QuestionDiscipline.ANATOMY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Right coronary artery', "order": 1},
            {"label": 'B', "text": 'Left circumflex artery', "order": 2},
            {"label": 'C', "text": 'Left anterior descending artery', "order": 3},
            {"label": 'D', "text": 'Posterior descending artery', "order": 4},
            {"label": 'E', "text": 'Left main coronary artery', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'ST-elevation in leads V1-V4 (anterior leads) indicates an anterior wall STEMI, which is most commonly caused by occlusion of the left anterior descending (LAD) artery. The LAD supplies the anterior wall of the left ventricle and the anterior interventricular septum.',
            "distractors_rationale": {
                'A': 'RCA occlusion typically causes inferior wall MI (leads II, III, aVF).',
                'B': 'Left circumflex occlusion causes lateral wall MI (leads I, aVL, V5-V6).',
                'D': 'The PDA is usually a branch of the RCA, and occlusion causes inferior MI.',
                'E': 'Left main occlusion is catastrophic and causes massive anterolateral MI with cardiogenic shock.',
            },
            "educational_objective": 'Correlate ECG lead findings with the coronary artery anatomy responsible for myocardial infarction.',
            "major_takeaway": 'Anterior STEMI (V1-V4) = LAD. Inferior STEMI (II, III, aVF) = RCA. Lateral STEMI (I, aVL, V5-V6) = LCx.',
        }
    },
    {
        "stem": 'A 72-year-old woman with history of heart failure with reduced ejection fraction (HFrEF, EF 35%) is on lisinopril, metoprolol, and furosemide. She continues to have NYHA class III symptoms. Which medication has been shown to reduce mortality in this population and should be added?',
        "system": QuestionSystem.CARDIOLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Digoxin', "order": 1},
            {"label": 'B', "text": 'Diltiazem', "order": 2},
            {"label": 'C', "text": 'Ivabradine', "order": 3},
            {"label": 'D', "text": 'Spironolactone', "order": 4},
            {"label": 'E', "text": 'Metolazone', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'In patients with HFrEF who remain symptomatic despite optimal ACEi/ARB, beta-blocker, and diuretic, adding an aldosterone antagonist (spironolactone) reduces mortality, as shown in the RALES trial. Spironolactone is indicated for NYHA class II-IV HFrEF with EF <= 35%.',
            "distractors_rationale": {
                'A': 'Digoxin improves symptoms and reduces hospitalizations but has not been shown to reduce mortality in HF.',
                'B': 'Diltiazem is a calcium channel blocker with negative inotropic effects and is contraindicated in HFrEF.',
                'C': 'Ivabradine is used when beta-blockers are inadequate for heart rate control, but mortality benefit is less robust.',
                'E': 'Metolazone is a thiazide-like diuretic used for refractory volume overload but does not improve mortality.',
            },
            "educational_objective": 'Identify mortality-reducing therapies for heart failure with reduced ejection fraction.',
            "major_takeaway": 'HFrEF mortality benefit: ACEi/ARB + beta-blocker + aldosterone antagonist (spironolactone/eplerenone). Digoxin reduces hospitalization only.',
        }
    },
    {
        "stem": 'A 60-year-old man with hyperlipidemia presents with exertional chest pain that resolves with rest. Stress test shows reversible anterior wall ischemia. Catheterization shows 90% proximal LAD stenosis. Which physiologic principle best explains why symptoms occur with exertion?',
        "system": QuestionSystem.CARDIOLOGY,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'A',
        "options": [
            {"label": 'A', "text": 'Myocardial oxygen demand exceeds supply due to inability to increase coronary blood flow past the stenosis', "order": 1},
            {"label": 'B', "text": 'Coronary vasospasm occurs during exercise due to endothelial dysfunction', "order": 2},
            {"label": 'C', "text": 'Decreased diastolic filling time during exercise reduces coronary perfusion', "order": 3},
            {"label": 'D', "text": 'Increased sympathetic tone causes coronary vasoconstriction distal to stenosis', "order": 4},
            {"label": 'E', "text": 'Metabolic vasodilation in healthy vessels steals blood from the stenotic territory', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'With a fixed severe stenosis, coronary flow reserve is exhausted. At rest, flow is sufficient. During exercise, increased heart rate, contractility, and wall tension raise oxygen demand, but the stenotic vessel cannot dilate further to increase supply, leading to demand ischemia.',
            "distractors_rationale": {
                'B': 'Vasospasm (Prinzmetal angina) occurs at rest, not with exertion.',
                'C': 'Decreased diastolic filling contributes but is not the primary mechanism in fixed stenosis.',
                'D': 'Sympathetic stimulation causes coronary vasodilation, not constriction, in normal vessels.',
                'E': 'Coronary steal occurs with adenosine/dipyridamole, not exercise, and requires collaterals.',
            },
            "educational_objective": 'Explain the physiologic basis of exertional angina in fixed coronary stenosis.',
            "major_takeaway": 'Fixed stenosis -> exhausted coronary flow reserve -> demand ischemia with exertion. Supply cannot increase to match increased demand.',
        }
    },
    {
        "stem": 'A 45-year-old woman presents with acute dyspnea and pleuritic chest pain after a long-haul flight. HR 110, BP 110/70, RR 22, O2 sat 89%. CTPA reveals saddle pulmonary embolism. Which ECG finding is most specific for this condition?',
        "system": QuestionSystem.CARDIOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'ST elevation in leads V1-V4', "order": 1},
            {"label": 'B', "text": 'Left axis deviation', "order": 2},
            {"label": 'C', "text": 'Atrial fibrillation', "order": 3},
            {"label": 'D', "text": 'S1Q3T3 pattern', "order": 4},
            {"label": 'E', "text": 'Diffuse T-wave inversions', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'S1Q3T3 pattern (S wave in lead I, Q wave in lead III, inverted T in lead III) is classic for acute right heart strain from PE. It reflects acute cor pulmonale due to increased pulmonary vascular resistance.',
            "distractors_rationale": {
                'A': 'ST elevation in V1-V4 suggests anterior STEMI.',
                'B': 'Left axis deviation is not associated with acute PE.',
                'C': 'Atrial fibrillation can occur with PE but is nonspecific.',
                'E': 'T-wave inversions can occur with PE but are less specific than S1Q3T3.',
            },
            "educational_objective": 'Recognize ECG patterns associated with acute pulmonary embolism.',
            "major_takeaway": 'PE ECG: S1Q3T3 (most classic), sinus tachycardia (most common), RBBB, T-wave inversions V1-V4.',
        }
    },
    {
        "stem": 'A 65-year-old man with hypertension, diabetes, and hyperlipidemia presents with acute substernal chest pain for 1 hour. ECG shows 4 mm ST elevation in leads II, III, aVF. He is hemodynamically stable. Which is the most appropriate immediate management?',
        "system": QuestionSystem.CARDIOLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Administer tenecteplase and heparin', "order": 1},
            {"label": 'B', "text": 'Start heparin, aspirin, ticagrelor and observe in ICU', "order": 2},
            {"label": 'C', "text": 'Start aspirin and arrange stress test in morning', "order": 3},
            {"label": 'D', "text": 'Give aspirin, heparin, and transfer for urgent coronary angiography with PCI', "order": 4},
            {"label": 'E', "text": 'Load aspirin and ticagrelor, give heparin, and transfer for emergent PCI', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'This acute inferior STEMI within 1 hour requires emergent reperfusion. With a PCI-capable facility, emergent PCI is preferred over fibrinolysis. Management includes DAPT (aspirin + ticagrelor) and anticoagulation (heparin), followed by emergent PCI.',
            "distractors_rationale": {
                'A': 'Fibrinolysis is reserved for STEMI when timely PCI is not available (door-to-balloon > 120 min).',
                'B': 'Medical management alone without reperfusion is inadequate for STEMI.',
                'C': 'Stress testing is contraindicated in acute STEMI; immediate reperfusion is needed.',
                'D': 'Loading with a P2Y12 inhibitor (ticagrelor) before PCI is standard.',
            },
            "educational_objective": 'Select appropriate immediate reperfusion strategy for acute STEMI.',
            "major_takeaway": 'STEMI: If PCI within 120 min -> emergent PCI with DAPT + heparin. If PCI not available -> fibrinolysis within 30 min.',
        }
    },
    {
        "stem": 'A 58-year-old man with familial hypercholesterolemia has LDL 220 despite maximum atorvastatin. His father died of MI at age 50. Which best describes the underlying defect?',
        "system": QuestionSystem.CARDIOLOGY,
        "discipline": QuestionDiscipline.BIOCHEMISTRY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Deficiency of HMG-CoA reductase leading to increased cholesterol synthesis', "order": 1},
            {"label": 'B', "text": 'Increased hepatic production of VLDL due to insulin resistance', "order": 2},
            {"label": 'C', "text": 'Mutation in ABCA1 transporter reducing HDL synthesis', "order": 3},
            {"label": 'D', "text": 'Defective LDL receptor function impairing hepatic clearance of LDL', "order": 4},
            {"label": 'E', "text": 'Deficiency of lipoprotein lipase causing impaired chylomicron clearance', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Familial hypercholesterolemia (FH) is most commonly caused by a loss-of-function mutation in the LDL receptor gene (LDLR). This impairs hepatic uptake and clearance of LDL, leading to markedly elevated LDL and premature ASCVD.',
            "distractors_rationale": {
                'A': 'HMG-CoA reductase is the rate-limiting enzyme; deficiency would reduce, not increase, cholesterol.',
                'B': 'Increased VLDL is seen in metabolic syndrome, not FH.',
                'C': 'ABCA1 mutations cause Tangier disease (low HDL, not high LDL).',
                'E': 'Lipoprotein lipase deficiency causes hyperchylomicronemia (high triglycerides).',
            },
            "educational_objective": 'Identify the molecular defect underlying familial hypercholesterolemia.',
            "major_takeaway": 'FH: LDL receptor defect -> impaired LDL clearance -> severely elevated LDL -> premature ASCVD.',
        }
    },
    # ========================================================================
    # Pulmonology (7 questions)
    # ========================================================================
    {
        "stem": 'A 62-year-old man with 50-pack-year smoking history presents with dyspnea and cough. Spirometry: FEV1/FVC 0.55, FEV1 45% predicted. He has had 2 exacerbations in the past year requiring hospitalization. He is already on a LAMA. Which medication should be added to reduce exacerbation risk?',
        "system": QuestionSystem.PULMONOLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'A',
        "options": [
            {"label": 'A', "text": 'Inhaled corticosteroid (ICS) in combination with a LABA', "order": 1},
            {"label": 'B', "text": 'Oral theophylline', "order": 2},
            {"label": 'C', "text": 'Montelukast', "order": 3},
            {"label": 'D', "text": 'N-acetylcysteine', "order": 4},
            {"label": 'E', "text": 'Cromolyn sodium', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'For COPD patients with frequent exacerbations (>=2/year or >=1 hospitalization) despite LAMA, GOLD guidelines recommend escalation to LAMA + LABA + ICS (triple therapy). ICS reduces exacerbations in patients with blood eosinophils >= 100 and exacerbation history.',
            "distractors_rationale": {
                'B': 'Theophylline is third-line with narrow therapeutic index and limited efficacy in reducing exacerbations.',
                'C': 'Montelukast is for asthma, not COPD.',
                'D': 'N-acetylcysteine has limited evidence for exacerbation reduction in COPD.',
                'E': 'Cromolyn is a mast cell stabilizer for asthma prophylaxis, not COPD.',
            },
            "educational_objective": 'Determine appropriate escalation of pharmacotherapy in COPD based on exacerbation history.',
            "major_takeaway": 'COPD frequent exacerbations despite LAMA -> add LABA + ICS (triple therapy). GOLD group E patients benefit most from ICS.',
        }
    },
    {
        "stem": 'A 68-year-old woman with 60-pack-year smoking history presents with cough, hemoptysis, and 10-lb weight loss over 2 months. CXR shows 3-cm cavitary lesion in RUL. Biopsy shows squamous cell carcinoma. Which paraneoplastic syndrome is most likely?',
        "system": QuestionSystem.PULMONOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'SIADH', "order": 1},
            {"label": 'B', "text": 'Lambert-Eaton myasthenic syndrome', "order": 2},
            {"label": 'C', "text": 'Carcinoid syndrome', "order": 3},
            {"label": 'D', "text": 'Hypercalcemia', "order": 4},
            {"label": 'E', "text": 'Peripheral neuropathy', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Squamous cell carcinoma of the lung is most associated with hypercalcemia due to ectopic PTHrP (parathyroid hormone-related protein). PTHrP acts like PTH, causing bone resorption and increased serum calcium. Squamous cell is typically central/cavitary and strongly linked to smoking.',
            "distractors_rationale": {
                'A': 'SIADH is most associated with small cell lung carcinoma.',
                'B': 'Lambert-Eaton is associated with small cell lung carcinoma.',
                'C': 'Carcinoid syndrome is associated with carcinoid tumors, not squamous cell.',
                'E': 'Peripheral neuropathy can occur but is not the classic paraneoplastic syndrome for squamous cell.',
            },
            "educational_objective": 'Match paraneoplastic syndromes with lung cancer histologic subtypes.',
            "major_takeaway": 'Squamous cell lung CA -> hypercalcemia (PTHrP). Small cell lung CA -> SIADH (most common), Lambert-Eaton, Cushing (ectopic ACTH).',
        }
    },
    {
        "stem": 'A 35-year-old woman with asthma presents with acute dyspnea and wheezing. She uses albuterol every 2 hours with minimal relief. Speaking in single words, HR 110, RR 28, O2 sat 89%, minimal air movement. PEF is 35% predicted. Which is the most appropriate immediate step?',
        "system": QuestionSystem.PULMONOLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Start IV aminophylline', "order": 1},
            {"label": 'B', "text": 'Obtain CXR before treatment', "order": 2},
            {"label": 'C', "text": 'Increase albuterol to continuous neb and discharge', "order": 3},
            {"label": 'D', "text": 'Administer inhaled ipratropium and oral corticosteroids, then reassess', "order": 4},
            {"label": 'E', "text": 'Continuous nebulized albuterol with ipratropium, IV methylprednisolone, and consider noninvasive ventilation', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'This is severe acute asthma exacerbation (PEF < 40%, single words, O2 < 90%). Management: oxygen, continuous nebulized SABA with ipratropium, systemic corticosteroids (IV methylprednisolone), and consider NIV or ICU admission.',
            "distractors_rationale": {
                'A': 'IV aminophylline is not recommended due to toxicity and lack of evidence.',
                'B': 'CXR should not delay treatment; indicated if pneumothorax or infection suspected.',
                'C': 'Severe exacerbation requires systemic corticosteroids and likely hospitalization.',
                'D': 'Severity warrants continuous nebulization and IV steroids.',
            },
            "educational_objective": 'Manage acute severe asthma exacerbation with appropriate pharmacotherapy.',
            "major_takeaway": 'Severe asthma exacerbation: O2 + continuous albuterol/ipratropium + systemic corticosteroids. Consider ICU if PEF < 25%, PaCO2 > 42, or exhaustion.',
        }
    },
    {
        "stem": 'A 55-year-old man with COPD presents with acute dyspnea and right-sided chest pain. He is intubated and on mechanical ventilation. Which ventilator settings minimize risk of ventilator-induced lung injury while awaiting chest tube placement?',
        "system": QuestionSystem.PULMONOLOGY,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Tidal volume 10 mL/kg IBW, PEEP 10 cm H2O', "order": 1},
            {"label": 'B', "text": 'Tidal volume 8 mL/kg, PEEP 5, RR 20', "order": 2},
            {"label": 'C', "text": 'Tidal volume 6 mL/kg IBW, low PEEP, permissive hypercapnia', "order": 3},
            {"label": 'D', "text": 'Pressure support ventilation with 15 cm H2O support', "order": 4},
            {"label": 'E', "text": 'Tidal volume 6 mL/kg, PEEP 15, RR 16', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'With pneumothorax on mechanical ventilation, lung-protective strategy with low tidal volumes (6 mL/kg IBW) and low PEEP is recommended. Permissive hypercapnia is acceptable to avoid volutrauma/barotrauma. High PEEP could worsen pneumothorax.',
            "distractors_rationale": {
                'A': 'TV 10 mL/kg is too high and increases risk of volutrauma.',
                'B': '8 mL/kg is still relatively high for a patient with pneumothorax.',
                'D': 'Pressure support requires spontaneous breathing, unsafe with untreated pneumothorax.',
                'E': 'High PEEP is dangerous in pneumothorax and could cause tension physiology.',
            },
            "educational_objective": 'Apply lung-protective ventilation strategies in pneumothorax on mechanical ventilation.',
            "major_takeaway": 'Lung-protective ventilation: TV 6 mL/kg, plateau pressure < 30, permissive hypercapnia. Avoid high PEEP in pneumothorax.',
        }
    },
    {
        "stem": 'A 45-year-old man is brought to ED unresponsive with empty bottle of oxycodone. ABG: pH 7.15, PaCO2 65, PaO2 55, HCO3 24. Which best characterizes this acid-base disorder?',
        "system": QuestionSystem.PULMONOLOGY,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'A',
        "options": [
            {"label": 'A', "text": 'Acute respiratory acidosis without metabolic compensation', "order": 1},
            {"label": 'B', "text": 'Chronic respiratory acidosis with metabolic compensation', "order": 2},
            {"label": 'C', "text": 'Mixed respiratory and metabolic acidosis', "order": 3},
            {"label": 'D', "text": 'Respiratory alkalosis with metabolic acidosis', "order": 4},
            {"label": 'E', "text": 'Metabolic acidosis with respiratory compensation', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Oxycodone overdose causes respiratory depression -> CO2 retention. Acidic pH (7.15) with elevated PaCO2 (65) and normal HCO3 (24). For acute resp acidosis, expected HCO3 increase is 1 per 10 mmHg CO2 rise. Expected HCO3 ~ 24 + 2.5 = 26.5; actual 24, consistent with acute uncompensated.',
            "distractors_rationale": {
                'B': 'Chronic resp acidosis would show greater HCO3 increase (3-4 per 10 mmHg CO2).',
                'C': 'Mixed acidosis would have lower HCO3; normal HCO3 argues against metabolic component.',
                'D': 'Resp alkalosis would have low PaCO2 and alkalotic pH.',
                'E': 'Metabolic acidosis would have low HCO3 as primary disorder.',
            },
            "educational_objective": 'Differentiate acute from chronic respiratory acidosis using ABGs.',
            "major_takeaway": 'Acute resp acidosis: pH down, PaCO2 up, HCO3 normal (or up 1 per 10 mmHg CO2). Chronic: HCO3 up 3-4 per 10 mmHg CO2.',
        }
    },
    {
        "stem": 'A 50-year-old woman with rheumatoid arthritis presents with dyspnea on exertion. CXR shows bilateral reticular opacities and honeycombing in bases. HRCT shows traction bronchiectasis and subpleural cysts. Which PFT pattern is most likely?',
        "system": QuestionSystem.PULMONOLOGY,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'FEV1/FVC < 0.7 with increased TLC', "order": 1},
            {"label": 'B', "text": 'Normal FEV1/FVC with increased RV/TLC ratio', "order": 2},
            {"label": 'C', "text": 'FEV1/FVC < 0.7 with normal TLC', "order": 3},
            {"label": 'D', "text": 'Normal FEV1/FVC with increased TLC', "order": 4},
            {"label": 'E', "text": 'Normal or increased FEV1/FVC with decreased TLC', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'UIP/IPF (RA-associated ILD) is a restrictive lung disease: reduced TLC, reduced FVC, and normal or increased FEV1/FVC ratio (airflow preserved but lung volumes reduced).',
            "distractors_rationale": {
                'A': 'Increased TLC and reduced FEV1/FVC is obstructive pattern.',
                'B': 'Increased RV/TLC suggests air trapping/obstruction.',
                'C': 'Reduced FEV1/FVC is obstruction; restrictive has normal or increased ratio.',
                'D': 'Normal FEV1/FVC with increased TLC is not a typical pattern.',
            },
            "educational_objective": 'Differentiate restrictive from obstructive lung disease on PFTs.',
            "major_takeaway": 'Restrictive: down TLC, down FVC, normal/up FEV1/FVC. Obstructive: normal/up TLC, down FEV1/FVC.',
        }
    },
    {
        "stem": 'A 38-year-old man presents with cough, fever, and night sweats for 3 weeks. CXR shows RUL cavitary lesion. Sputum AFB smear is positive. Which is the best next step to confirm diagnosis and guide treatment?',
        "system": QuestionSystem.PULMONOLOGY,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Quantiferon-TB Gold test', "order": 1},
            {"label": 'B', "text": 'Sputum culture and NAAT for M. tuberculosis', "order": 2},
            {"label": 'C', "text": 'CT-guided needle biopsy of cavity', "order": 3},
            {"label": 'D', "text": 'Bronchoalveolar lavage with fungal culture', "order": 4},
            {"label": 'E', "text": 'Start empiric rifampin and isoniazid pending cultures', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'For suspected pulmonary TB with positive AFB smear, NAAT provides rapid confirmation of M. tuberculosis and detects rifampin resistance. Culture remains gold standard for definitive diagnosis and DST.',
            "distractors_rationale": {
                'A': 'IGRA indicates prior exposure but cannot distinguish active from latent TB.',
                'C': 'Needle biopsy is invasive and unnecessary when sputum AFB positive.',
                'D': 'Fungal culture indicated if fungal infection suspected, but AFB-positive cavitary lesion is TB until proven otherwise.',
                'E': 'Starting empiric TB treatment before confirmatory testing is not recommended.',
            },
            "educational_objective": 'Select appropriate diagnostic test for pulmonary TB after positive AFB smear.',
            "major_takeaway": 'AFB-positive -> NAAT (rapid confirmation + rifampin resistance) + culture (definitive DST). IGRA cannot distinguish active vs latent TB.',
        }
    },
    # ========================================================================
    # Gastroenterology (7 questions)
    # ========================================================================
    {
        "stem": 'A 60-year-old man with cirrhosis presents with acute hematemesis and melena. He has spider angiomas and caput medusae. HR 110, BP 90/60. After IV fluids and blood transfusion, which is the most appropriate next step?',
        "system": QuestionSystem.GASTROENTEROLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'IV pantoprazole and schedule EGD for the morning', "order": 1},
            {"label": 'B', "text": 'Place a Blakemore tube for tamponade', "order": 2},
            {"label": 'C', "text": 'Start IV octreotide and arrange for urgent EGD', "order": 3},
            {"label": 'D', "text": 'Start IV vasopressin and schedule TIPS', "order": 4},
            {"label": 'E', "text": 'IV metoclopramide and obtain upper GI series', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Acute variceal hemorrhage management: resuscitation, IV octreotide (splanchnic vasoconstrictor), prophylactic antibiotics (ceftriaxone), and urgent EGD within 12 hours for band ligation or sclerotherapy.',
            "distractors_rationale": {
                'A': 'PPI is not primary therapy for variceal bleeding; urgent EGD needed.',
                'B': 'Blakemore tube is a temporizing measure when EGD fails or is unavailable, not first-line.',
                'D': 'Vasopressin has ischemic side effects; TIPS is salvage therapy after failed endoscopic treatment.',
                'E': 'Metoclopramide and upper GI series have no role in acute variceal hemorrhage.',
            },
            "educational_objective": 'Manage acute variceal hemorrhage with appropriate pharmacologic and endoscopic interventions.',
            "major_takeaway": 'Variceal hemorrhage: resuscitate + octreotide + antibiotics + urgent EGD with band ligation. TIPS is salvage therapy.',
        }
    },
    {
        "stem": 'A 32-year-old woman presents with episodic RUQ pain after fatty meals. Ultrasound shows gallstones and thickened gallbladder wall. Pathology after cholecystectomy shows cholesterolosis. Which best describes the pathogenesis of cholesterol gallstones?',
        "system": QuestionSystem.GASTROENTEROLOGY,
        "discipline": QuestionDiscipline.BIOCHEMISTRY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'A',
        "options": [
            {"label": 'A', "text": 'Supersaturation of bile with cholesterol relative to bile salts and lecithin', "order": 1},
            {"label": 'B', "text": 'Excessive bilirubin production from hemolysis', "order": 2},
            {"label": 'C', "text": 'Decreased gallbladder motility leading to bile stasis', "order": 3},
            {"label": 'D', "text": 'Infection of biliary tract with E. coli', "order": 4},
            {"label": 'E', "text": 'Mucin hypersecretion by gallbladder epithelium', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Cholesterol gallstones form when bile is supersaturated with cholesterol relative to bile salts and lecithin. Cholesterol exceeds micellar solubilization capacity, precipitating as crystals. Three factors: cholesterol supersaturation, gallbladder hypomotility, and accelerated nucleation.',
            "distractors_rationale": {
                'B': 'Increased bilirubin from hemolysis causes black pigment stones.',
                'C': 'Decreased motility contributes but is not the primary biochemical defect.',
                'D': 'Biliary infection with E. coli causes brown pigment stones.',
                'E': 'Mucin may serve as a nucleating agent but is not the primary cause.',
            },
            "educational_objective": 'Explain the biochemical basis of cholesterol gallstone formation.',
            "major_takeaway": 'Cholesterol gallstones: cholesterol supersaturation + hypomotility + nucleation. Risk factors: female, fat, forty, fertile, fair.',
        }
    },
    {
        "stem": 'A 55-year-old man with chronic alcohol use presents with hematemesis and melena. He has jaundice, spider angiomas, and ascites. AST 120, ALT 50, elevated GGT. Which test is most useful for detecting esophageal varices?',
        "system": QuestionSystem.GASTROENTEROLOGY,
        "discipline": QuestionDiscipline.ANATOMY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Abdominal CT with IV contrast', "order": 1},
            {"label": 'B', "text": 'Transjugular intrahepatic portosystemic shunt (TIPS)', "order": 2},
            {"label": 'C', "text": 'Hepatic venous pressure gradient measurement', "order": 3},
            {"label": 'D', "text": 'Upper endoscopy (EGD)', "order": 4},
            {"label": 'E', "text": 'Barium swallow', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'EGD is gold standard for diagnosing esophageal varices. It allows direct visualization, assessment of high-risk stigmata (red wale signs, cherry red spots), and therapeutic intervention (band ligation). Recommended at cirrhosis diagnosis.',
            "distractors_rationale": {
                'A': 'CT can suggest varices but is less sensitive and does not allow intervention.',
                'B': 'TIPS is a therapeutic procedure for refractory bleeding, not diagnostic.',
                'C': 'HVPG is invasive and used for research/prognostication.',
                'E': 'Barium swallow has been largely replaced by EGD.',
            },
            "educational_objective": 'Select the appropriate diagnostic test for esophageal varices in cirrhosis.',
            "major_takeaway": 'EGD is gold standard for variceal screening. All cirrhotic patients should undergo screening EGD at diagnosis.',
        }
    },
    {
        "stem": 'A 45-year-old woman presents with chronic diarrhea, bloating, and weight loss worse after bread and pasta. Anti-tTG IgA elevated. Duodenal biopsy shows villous blunting and intraepithelial lymphocytosis. Which HLA haplotype is most strongly associated?',
        "system": QuestionSystem.GASTROENTEROLOGY,
        "discipline": QuestionDiscipline.IMMUNOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'HLA-B27', "order": 1},
            {"label": 'B', "text": 'HLA-DQ2', "order": 2},
            {"label": 'C', "text": 'HLA-DR4', "order": 3},
            {"label": 'D', "text": 'HLA-DQ8', "order": 4},
            {"label": 'E', "text": 'HLA-B51', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Celiac disease is strongly associated with HLA-DQ2 (90-95%) and HLA-DQ8 (5-10%). Gluten peptides deamidated by tTG are presented by HLA-DQ2/DQ8 to CD4+ T cells, triggering autoimmune enteropathy.',
            "distractors_rationale": {
                'A': 'HLA-B27 associated with ankylosing spondylitis, reactive arthritis.',
                'C': 'HLA-DR4 associated with rheumatoid arthritis.',
                'D': 'HLA-DQ8 is associated but less common than DQ2.',
                'E': 'HLA-B51 associated with Behcet disease.',
            },
            "educational_objective": 'Identify the HLA association with celiac disease.',
            "major_takeaway": 'Celiac disease: 95% HLA-DQ2, 5% HLA-DQ8. Gluten + tTG + HLA-DQ2/DQ8 -> autoimmune enteropathy. Treatment: gluten-free diet.',
        }
    },
    {
        "stem": 'A 50-year-old man with chronic GERD presents with progressive dysphagia to solids. Barium swallow shows distal esophageal stricture. Which is the most likely diagnosis?',
        "system": QuestionSystem.GASTROENTEROLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Achalasia', "order": 1},
            {"label": 'B', "text": 'Esophageal adenocarcinoma', "order": 2},
            {"label": 'C', "text": 'Peptic stricture', "order": 3},
            {"label": 'D', "text": 'Plummer-Vinson syndrome', "order": 4},
            {"label": 'E', "text": 'Eosinophilic esophagitis', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Peptic stricture is a complication of chronic GERD where repeated acid exposure leads to inflammation, fibrosis, and narrowing of the distal esophagus. Barium swallow shows smooth tapered narrowing of distal esophagus.',
            "distractors_rationale": {
                'A': "Achalasia has 'bird's beak' with dilated proximal esophagus, dysphagia to both solids and liquids.",
                'B': 'Adenocarcinoma presents with progressive dysphagia and weight loss, often with Barrett esophagus history.',
                'D': 'Plummer-Vinson has dysphagia, iron deficiency anemia, and upper esophageal webs.',
                'E': 'Eosinophilic esophagitis has food impaction and concentric rings (feline esophagus).',
            },
            "educational_objective": 'Differentiate causes of esophageal dysphagia based on history and imaging.',
            "major_takeaway": "Chronic GERD -> peptic stricture (smooth distal narrowing). Achalasia -> bird's beak + dilated esophagus. EoE -> feline esophagus/rings.",
        }
    },
    {
        "stem": 'A 68-year-old woman presents with severe epigastric pain radiating to back, nausea, vomiting for 3 days. History of gallstones. Amylase 1200, lipase 2000, elevated LFTs. Which is the most appropriate initial management?',
        "system": QuestionSystem.GASTROENTEROLOGY,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Urgent ERCP', "order": 1},
            {"label": 'B', "text": 'Urgent surgical cholecystectomy', "order": 2},
            {"label": 'C', "text": 'CT abdomen with IV contrast', "order": 3},
            {"label": 'D', "text": 'Start oral pancreatic enzymes and low-fat diet', "order": 4},
            {"label": 'E', "text": 'Aggressive IV fluids, NPO, pain control, and monitoring', "order": 5},
        ],
        "explanation": {
            "correct_rationale": "Initial management of acute pancreatitis is supportive: aggressive IV fluids (lactated Ringer's), NPO, pain control (IV opioids), antiemetics, and monitoring. ERCP indicated within 24-48h if cholangitis or biliary obstruction.",
            "distractors_rationale": {
                'A': 'Urgent ERCP only if cholangitis or persistent biliary obstruction.',
                'B': 'Cholecystectomy same admission for mild gallstone pancreatitis, but not urgently.',
                'C': 'CT indicated if diagnosis unclear or complications suspected after 48-72h.',
                'D': 'Oral feeding should be withheld initially.',
            },
            "educational_objective": 'Describe initial conservative management of acute pancreatitis.',
            "major_takeaway": 'Acute pancreatitis: aggressive IV fluids, NPO, pain control. ERCP only if cholangitis/biliary obstruction. Cholecystectomy same admission for mild gallstone pancreatitis.',
        }
    },
    {
        "stem": 'A 48-year-old woman with ulcerative colitis for 15 years presents with bloody diarrhea and abdominal pain despite mesalamine. Colonoscopy shows severe pancolitis with friable mucosa, pseudopolyps, and crypt abscesses. Which is the most appropriate next step?',
        "system": QuestionSystem.GASTROENTEROLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Add oral budesonide', "order": 1},
            {"label": 'B', "text": 'Switch from mesalamine to sulfasalazine', "order": 2},
            {"label": 'C', "text": 'Start metronidazole for possible C. difficile', "order": 3},
            {"label": 'D', "text": 'Start IV corticosteroids and consider biologic therapy (anti-TNF)', "order": 4},
            {"label": 'E', "text": 'Add cholestyramine for bile acid malabsorption', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Severe active UC despite mesalamine requires IV corticosteroids. If no response in 3-5 days, biologic therapy (infliximab) or calcineurin inhibitors (cyclosporine) as salvage therapy.',
            "distractors_rationale": {
                'A': 'Budesonide has limited efficacy in severe pancolitis.',
                'B': 'Sulfasalazine is another 5-ASA; unlikely to help in severe disease.',
                'C': 'C. diff should be ruled out but metronidazole is not the next step.',
                'E': 'Cholestyramine is for bile acid diarrhea, not acute UC flare.',
            },
            "educational_objective": 'Determine appropriate escalation of therapy for severe UC.',
            "major_takeaway": 'Severe UC flare despite 5-ASA -> IV corticosteroids. No response in 3-5 days -> infliximab or cyclosporine. Colectomy if medical therapy fails.',
        }
    },
    # ========================================================================
    # Nephrology (7 questions)
    # ========================================================================
    {
        "stem": 'A 72-year-old woman with HTN and diabetes presents with nausea, vomiting, decreased urine output 2 days after starting ibuprofen. Cr 3.2 (baseline 1.0), BUN 45, K 5.8, urine Na 15, FENa < 1%. UA: no protein/blood/casts. Most likely diagnosis?',
        "system": QuestionSystem.NEPHROLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Acute tubular necrosis from NSAID-induced ischemia', "order": 1},
            {"label": 'B', "text": 'Acute interstitial nephritis from NSAID hypersensitivity', "order": 2},
            {"label": 'C', "text": 'Prerenal AKI from NSAID-induced afferent arteriole constriction', "order": 3},
            {"label": 'D', "text": 'Papillary necrosis from chronic NSAID use', "order": 4},
            {"label": 'E', "text": 'Rapidly progressive glomerulonephritis', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'NSAIDs inhibit prostaglandin synthesis -> afferent arteriolar vasoconstriction -> reduced GFR. Low FENa < 1% indicates prerenal physiology. Risk factors: CKD, diabetes, HTN, volume depletion.',
            "distractors_rationale": {
                'A': 'ATN has muddy brown granular casts and FENa > 2%.',
                'B': 'AIN presents with sterile pyuria, eosinophiluria, WBC casts, often fever/rash.',
                'D': 'Papillary necrosis presents with flank pain, hematuria, papillary tissue.',
                'E': 'RPGN presents with oliguria, RBC casts, proteinuria, FENa not < 1%.',
            },
            "educational_objective": 'Distinguish prerenal AKI from intrinsic renal causes using urinary indices.',
            "major_takeaway": 'NSAIDs -> afferent arteriolar vasoconstriction -> prerenal AKI (low FENa). Risk factors: CKD, diabetes, HTN, volume depletion, ACEi/ARB.',
        }
    },
    {
        "stem": 'A 30-year-old man presents with tea-colored urine and periorbital edema 2 weeks after pharyngitis. BP 150/95. UA: RBC casts, 2+ protein. Cr 1.8. Low C3. Most likely diagnosis?',
        "system": QuestionSystem.NEPHROLOGY,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'IgA nephropathy (Berger disease)', "order": 1},
            {"label": 'B', "text": 'Membranous nephropathy', "order": 2},
            {"label": 'C', "text": 'Post-streptococcal glomerulonephritis', "order": 3},
            {"label": 'D', "text": 'Minimal change disease', "order": 4},
            {"label": 'E', "text": 'Alport syndrome', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'PSGN occurs 1-3 weeks after group A strep pharyngitis or skin infection. Nephritic syndrome: hematuria, RBC casts, HTN, edema, low C3 (normalizes in 6-8 weeks).',
            "distractors_rationale": {
                'A': 'IgA nephropathy occurs concurrent with mucosal infection, not weeks after; normal C3.',
                'B': 'Membranous presents with nephrotic syndrome, not nephritic.',
                'D': 'Minimal change presents with nephrotic syndrome, no RBC casts or low C3.',
                'E': 'Alport is hereditary with hearing loss and eye abnormalities.',
            },
            "educational_objective": 'Differentiate PSGN from other causes of glomerulonephritis using presentation and C3.',
            "major_takeaway": 'PSGN: 1-3 weeks post-strep -> nephritic syndrome + low C3 (normalizes 6-8 weeks). IgA: concurrent with infection + normal C3.',
        }
    },
    {
        "stem": 'A 55-year-old man with diabetes and HTN, Cr 1.5, eGFR 45, UACR 300 mg/g. On lisinopril 20 mg. Which is the most appropriate next step in managing his CKD?',
        "system": QuestionSystem.NEPHROLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Discontinue lisinopril due to CKD and start amlodipine', "order": 1},
            {"label": 'B', "text": 'Add sodium bicarbonate to prevent metabolic acidosis', "order": 2},
            {"label": 'C', "text": 'Start erythropoietin for anemia prophylaxis', "order": 3},
            {"label": 'D', "text": 'Refer for dialysis access placement', "order": 4},
            {"label": 'E', "text": 'Titrate lisinopril to max dose and add an SGLT2 inhibitor', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'CKD stage 3b with A2 albuminuria: maximize ACEi/ARB for renoprotection and add SGLT2 inhibitor (dapagliflozin/empagliflozin) which slows CKD progression and reduces CV events regardless of diabetes status.',
            "distractors_rationale": {
                'A': 'ACEi/ARB are renoprotective in CKD with albuminuria and should NOT be discontinued.',
                'B': 'Sodium bicarbonate indicated when serum HCO3 < 22, not mentioned here.',
                'C': 'Erythropoietin indicated when Hb < 9-10, not prophylactically at eGFR 45.',
                'D': 'Dialysis access considered when eGFR < 15-20.',
            },
            "educational_objective": 'Develop a treatment plan for CKD with albuminuria focusing on renoprotective therapy.',
            "major_takeaway": 'CKD + albuminuria: maximize ACEi/ARB + add SGLT2i. BP < 130/80. Avoid nephrotoxins.',
        }
    },
    {
        "stem": 'A 44-year-old woman found to have hypertension. Labs: Na 138, K 3.0, Cl 95, HCO3 30. Renin low, aldosterone high. Most likely cause?',
        "system": QuestionSystem.NEPHROLOGY,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Renal artery stenosis', "order": 1},
            {"label": 'B', "text": 'Pheochromocytoma', "order": 2},
            {"label": 'C', "text": 'Cushing syndrome', "order": 3},
            {"label": 'D', "text": 'Primary hyperaldosteronism (Conn syndrome)', "order": 4},
            {"label": 'E', "text": 'Liddle syndrome', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Primary hyperaldosteronism: HTN, hypokalemia, metabolic alkalosis, low renin (feedback suppression), high aldosterone. Most common cause: bilateral adrenal hyperplasia (60%), then adenoma (Conn, 30%).',
            "distractors_rationale": {
                'A': 'Renal artery stenosis causes high renin (Goldblatt kidney).',
                'B': 'Pheochromocytoma: episodic HTN, palpitations, sweating.',
                'C': 'Cushing: low ACTH/high cortisol, renin/aldosterone not primary.',
                'E': 'Liddle syndrome: ENaC gain-of-function, low renin AND low aldosterone.',
            },
            "educational_objective": 'Differentiate causes of HTN with hypokalemia using renin/aldosterone.',
            "major_takeaway": 'HTN + hypokalemia: high aldosterone + low renin = primary hyperaldosteronism. High aldosterone + high renin = renal artery stenosis. Low both = Liddle.',
        }
    },
    {
        "stem": 'A 28-year-old woman with recurrent UTIs presents with flank pain and hematuria. CT shows bilateral renal calculi. Stone analysis: struvite. Most likely predisposing condition?',
        "system": QuestionSystem.NEPHROLOGY,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Hyperoxaluria from Crohn disease', "order": 1},
            {"label": 'B', "text": 'Hypercalciuria from hyperparathyroidism', "order": 2},
            {"label": 'C', "text": 'UTI with urease-producing bacteria (Proteus mirabilis)', "order": 3},
            {"label": 'D', "text": 'Type 1 renal tubular acidosis', "order": 4},
            {"label": 'E', "text": 'Cystinuria due to autosomal recessive transport defect', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Struvite (triple phosphate) stones are associated with urease-producing bacteria (Proteus, Klebsiella). Urease hydrolyzes urea to ammonia -> alkaline urine -> MgNH4PO4 precipitation. These form staghorn calculi.',
            "distractors_rationale": {
                'A': 'Hyperoxaluria causes calcium oxalate stones.',
                'B': 'Hypercalciuria causes calcium stones.',
                'D': 'Type 1 RTA causes calcium phosphate stones (alkaline urine).',
                'E': 'Cystinuria causes cystine stones (hexagonal, radiolucent).',
            },
            "educational_objective": 'Identify the association between urease-producing UTIs and struvite stones.',
            "major_takeaway": 'Struvite/staghorn stones = urease-positive UTI (Proteus, Klebsiella). Alkaline urine -> MgNH4PO4. Treatment: complete stone removal + antibiotics.',
        }
    },
    {
        "stem": 'A 24-year-old woman presents with fatigue, joint pain, facial rash. UA: RBC casts, 3+ protein. Cr 2.1. ANA+, anti-dsDNA+. Renal biopsy: diffuse proliferative GN with wire-loop lesions. Most appropriate initial treatment?',
        "system": QuestionSystem.NEPHROLOGY,
        "discipline": QuestionDiscipline.IMMUNOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'High-dose oral prednisone alone', "order": 1},
            {"label": 'B', "text": 'Hydroxychloroquine and NSAIDs', "order": 2},
            {"label": 'C', "text": 'Rituximab monotherapy', "order": 3},
            {"label": 'D', "text": 'Mycophenolate mofetil as maintenance therapy', "order": 4},
            {"label": 'E', "text": 'High-dose IV corticosteroids (pulse) followed by mycophenolate mofetil or cyclophosphamide', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Class IV lupus nephritis with active disease requires aggressive immunosuppression: pulse IV methylprednisolone (500-1000 mg/day x3) followed by PO steroids plus MMF or IV cyclophosphamide as induction.',
            "distractors_rationale": {
                'A': 'Oral prednisone alone is insufficient for severe proliferative lupus nephritis.',
                'B': 'Hydroxychloroquine and NSAIDs are for mild SLE without major organ involvement.',
                'C': 'Rituximab is for refractory cases, not first-line induction.',
                'D': 'MMF as maintenance is correct for after induction, but initial induction requires pulse steroids plus MMF or cyclophosphamide.',
            },
            "educational_objective": 'Select appropriate induction therapy for class IV lupus nephritis.',
            "major_takeaway": 'Class IV lupus nephritis: pulse IV steroids -> PO steroids + MMF (or cyclophosphamide) for induction. Then MMF or azathioprine for maintenance.',
        }
    },
    {
        "stem": 'A 60-year-old man with diabetes and HTN presents with Cr 2.8 (baseline 1.0) 3 days after coronary angiography. UA: muddy brown granular casts. Urine Na 60, FENa > 3%. Most likely diagnosis?',
        "system": QuestionSystem.NEPHROLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'A',
        "options": [
            {"label": 'A', "text": 'Acute tubular necrosis from contrast-induced nephropathy', "order": 1},
            {"label": 'B', "text": 'Prerenal azotemia from contrast-induced diuresis', "order": 2},
            {"label": 'C', "text": 'Cholesterol embolization syndrome', "order": 3},
            {"label": 'D', "text": 'Acute interstitial nephritis from contrast dye', "order": 4},
            {"label": 'E', "text": 'Postrenal AKI from contrast-induced nephropathy', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Contrast-induced AKI presents as ATN 24-72 hours post-contrast. Pathogenesis: direct tubular toxicity and renal vasoconstriction. Muddy brown granular casts and FENa > 2% are hallmarks of ATN.',
            "distractors_rationale": {
                'B': 'Prerenal azotemia has FENa < 1% and no muddy brown casts.',
                'C': 'Cholesterol embolization: weeks after angiography, livedo reticularis, eosinophilia.',
                'D': 'Contrast does not typically cause AIN.',
                'E': 'Postrenal AKI shows hydronephrosis.',
            },
            "educational_objective": 'Differentiate contrast-induced ATN from other causes of AKI after angiography.',
            "major_takeaway": 'Contrast-induced ATN: 24-72h post-contrast, muddy brown casts, FENa > 2%. Prevention: hydration, minimize contrast, hold nephrotoxins.',
        }
    },
    # ========================================================================
    # Endocrinology (7 questions)
    # ========================================================================
    {
        "stem": 'A 55-year-old woman presents with heat intolerance, palpitations, weight loss, and exophthalmos. HR 110. Diffusely enlarged nontender thyroid. TSH < 0.01, free T4 3.5, T3 400. Most likely pathophysiologic mechanism?',
        "system": QuestionSystem.ENDOCRINOLOGY,
        "discipline": QuestionDiscipline.IMMUNOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'TSH-secreting pituitary adenoma', "order": 1},
            {"label": 'B', "text": 'IgG antibodies stimulating the TSH receptor', "order": 2},
            {"label": 'C', "text": 'Inflammation of thyroid releasing preformed hormone', "order": 3},
            {"label": 'D', "text": 'Autonomous T4 production by solitary nodule', "order": 4},
            {"label": 'E', "text": 'Increased peripheral conversion of T4 to T3', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Graves disease is autoimmune, caused by TSI (IgG antibodies) that activate the TSH receptor, leading to unregulated thyroid hormone production. Features: diffuse goiter, exophthalmos, pretibial myxedema, acropachy.',
            "distractors_rationale": {
                'A': 'TSH-secreting adenoma has inappropriately normal/elevated TSH with high T4/T3.',
                'C': 'Thyroiditis causes release of stored hormone but is typically painful, no exophthalmos.',
                'D': 'Toxic adenoma presents with solitary nodule, no eye findings.',
                'E': 'Increased T4-to-T3 conversion occurs in amiodarone use or sick euthyroid.',
            },
            "educational_objective": 'Explain the autoimmune pathogenesis of Graves disease.',
            "major_takeaway": 'Graves: TSI (anti-TSH receptor antibodies) -> unregulated thyroid hormone -> hyperthyroidism + goiter + exophthalmos + pretibial myxedema.',
        }
    },
    {
        "stem": 'A 62-year-old man with type 2 diabetes presents with confusion, nausea, abdominal pain. Noncompliant with insulin for 3 days. HR 110, BP 90/60. Breath has fruity odor. Glucose 650, pH 7.0, HCO3 8, AG 24, ketones positive. Most appropriate initial fluid?',
        "system": QuestionSystem.ENDOCRINOLOGY,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'D5 0.45% NS at 250 mL/hour', "order": 1},
            {"label": 'B', "text": '3% hypertonic saline bolus then 0.9% NS', "order": 2},
            {"label": 'C', "text": '1 L 0.9% NS bolus, repeat if needed, then 500-1000 mL/hour', "order": 3},
            {"label": 'D', "text": "Lactated Ringer's at 150 mL/hour", "order": 4},
            {"label": 'E', "text": '0.45% NS at 300 mL/hour', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'DKA has fluid deficit of 5-10 L. Initial resuscitation: 1-2 L isotonic 0.9% NS over first hour, then 500-1000 mL/hour. Fluid expansion improves perfusion, dilutes glucose, increases renal excretion.',
            "distractors_rationale": {
                'A': 'D5 withheld until glucose < 200-250 to avoid hyperglycemia.',
                'B': 'Hypertonic saline for symptomatic hyponatremia, not DKA.',
                'D': 'LR is not standard for DKA; NS is preferred.',
                'E': 'Half-normal is hypotonic, not appropriate for initial resuscitation in hypovolemia.',
            },
            "educational_objective": 'Outline initial fluid resuscitation strategy for DKA.',
            "major_takeaway": 'DKA: 1-2 L NS bolus first hour, then 500-1000 mL/hr NS. Insulin 0.1 U/kg IV bolus then 0.1 U/kg/hr. Add D5 when glucose < 200-250.',
        }
    },
    {
        "stem": 'A 35-year-old woman presents with fatigue, weight gain, cold intolerance, constipation for 6 months. Dry skin, delayed reflexes. TSH 25, free T4 0.5. Anti-TPO antibodies positive. Most appropriate treatment?',
        "system": QuestionSystem.ENDOCRINOLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Methimazole', "order": 1},
            {"label": 'B', "text": 'Radioactive iodine ablation', "order": 2},
            {"label": 'C', "text": 'Propranolol for symptom control only', "order": 3},
            {"label": 'D', "text": 'Prednisone', "order": 4},
            {"label": 'E', "text": 'Levothyroxine replacement therapy', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Hashimoto thyroiditis causing overt primary hypothyroidism requires levothyroxine (synthetic T4). Starting dose 1.6 mcg/kg/day, titrated to normalize TSH. Start low in elderly or with CAD.',
            "distractors_rationale": {
                'A': 'Methimazole is antithyroid for hyperthyroidism.',
                'B': 'RAI is for Graves disease or toxic nodules.',
                'C': 'Propranolol controls hyperthyroid symptoms, not hypothyroidism.',
                'D': 'Prednisone for severe Graves ophthalmopathy or subacute thyroiditis.',
            },
            "educational_objective": 'Prescribe appropriate replacement therapy for primary hypothyroidism.',
            "major_takeaway": 'Primary hypothyroidism (Hashimoto): levothyroxine 1.6 mcg/kg/day. Goal TSH in reference range. Monitor TSH 6-8 weeks after dose change.',
        }
    },
    {
        "stem": 'A 45-year-old woman presents with recurrent nephrolithiasis, bone pain, depression. Ca 11.2, PO4 2.2, PTH 120 (normal 10-65), 25-OH-D 25. Most likely diagnosis?',
        "system": QuestionSystem.ENDOCRINOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Familial hypocalciuric hypercalcemia', "order": 1},
            {"label": 'B', "text": 'Primary hyperparathyroidism', "order": 2},
            {"label": 'C', "text": 'Malignancy-associated hypercalcemia', "order": 3},
            {"label": 'D', "text": 'Sarcoidosis', "order": 4},
            {"label": 'E', "text": 'Vitamin D intoxication', "order": 5},
        ],
        "explanation": {
            "correct_rationale": "Primary hyperparathyroidism: hypercalcemia, hypophosphatemia, elevated PTH. Most common cause: solitary parathyroid adenoma (80%). 'Stones, bones, groans, psychiatric overtones.'",
            "distractors_rationale": {
                'A': 'FHH: hypercalcemia, low urine calcium, inappropriately normal PTH. Benign, no surgery.',
                'C': 'Malignancy: elevated calcium but suppressed PTH (PTHrP).',
                'D': 'Sarcoidosis: increased 1,25-vitamin D from granulomas, suppressed PTH.',
                'E': 'Vitamin D toxicity: suppressed PTH, elevated 25-OH-D.',
            },
            "educational_objective": 'Differentiate primary hyperparathyroidism from other causes of hypercalcemia.',
            "major_takeaway": 'Hypercalcemia + elevated PTH = primary hyperparathyroidism. Hypercalcemia + suppressed PTH = malignancy (PTHrP), sarcoidosis (1,25-D), or vitamin D toxicity.',
        }
    },
    {
        "stem": 'A 52-year-old woman presents with episodic HTN, headache, palpitations, diaphoresis. BP 220/120 during episodes. 24h urine: elevated metanephrines. CT: 4 cm left adrenal mass, >20 HU noncontrast. Most appropriate preoperative preparation?',
        "system": QuestionSystem.ENDOCRINOLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'A',
        "options": [
            {"label": 'A', "text": 'Phenoxybenzamine (alpha-blockade) followed by beta-blockade, then surgical resection', "order": 1},
            {"label": 'B', "text": 'Beta-blockade alone for 7 days before surgery', "order": 2},
            {"label": 'C', "text": 'Direct surgical resection since mass < 5 cm', "order": 3},
            {"label": 'D', "text": 'Percutaneous biopsy of adrenal mass before surgery', "order": 4},
            {"label": 'E', "text": 'Start metyrosine to inhibit catecholamine synthesis', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Pheochromocytoma requires preoperative alpha-blockade (phenoxybenzamine) to prevent intraoperative hypertensive crisis. Beta-blockade added AFTER adequate alpha-blockade to control reflex tachycardia. NEVER give beta-blocker first.',
            "distractors_rationale": {
                'B': 'Beta-blockade alone is dangerous -> unopposed alpha stimulation -> hypertensive crisis.',
                'C': 'Preoperative blockade mandatory regardless of tumor size.',
                'D': 'Biopsy contraindicated due to risk of catecholamine storm.',
                'E': 'Metyrosine is adjunctive, not standard first-line pre-op preparation.',
            },
            "educational_objective": 'Outline appropriate preoperative medical management for pheochromocytoma.',
            "major_takeaway": 'Pheochromocytoma pre-op: alpha-blocker FIRST (phenoxybenzamine), THEN beta-blocker. NEVER beta-blocker first. Avoid biopsy.',
        }
    },
    {
        "stem": 'A 28-year-old woman presents with hirsutism, acne, oligomenorrhea, infertility. Acanthosis nigricans. Testosterone 90 (elevated), LH/FSH 3:1, fasting glucose 110. Most likely diagnosis?',
        "system": QuestionSystem.ENDOCRINOLOGY,
        "discipline": QuestionDiscipline.BIOCHEMISTRY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Cushing disease', "order": 1},
            {"label": 'B', "text": 'Congenital adrenal hyperplasia (21-hydroxylase deficiency)', "order": 2},
            {"label": 'C', "text": 'Androgen-secreting ovarian tumor', "order": 3},
            {"label": 'D', "text": 'Polycystic ovary syndrome', "order": 4},
            {"label": 'E', "text": 'Hypothyroidism', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'PCOS by Rotterdam criteria: (1) clinical/biochemical hyperandrogenism, (2) oligo-anovulation, (3) polycystic ovaries (2 of 3). Acanthosis indicates insulin resistance. Elevated LH/FSH > 2 supports diagnosis.',
            "distractors_rationale": {
                'A': 'Cushing: moon face, buffalo hump, striae, hypercortisolism.',
                'B': 'CAH: virilization since birth, salt-wasting, elevated 17-hydroxyprogesterone.',
                'C': 'Androgen-secreting tumor: rapid-onset severe hyperandrogenism.',
                'E': 'Hypothyroidism can cause menstrual irregularities but not hirsutism or elevated LH/FSH.',
            },
            "educational_objective": 'Apply diagnostic criteria for PCOS.',
            "major_takeaway": 'PCOS: hyperandrogenism + oligo-anovulation + polycystic ovaries (2 of 3). Associated with insulin resistance. First-line: lifestyle modification + OCPs (if not seeking pregnancy).',
        }
    },
    {
        "stem": 'A 22-year-old man with type 1 diabetes presents with confusion after taking insulin but not eating. Glucose 45. Which counterregulatory hormones would be elevated?',
        "system": QuestionSystem.ENDOCRINOLOGY,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Insulin', "order": 1},
            {"label": 'B', "text": 'Glucagon, epinephrine, cortisol, and growth hormone', "order": 2},
            {"label": 'C', "text": 'T3 and T4', "order": 3},
            {"label": 'D', "text": 'Aldosterone and ADH', "order": 4},
            {"label": 'E', "text": 'PTH and calcitonin', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Hypoglycemia triggers counterregulatory response: glucagon (first, glycogenolysis/gluconeogenesis), epinephrine (second, glycogenolysis/lipolysis), cortisol and GH (sustained). Type 1 diabetics often lose glucagon response -> increased hypoglycemia risk.',
            "distractors_rationale": {
                'A': 'Insulin decreases glucose and would be suppressed during hypoglycemia.',
                'C': 'T3/T4 increase BMR but are not acute counterregulatory hormones.',
                'D': 'Aldosterone/ADH regulate volume and osmolality.',
                'E': 'PTH/calcitonin regulate calcium homeostasis.',
            },
            "educational_objective": 'Describe the counterregulatory hormone response to hypoglycemia.',
            "major_takeaway": 'Hypoglycemia -> glucagon (first), epinephrine (second), cortisol/GH (sustained). Type 1 diabetics often lose glucagon response -> high risk of severe hypoglycemia.',
        }
    },
    # ========================================================================
    # Neurology (7 questions)
    # ========================================================================
    {
        "stem": 'A 65-year-old man with atrial fibrillation presents with acute right hemiparesis and aphasia starting 2 hours ago. CT head no hemorrhage. NIHSS 14. Which is the most appropriate management?',
        "system": QuestionSystem.NEUROLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Start aspirin 325 mg and observe for 24 hours', "order": 1},
            {"label": 'B', "text": 'IV alteplase after confirming BP < 185/110 and no contraindications', "order": 2},
            {"label": 'C', "text": 'Start heparin infusion for atrial fibrillation', "order": 3},
            {"label": 'D', "text": 'IV alteplase and prepare for mechanical thrombectomy given likely large vessel occlusion', "order": 4},
            {"label": 'E', "text": 'Obtain MRI brain before making any treatment decisions', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Acute ischemic stroke within 4.5h window: IV alteplase within 60 min of arrival. High NIHSS and atrial fibrillation suggest LVO -> emergent CTA and mechanical thrombectomy if eligible (within 24h).',
            "distractors_rationale": {
                'A': 'Aspirin alone is insufficient for acute ischemic stroke with disabling deficits.',
                'B': 'IV alteplase is appropriate, but the best answer includes consideration of thrombectomy.',
                'C': 'Heparin is not recommended due to bleeding risk and lack of benefit.',
                'E': 'CT without contrast rules out hemorrhage; MRI should not delay treatment.',
            },
            "educational_objective": 'Select appropriate acute reperfusion therapy for ischemic stroke.',
            "major_takeaway": 'Acute ischemic stroke: IV alteplase within 4.5h (after ruling out hemorrhage). CTA for LVO -> mechanical thrombectomy within 24h if eligible.',
        }
    },
    {
        "stem": 'A 30-year-old woman presents with episodic severe headaches preceded by visual aura (flashing lights, scotomas). Unilateral throbbing headache with nausea, photophobia, phonophobia. Which medication is most appropriate for acute treatment?',
        "system": QuestionSystem.NEUROLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Sumatriptan daily for prevention', "order": 1},
            {"label": 'B', "text": 'Sumatriptan or rizatriptan at onset of headache', "order": 2},
            {"label": 'C', "text": 'Topiramate', "order": 3},
            {"label": 'D', "text": 'Butalbital-acetaminophen-caffeine', "order": 4},
            {"label": 'E', "text": 'Propranolol', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Migraine with aura is treated acutely with triptans (5-HT1B/1D agonists), which cause cranial vasoconstriction and inhibit trigeminal activation. Most effective when taken early. Contraindications: uncontrolled HTN, CAD, hemiplegic migraine.',
            "distractors_rationale": {
                'A': 'Sumatriptan is for acute treatment, not daily prevention (risk of MOH).',
                'C': 'Topiramate is for migraine prophylaxis, not acute.',
                'D': 'Butalbital combinations discouraged due to MOH risk and sedation.',
                'E': 'Propranolol is for migraine prevention, not acute treatment.',
            },
            "educational_objective": 'Select appropriate acute pharmacotherapy for migraine with aura.',
            "major_takeaway": 'Acute migraine: triptans (sumatriptan, rizatriptan) + NSAIDs + antiemetics. Prevention: beta-blockers, topiramate, amitriptyline, CGRP antagonists.',
        }
    },
    {
        "stem": 'A 72-year-old man presents with progressive memory loss, word-finding difficulty, getting lost over 2 years. MMSE 22/30. MRI shows generalized cortical atrophy, especially medial temporal lobe and hippocampus. Which pathologic finding is most likely?',
        "system": QuestionSystem.NEUROLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Lewy bodies in substantia nigra', "order": 1},
            {"label": 'B', "text": 'Pick bodies and ballooned neurons', "order": 2},
            {"label": 'C', "text": 'Multifocal lacunar infarcts', "order": 3},
            {"label": 'D', "text": 'Amyloid plaques and neurofibrillary tangles', "order": 4},
            {"label": 'E', "text": 'Prion protein deposition and spongiform change', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Alzheimer disease: extracellular beta-amyloid plaques and intracellular neurofibrillary tangles (hyperphosphorylated tau). Medial temporal/hippocampal atrophy on MRI. Progressive memory loss is hallmark.',
            "distractors_rationale": {
                'A': 'Lewy bodies in substantia nigra -> Parkinson disease or DLB (fluctuating cognition, hallucinations, parkinsonism).',
                'B': 'Pick bodies -> frontotemporal dementia (behavioral/personality changes).',
                'C': 'Lacunar infarcts -> vascular dementia (stepwise decline, stroke history).',
                'E': 'Prion disease -> CJD (rapidly progressive dementia with myoclonus).',
            },
            "educational_objective": 'Identify neuropathologic findings of Alzheimer disease.',
            "major_takeaway": 'Alzheimer: beta-amyloid plaques + neurofibrillary tangles (tau). Hippocampal atrophy on MRI. Risk: age, APOE e4. Treatment: cholinesterase inhibitors (donepezil), memantine.',
        }
    },
    {
        "stem": "A 35-year-old woman presents with acute 'worst headache of life,' neck stiffness, photophobia. CT head shows subarachnoid hemorrhage. Most likely underlying cause?",
        "system": QuestionSystem.NEUROLOGY,
        "discipline": QuestionDiscipline.ANATOMY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Hypertensive hemorrhage in basal ganglia', "order": 1},
            {"label": 'B', "text": 'Arteriovenous malformation rupture', "order": 2},
            {"label": 'C', "text": 'Ruptured saccular (berry) aneurysm in circle of Willis', "order": 3},
            {"label": 'D', "text": 'Cerebral amyloid angiopathy', "order": 4},
            {"label": 'E', "text": 'Cavernous hemangioma', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Non-traumatic SAH in young/middle-aged adults is most commonly from ruptured saccular aneurysm at circle of Willis branch points. Most common locations: ACom, PCom, MCA bifurcation.',
            "distractors_rationale": {
                'A': 'Hypertensive hemorrhage causes intraparenchymal, not subarachnoid, hemorrhage.',
                'B': 'AVM rupture can cause SAH but is less common.',
                'D': 'Amyloid angiopathy causes lobar intraparenchymal hemorrhage in elderly.',
                'E': 'Cavernous hemangiomas typically cause seizures or focal deficits.',
            },
            "educational_objective": 'Identify the most common cause of non-traumatic SAH.',
            "major_takeaway": 'SAH in young/middle-aged: saccular aneurysm rupture at circle of Willis. Risk: smoking, HTN, Ehlers-Danlos, ADPKD. Treatment: clipping or coiling.',
        }
    },
    {
        "stem": 'A 40-year-old woman presents with ascending weakness from legs to arms over 5 days, 2 weeks after diarrheal illness. Decreased DTRs, distal sensory loss. CSF: elevated protein, normal cell count. Most likely diagnosis?',
        "system": QuestionSystem.NEUROLOGY,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Botulism', "order": 1},
            {"label": 'B', "text": 'Tick paralysis', "order": 2},
            {"label": 'C', "text": 'Myasthenia gravis', "order": 3},
            {"label": 'D', "text": 'Spinal cord compression', "order": 4},
            {"label": 'E', "text": 'Guillain-Barre syndrome (AIDP)', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'GBS: acute immune-mediated polyneuropathy triggered by infection (Campylobacter jejuni, CMV, EBV, Mycoplasma). Ascending flaccid paralysis, areflexia, albuminocytologic dissociation (elevated protein, normal cells).',
            "distractors_rationale": {
                'A': 'Botulism: descending paralysis, cranial nerve palsies, anticholinergic symptoms.',
                'B': 'Tick paralysis: ascending paralysis resolving after tick removal, no CSF abnormalities.',
                'C': 'MG: fluctuating weakness, ptosis, diplopia, no sensory loss.',
                'D': 'Spinal cord compression: UMN signs (hyperreflexia, spasticity), sensory level.',
            },
            "educational_objective": 'Differentiate GBS from other causes of acute flaccid paralysis.',
            "major_takeaway": 'GBS: ascending paralysis + areflexia + albuminocytologic dissociation. Campylobacter jejuni trigger -> AMAN variant. Treatment: IVIG or plasmapheresis.',
        }
    },
    {
        "stem": 'A 60-year-old man with Parkinson disease on carbidopa-levodopa presents with involuntary writhing movements of face, neck, and limbs. Which best describes the pathogenesis?',
        "system": QuestionSystem.NEUROLOGY,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Progressive degeneration of dopaminergic neurons in substantia nigra pars compacta', "order": 1},
            {"label": 'B', "text": 'Overactivity of subthalamic nucleus due to loss of dopaminergic inhibition', "order": 2},
            {"label": 'C', "text": 'Cholinergic excess in striatum from anticholinergic withdrawal', "order": 3},
            {"label": 'D', "text": 'Levodopa-induced dyskinesias from chronic pulsatile dopamine receptor stimulation', "order": 4},
            {"label": 'E', "text": 'Serotonin syndrome from levodopa-drug interaction', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Levodopa-induced dyskinesias result from pulsatile, non-physiologic striatal dopamine receptor stimulation. These choreoathetoid movements occur at peak-dose or wearing-off. Management: adjust levodopa, add amantadine, or continuous dopaminergic stimulation.',
            "distractors_rationale": {
                'A': 'SNpc degeneration is the pathology of Parkinson itself, not dyskinesias.',
                'B': 'STN overactivity contributes to hypokinetic symptoms of PD.',
                'C': 'Cholinergic excess does not explain levodopa-induced dyskinesias.',
                'E': 'Serotonin syndrome: confusion, hyperthermia, clonus, not isolated chorea.',
            },
            "educational_objective": 'Explain pathogenesis of levodopa-induced dyskinesias.',
            "major_takeaway": 'Levodopa-induced dyskinesias: chronic pulsatile dopaminergic stimulation -> abnormal motor patterns. Treatment: amantadine, adjust levodopa, consider DBS.',
        }
    },
    {
        "stem": 'A 28-year-old woman presents with double vision and leg weakness that worsens later in the day. Ptosis worsens with upward gaze, proximal weakness improves with rest. Repetitive nerve stimulation shows decremental response. Which antibodies are most likely positive?',
        "system": QuestionSystem.NEUROLOGY,
        "discipline": QuestionDiscipline.IMMUNOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'A',
        "options": [
            {"label": 'A', "text": 'Acetylcholine receptor antibodies', "order": 1},
            {"label": 'B', "text": 'Voltage-gated calcium channel antibodies', "order": 2},
            {"label": 'C', "text": 'Anti-MuSK antibodies', "order": 3},
            {"label": 'D', "text": 'Anti-GQ1b antibodies', "order": 4},
            {"label": 'E', "text": 'Anti-Hu antibodies', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Myasthenia gravis: autoantibodies against AChR (85-90%) at NMJ. Fatigable weakness (ptosis, diplopia, bulbar, proximal limbs) worse with use, improves with rest. Decremental response on RNS. Treatment: pyridostigmine, corticosteroids, thymectomy.',
            "distractors_rationale": {
                'B': 'VGCC antibodies -> Lambert-Eaton (improves with use, incremental response).',
                'C': 'Anti-MuSK in 5-10% seronegative MG, often bulbar predominant.',
                'D': 'Anti-GQ1b -> Miller Fisher syndrome (ataxia, areflexia, ophthalmoplegia).',
                'E': 'Anti-Hu -> paraneoplastic encephalomyelitis/sensory neuronopathy (SCLC).',
            },
            "educational_objective": 'Identify the autoantibody associated with myasthenia gravis.',
            "major_takeaway": 'MG: anti-AChR antibodies -> fatigable weakness. Decremental response on EMG. Treatment: pyridostigmine, steroids, thymectomy (if thymoma).',
        }
    },
    # ========================================================================
    # Psychiatry (7 questions)
    # ========================================================================
    {
        "stem": 'A 25-year-old woman presents with 3-week elevated mood, decreased need for sleep, increased goal-directed activity, rapid speech, grandiosity, excessive spending. Three prior similar episodes. Which is the most appropriate long-term maintenance therapy?',
        "system": QuestionSystem.PSYCHIATRY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Fluoxetine alone', "order": 1},
            {"label": 'B', "text": 'Quetiapine as needed for acute episodes', "order": 2},
            {"label": 'C', "text": 'Lithium or valproate maintenance therapy', "order": 3},
            {"label": 'D', "text": 'Buspirone', "order": 4},
            {"label": 'E', "text": 'Electroconvulsive therapy', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Bipolar I disorder requires mood stabilizer maintenance (lithium, valproate, lamotrigine) to prevent recurrence. Lithium is gold standard, reduces suicide risk. Antidepressant monotherapy is contraindicated (can trigger mania).',
            "distractors_rationale": {
                'A': 'SSRI monotherapy can trigger manic episodes in bipolar disorder.',
                'B': 'Atypical antipsychotics for acute mania, not first-line long-term monotherapy.',
                'D': 'Buspirone is an anxiolytic with no role in bipolar maintenance.',
                'E': 'ECT for severe treatment-resistant mania, catatonia, not first-line maintenance.',
            },
            "educational_objective": 'Select appropriate maintenance pharmacotherapy for bipolar I disorder.',
            "major_takeaway": 'Bipolar I: acute mania -> mood stabilizer (lithium/valproate) +/- antipsychotic. Maintenance: lithium (reduces suicide risk), valproate, lamotrigine. Avoid antidepressant monotherapy.',
        }
    },
    {
        "stem": "A 32-year-old woman presents with excessive worry about multiple life circumstances for 8 months. Difficulty concentrating, fatigue, irritability, muscle tension, sleep difficulty. Feels 'on edge' most days. Most likely diagnosis?",
        "system": QuestionSystem.PSYCHIATRY,
        "discipline": QuestionDiscipline.BEHAVIORAL_SCIENCE,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Panic disorder', "order": 1},
            {"label": 'B', "text": 'Generalized anxiety disorder', "order": 2},
            {"label": 'C', "text": 'Social anxiety disorder', "order": 3},
            {"label": 'D', "text": 'Post-traumatic stress disorder', "order": 4},
            {"label": 'E', "text": 'Obsessive-compulsive disorder', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'GAD: excessive uncontrollable worry for >= 6 months + 3 of: restlessness, fatigue, poor concentration, irritability, muscle tension, sleep disturbance. Unlike panic disorder, no discrete panic attacks. First-line: SSRI/SNRI + CBT.',
            "distractors_rationale": {
                'A': 'Panic disorder: recurrent unexpected panic attacks and fear of future attacks.',
                'C': 'Social anxiety: fear of social situations with performance concerns.',
                'D': 'PTSD: follows traumatic event with re-experiencing, avoidance, hyperarousal.',
                'E': 'OCD: obsessions and compulsions.',
            },
            "educational_objective": 'Differentiate GAD from other anxiety disorders using DSM-5 criteria.',
            "major_takeaway": 'GAD: chronic worry >= 6 months + 3/6 associated symptoms. First-line: SSRI/SNRI + CBT.',
        }
    },
    {
        "stem": 'A 19-year-old college student found responding to internal stimuli and believing FBI is following him. Disorganized speech, poor hygiene. Symptoms for 3 months. Most likely diagnosis?',
        "system": QuestionSystem.PSYCHIATRY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Brief psychotic disorder', "order": 1},
            {"label": 'B', "text": 'Substance-induced psychotic disorder', "order": 2},
            {"label": 'C', "text": 'Schizophreniform disorder', "order": 3},
            {"label": 'D', "text": 'Schizophrenia', "order": 4},
            {"label": 'E', "text": 'Delusional disorder', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Schizophrenia: >= 2 of 5 core symptoms (delusions, hallucinations, disorganized speech, disorganized/catatonic behavior, negative symptoms) for >= 6 months. Presenting symptoms with 3-month duration meet criteria when prodromal/residual phases included.',
            "distractors_rationale": {
                'A': 'Brief psychotic: duration < 1 month.',
                'B': 'No substance use mentioned.',
                'C': 'Schizophreniform: 1-6 months; borderline but total duration > 6 months for schizophrenia.',
                'E': 'Delusional disorder: non-bizarre delusions without prominent hallucinations or disorganized speech.',
            },
            "educational_objective": 'Apply DSM-5 criteria to differentiate schizophrenia spectrum disorders by duration.',
            "major_takeaway": 'Schizophrenia: >= 2 positive/negative symptoms for >= 6 months + functional decline. Brief psychotic: < 1 month. Schizophreniform: 1-6 months.',
        }
    },
    {
        "stem": 'A 28-year-old woman presents with 2-month depressed mood, anhedonia, low energy, worthlessness, suicidal ideation without plan. Poor appetite, early morning awakening. No mania/psychosis. Most appropriate first-line pharmacotherapy?',
        "system": QuestionSystem.PSYCHIATRY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Mirtazapine 15 mg at bedtime', "order": 1},
            {"label": 'B', "text": 'Bupropion 150 mg twice daily', "order": 2},
            {"label": 'C', "text": 'Venlafaxine XR 75 mg daily', "order": 3},
            {"label": 'D', "text": 'Tranylcypromine 10 mg twice daily', "order": 4},
            {"label": 'E', "text": 'Escitalopram 10 mg daily', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'MDD first-line treatment: SSRIs (escitalopram, sertraline, fluoxetine) or SNRIs due to favorable side effect profile and safety. Escitalopram is well-tolerated with minimal drug interactions. Full effect in 4-6 weeks. CBT combination is gold standard.',
            "distractors_rationale": {
                'A': 'Mirtazapine effective but causes sedation and weight gain; not first-line.',
                'B': 'Bupropion (NDRI) effective but seizure risk; can worsen anxiety.',
                'C': 'Venlafaxine (SNRI) effective but higher side effect burden and withdrawal syndrome.',
                'D': 'MAOIs reserved for treatment-resistant depression due to dietary restrictions.',
            },
            "educational_objective": 'Select first-line pharmacotherapy for MDD.',
            "major_takeaway": 'MDD first-line: SSRI (escitalopram, sertraline) or SNRI. Allow 4-6 weeks for response. Suicidal ideation requires close monitoring and safety planning.',
        }
    },
    {
        "stem": 'A 45-year-old woman with history of childhood sexual abuse presents with intrusive memories, nightmares, avoidance, hypervigilance, exaggerated startle. Which psychotherapy has strongest evidence?',
        "system": QuestionSystem.PSYCHIATRY,
        "discipline": QuestionDiscipline.BEHAVIORAL_SCIENCE,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Classical psychoanalysis', "order": 1},
            {"label": 'B', "text": 'Supportive psychotherapy', "order": 2},
            {"label": 'C', "text": 'Dialectical behavior therapy', "order": 3},
            {"label": 'D', "text": 'Trauma-focused CBT with prolonged exposure', "order": 4},
            {"label": 'E', "text": 'Group therapy with survivors', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'PTSD is treated with trauma-focused psychotherapies: prolonged exposure, cognitive processing therapy, EMDR. These address avoidance and fear extinction. SSRIs (sertraline, paroxetine) are first-line pharmacotherapy.',
            "distractors_rationale": {
                'A': 'Psychoanalysis lacks evidence for PTSD.',
                'B': 'Supportive therapy does not address core PTSD mechanisms (avoidance, fear conditioning).',
                'C': 'DBT is for borderline personality disorder, not PTSD first-line.',
                'E': 'Group therapy helpful but not most evidence-based first-line.',
            },
            "educational_objective": 'Identify most evidence-based psychotherapy for PTSD.',
            "major_takeaway": 'PTSD: trauma-focused CBT (prolonged exposure, cognitive processing therapy) or EMDR. SSRIs first-line pharmacotherapy (sertraline, paroxetine).',
        }
    },
    {
        "stem": 'A 30-year-old woman with borderline personality disorder presents with intense anger, self-cutting, feelings of emptiness after conflict. History of unstable relationships and impulsive spending. Which defense mechanism is she most likely using?',
        "system": QuestionSystem.PSYCHIATRY,
        "discipline": QuestionDiscipline.BEHAVIORAL_SCIENCE,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'A',
        "options": [
            {"label": 'A', "text": 'Splitting', "order": 1},
            {"label": 'B', "text": 'Sublimation', "order": 2},
            {"label": 'C', "text": 'Intellectualization', "order": 3},
            {"label": 'D', "text": 'Reaction formation', "order": 4},
            {"label": 'E', "text": 'Suppression', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Splitting is a primitive defense mechanism in BPD: viewing people/situations as all-good or all-bad, with inability to integrate positive and negative qualities. Leads to idealization and devaluation. BPD features: emotional dysregulation, impulsivity, self-harm, unstable relationships.',
            "distractors_rationale": {
                'B': 'Sublimation (mature): channeling unacceptable impulses into acceptable activities.',
                'C': 'Intellectualization (neurotic): focusing on intellectual details to avoid emotions.',
                'D': 'Reaction formation (neurotic): expressing opposite of unacceptable impulse.',
                'E': 'Suppression (mature): consciously postponing uncomfortable feelings.',
            },
            "educational_objective": 'Identify primitive defense mechanisms in BPD.',
            "major_takeaway": 'BPD -> splitting (all-good/all-bad), acting out, projective identification. Treatment: dialectical behavior therapy (DBT).',
        }
    },
    {
        "stem": 'A 55-year-old man with alcohol use disorder stopped drinking 2 days ago. Presents with tremor, tachycardia, HTN, nausea, visual hallucinations of bugs on walls. HR 120, BP 160/95. Most appropriate pharmacotherapy?',
        "system": QuestionSystem.PSYCHIATRY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Haloperidol for hallucinations', "order": 1},
            {"label": 'B', "text": 'Naltrexone to reduce drinking cravings', "order": 2},
            {"label": 'C', "text": 'Benzodiazepines (lorazepam or chlordiazepoxide) using CIWA protocol', "order": 3},
            {"label": 'D', "text": 'Thiamine (vitamin B1)', "order": 4},
            {"label": 'E', "text": 'Disulfiram to prevent further drinking', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Alcohol withdrawal delirium (DTs) is life-threatening. Benzodiazepines enhance GABA activity, mitigating CNS hyperexcitability from chronic alcohol-induced GABAA downregulation and NMDA upregulation. CIWA protocol guides symptom-triggered dosing.',
            "distractors_rationale": {
                'A': 'Antipsychotics lower seizure threshold, do not address GABA deficiency.',
                'B': 'Naltrexone is for relapse prevention in abstinent patients.',
                'D': 'Thiamine prevents Wernicke but does not treat withdrawal symptoms.',
                'E': 'Disulfiram causes aversive reaction; used for relapse prevention.',
            },
            "educational_objective": 'Manage alcohol withdrawal with appropriate pharmacotherapy.',
            "major_takeaway": 'Alcohol withdrawal -> benzodiazepines (CIWA protocol). Thiamine to prevent Wernicke. Severe (DTs): ICU, high-dose benzodiazepines, monitor for seizures.',
        }
    },
    # ========================================================================
    # Musculoskeletal (7 questions)
    # ========================================================================
    {
        "stem": 'A 72-year-old woman with osteoporosis falls and has severe hip pain, cannot bear weight. Right leg is shortened and externally rotated. Most likely diagnosis?',
        "system": QuestionSystem.MUSCULOSKELETAL,
        "discipline": QuestionDiscipline.ANATOMY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Pelvic fracture', "order": 1},
            {"label": 'B', "text": 'Femoral neck fracture', "order": 2},
            {"label": 'C', "text": 'Hip dislocation', "order": 3},
            {"label": 'D', "text": 'Acetabular fracture', "order": 4},
            {"label": 'E', "text": 'Intertrochanteric fracture', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Femoral neck fracture (intracapsular): severe hip pain, shortened externally rotated leg. Blood supply (medial circumflex femoral artery) at risk -> AVN. Treatment: surgical (pins/screws or arthroplasty).',
            "distractors_rationale": {
                'A': 'Pelvic fracture: pain on pelvic compression, no shortened rotated leg.',
                'C': 'Posterior hip dislocation: shortened, internally rotated leg.',
                'D': 'Acetabular fracture often with hip dislocation.',
                'E': 'Intertrochanteric: similar presentation but better blood supply, lower AVN risk.',
            },
            "educational_objective": 'Differentiate hip fractures based on physical exam findings.',
            "major_takeaway": 'Femoral neck fracture: shortened, externally rotated leg. AVN risk due to disrupted blood supply. Intertrochanteric: similar but better vascularity.',
        }
    },
    {
        "stem": 'A 55-year-old woman presents with bilateral morning stiffness > 1 hour, symmetric MCP/PIP swelling, fatigue for 3 months. RF+, anti-CCP+, ESR 60. Most appropriate first-line DMARD?',
        "system": QuestionSystem.MUSCULOSKELETAL,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Prednisone 60 mg daily', "order": 1},
            {"label": 'B', "text": 'Ibuprofen 800 mg three times daily', "order": 2},
            {"label": 'C', "text": 'Methotrexate 7.5-15 mg weekly with folic acid', "order": 3},
            {"label": 'D', "text": 'Hydroxychloroquine 200 mg twice daily', "order": 4},
            {"label": 'E', "text": 'Methotrexate 15 mg weekly with folic acid, plus consideration of TNF inhibitor if severe', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'RA with moderate-high disease activity: methotrexate is first-line DMARD. It inhibits dihydrofolate reductase with anti-inflammatory adenosine effects. Folic acid reduces side effects. Early combination with TNF inhibitor for poor prognostic factors.',
            "distractors_rationale": {
                'A': 'Prednisone for bridging or flares, not long-term DMARD due to side effects.',
                'B': 'NSAIDs provide symptomatic relief but do not modify disease.',
                'C': 'MTX is first-line but the comprehensive answer includes escalation for severe disease.',
                'D': 'Hydroxychloroquine used for mild RA or in combination, not alone for moderate-severe.',
            },
            "educational_objective": 'Select first-line DMARD therapy for moderate-to-severe RA.',
            "major_takeaway": 'RA: MTX (first-line) + folic acid. Add TNF inhibitor or triple therapy if inadequate response. Treat-to-target approach.',
        }
    },
    {
        "stem": 'A 22-year-old man presents with acute low back pain radiating to right leg with L5 numbness. SLR positive at 40 degrees. MRI: posterolateral herniated nucleus pulposus at L4-L5. Which nerve root is most likely compressed?',
        "system": QuestionSystem.MUSCULOSKELETAL,
        "discipline": QuestionDiscipline.ANATOMY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'L4 nerve root', "order": 1},
            {"label": 'B', "text": 'L3 nerve root', "order": 2},
            {"label": 'C', "text": 'L5 nerve root', "order": 3},
            {"label": 'D', "text": 'S1 nerve root', "order": 4},
            {"label": 'E', "text": 'L2 nerve root', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Posterolateral L4-L5 disc herniation compresses the L5 nerve root (exiting at L4-L5 foramen). L5: foot dorsiflexion (foot drop), hallux extension weakness, numbness over dorsum of foot and great toe.',
            "distractors_rationale": {
                'A': 'L4 nerve root exits at L3-L4, compressed by L3-L4 disc herniation.',
                'B': 'L3 exits at L2-L3.',
                'D': 'S1 exits at L5-S1, compressed by L5-S1 disc (absent ankle jerk, plantar flexion weakness).',
                'E': 'L2 exits at L1-L2.',
            },
            "educational_objective": 'Correlate lumbar disc herniation level with affected nerve root.',
            "major_takeaway": 'L4-L5 disc -> L5 nerve root (foot drop, big toe extension weakness, dorsum foot numbness). L5-S1 disc -> S1 nerve root (absent ankle jerk, plantar flexion weakness).',
        }
    },
    {
        "stem": 'A 35-year-old man presents with acute severe right knee pain and swelling after basketball. Warm, erythematous, swollen. Arthrocentesis: needle-shaped, negatively birefringent crystals. Most appropriate acute treatment?',
        "system": QuestionSystem.MUSCULOSKELETAL,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Allopurinol 300 mg daily', "order": 1},
            {"label": 'B', "text": 'Colchicine 0.6 mg daily for prophylaxis', "order": 2},
            {"label": 'C', "text": 'Intra-articular steroid injection and joint immobilization', "order": 3},
            {"label": 'D', "text": 'NSAIDs (indomethacin/naproxen) or colchicine, intra-articular steroids if contraindicated', "order": 4},
            {"label": 'E', "text": 'IV antibiotics for septic arthritis', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Acute gout (monosodium urate crystals, negatively birefringent): NSAIDs first-line, colchicine if started within 12-24h, or corticosteroids if contraindications. Ice and rest adjunctive.',
            "distractors_rationale": {
                'A': 'Allopurinol is urate-lowering for chronic management; starting during acute flare can worsen it.',
                'B': 'Low-dose colchicine is for prophylaxis during urate-lowering therapy.',
                'C': 'IA steroids effective but immobilization not needed; gentle ROM preferred.',
                'E': 'Septic arthritis: no crystals, positive Gram stain/culture, requires antibiotics and drainage.',
            },
            "educational_objective": 'Select appropriate acute treatment for gouty arthritis.',
            "major_takeaway": 'Acute gout: NSAIDs (first-line), colchicine (early), or corticosteroids. Chronic: urate-lowering (allopurinol, febuxostat).',
        }
    },
    {
        "stem": 'A 65-year-old man presents with acute low back pain after lifting a heavy box. Pain radiates down the posterior left leg to the foot. He has numbness on the lateral aspect of the foot and decreased ankle jerk reflex. Which nerve root is affected?',
        "system": QuestionSystem.MUSCULOSKELETAL,
        "discipline": QuestionDiscipline.ANATOMY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'L3 nerve root', "order": 1},
            {"label": 'B', "text": 'L4 nerve root', "order": 2},
            {"label": 'C', "text": 'L5 nerve root', "order": 3},
            {"label": 'D', "text": 'S1 nerve root', "order": 4},
            {"label": 'E', "text": 'S2 nerve root', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'S1 nerve root compression (most commonly from L5-S1 disc herniation): numbness on lateral foot/ankle, absent ankle jerk reflex, plantar flexion weakness (difficulty standing on tiptoes).',
            "distractors_rationale": {
                'A': 'L3: numbness anterior thigh, weak hip flexion.',
                'B': 'L4: numbness medial leg/shin, weak knee extension, decreased patellar reflex.',
                'C': 'L5: numbness dorsum foot/great toe, weak foot dorsiflexion/hallux extension.',
                'E': 'S2: bowel/bladder dysfunction, not a typical radiculopathy pattern.',
            },
            "educational_objective": 'Identify S1 radiculopathy by physical exam findings.',
            "major_takeaway": 'S1 radiculopathy: lateral foot numbness, absent ankle jerk, plantar flexion weakness. Most commonly from L5-S1 disc herniation.',
        }
    },
    {
        "stem": 'A 28-year-old woman presents with inflammatory low back pain and stiffness for 6 months, improves with exercise but not rest. She has morning stiffness > 1 hour. HLA-B27 positive. X-ray shows sacroiliitis. Which is the most appropriate first-line treatment?',
        "system": QuestionSystem.MUSCULOSKELETAL,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Methotrexate weekly', "order": 1},
            {"label": 'B', "text": 'Oral corticosteroids', "order": 2},
            {"label": 'C', "text": 'Hydroxychloroquine', "order": 3},
            {"label": 'D', "text": 'Tumor necrosis factor inhibitor', "order": 4},
            {"label": 'E', "text": 'NSAIDs (indomethacin) and physical therapy', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Ankylosing spondylitis first-line: NSAIDs (indomethacin) and physical therapy to maintain spinal mobility. If inadequate response, start TNF inhibitors (adalimumab, infliximab). DMARDs like MTX are ineffective for axial disease.',
            "distractors_rationale": {
                'A': 'Methotrexate is ineffective for axial spondyloarthritis.',
                'B': 'Corticosteroids not first-line and can worsen long-term outcomes.',
                'C': 'Hydroxychloroquine is for RA and lupus, not spondyloarthritis.',
                'D': 'TNF inhibitors are second-line after NSAID failure.',
            },
            "educational_objective": 'Select first-line treatment for ankylosing spondylitis.',
            "major_takeaway": 'Ankylosing spondylitis: NSAIDs + PT first-line. TNF inhibitors if inadequate response. MTX ineffective for axial disease.',
        }
    },
    {
        "stem": 'A 58-year-old woman presents with acute onset of severe right knee pain, redness, and swelling. She has had similar episodes in the past. Aspiration shows calcium pyrophosphate crystals (positively birefringent). Which metabolic condition is most commonly associated?',
        "system": QuestionSystem.MUSCULOSKELETAL,
        "discipline": QuestionDiscipline.BIOCHEMISTRY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Gout (hyperuricemia)', "order": 1},
            {"label": 'B', "text": 'Wilson disease', "order": 2},
            {"label": 'C', "text": 'Hemochromatosis (iron overload)', "order": 3},
            {"label": 'D', "text": 'Paget disease of bone', "order": 4},
            {"label": 'E', "text": 'Ochronosis (alkaptonuria)', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Pseudogout (CPPD deposition disease): positively birefringent rhomboid crystals. Associated with primary (idiopathic) or secondary causes: hemochromatosis, hyperparathyroidism, hypomagnesemia, hypothyroidism. Hemochromatosis is classically associated with CPPD in the knee and MCP joints.',
            "distractors_rationale": {
                'A': 'Gout: negatively birefringent needle-shaped monosodium urate crystals.',
                'B': 'Wilson disease (copper) is not associated with CPPD.',
                'D': 'Paget disease is associated with secondary gout, not pseudogout.',
                'E': 'Ochronosis causes darkening of cartilage and osteoarthritis, not pseudogout.',
            },
            "educational_objective": 'Identify metabolic conditions associated with pseudogout (CPPD disease).',
            "major_takeaway": 'Pseudogout: positively birefringent CPPD crystals. Associated with hemochromatosis, hyperparathyroidism, hypothyroidism. Treatment: NSAIDs, colchicine, IA steroids.',
        }
    },
    # ========================================================================
    # Reproductive (7 questions)
    # ========================================================================
    {
        "stem": 'A 32-year-old woman at 34 weeks gestation presents with headache, blurred vision, and epigastric pain. BP 170/110. Urinalysis shows 3+ protein. Platelets 90,000. AST 120, ALT 150. Which of the following is the most appropriate management?',
        "system": QuestionSystem.REPRODUCTIVE,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Start oral labetalol and schedule outpatient follow-up', "order": 1},
            {"label": 'B', "text": 'IV magnesium sulfate, IV labetalol, and immediate delivery', "order": 2},
            {"label": 'C', "text": 'IV hydralazine and observe for 24 hours', "order": 3},
            {"label": 'D', "text": 'Start methyldopa and send home on bed rest', "order": 4},
            {"label": 'E', "text": 'IV magnesium sulfate for seizure prophylaxis, IV labetalol for BP control, and deliver after steroid course if possible', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'This is severe preeclampsia with HELLP syndrome features (thrombocytopenia, elevated LFTs). Management: IV MgSO4 for seizure prophylaxis, IV antihypertensives (labetalol/hydralazine) for BP control, and delivery. Betamethasone for fetal lung maturity if < 34 weeks, but deliver if maternal/fetal instability.',
            "distractors_rationale": {
                'A': 'Severe preeclampsia with HELLP requires hospitalization and delivery.',
                'B': 'Delivery is correct, but the best answer includes steroid course if possible.',
                'C': 'Hydralazine alone is insufficient; MgSO4 needed for seizure prophylaxis.',
                'D': 'Home management is contraindicated in severe preeclampsia.',
            },
            "educational_objective": 'Manage severe preeclampsia with appropriate pharmacotherapy and delivery planning.',
            "major_takeaway": 'Severe preeclampsia/HELLP: IV MgSO4 + IV antihypertensives + delivery. MgSO4 prevents eclampsia. Betamethasone for fetal lung maturity if time allows.',
        }
    },
    {
        "stem": 'A 35-year-old woman presents with pelvic pain and irregular bleeding. Ultrasound shows a 6 cm complex ovarian mass with solid components and septations. CA-125 is elevated. Which tumor marker is most specifically associated with this type of ovarian cancer?',
        "system": QuestionSystem.REPRODUCTIVE,
        "discipline": QuestionDiscipline.BIOCHEMISTRY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'hCG', "order": 1},
            {"label": 'B', "text": 'Alpha-fetoprotein', "order": 2},
            {"label": 'C', "text": 'CEA', "order": 3},
            {"label": 'D', "text": 'CA-125', "order": 4},
            {"label": 'E', "text": 'LDH', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Epithelial ovarian cancer (most common ovarian malignancy) is associated with elevated CA-125. This glycoprotein is used for monitoring treatment response and detecting recurrence, though it lacks specificity (can be elevated in endometriosis, fibroids, peritonitis).',
            "distractors_rationale": {
                'A': 'hCG elevated in gestational trophoblastic disease and germ cell tumors (choriocarcinoma).',
                'B': 'AFP elevated in yolk sac tumors (germ cell).',
                'C': 'CEA elevated in colorectal and some other adenocarcinomas.',
                'E': 'LDH elevated in dysgerminoma and other germ cell tumors.',
            },
            "educational_objective": 'Identify tumor markers associated with ovarian cancer histologic types.',
            "major_takeaway": 'Epithelial ovarian CA: CA-125. Dysgerminoma: LDH. Yolk sac: AFP. Choriocarcinoma: hCG.',
        }
    },
    {
        "stem": 'A 24-year-old sexually active woman presents with vaginal discharge, dysuria, and intermenstrual bleeding. Cervical exam shows mucopurulent discharge and cervical friability. Gram stain shows Gram-negative intracellular diplococci. Which of the following is the most appropriate treatment?',
        "system": QuestionSystem.REPRODUCTIVE,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Azithromycin 1 g PO single dose', "order": 1},
            {"label": 'B', "text": 'Metronidazole 500 mg PO twice daily for 7 days', "order": 2},
            {"label": 'C', "text": 'Ceftriaxone 500 mg IM single dose plus azithromycin 1 g PO single dose', "order": 3},
            {"label": 'D', "text": 'Doxycycline 100 mg PO twice daily for 7 days', "order": 4},
            {"label": 'E', "text": 'Ciprofloxacin 500 mg PO single dose', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'This is Neisseria gonorrhoeae cervicitis (Gram-negative intracellular diplococci). CDC recommends ceftriaxone 500 mg IM plus azithromycin 1 g PO for gonorrhea. C. trachomatis co-infection is common, so azithromycin covers both.',
            "distractors_rationale": {
                'A': 'Azithromycin alone is inadequate for gonorrhea (rising resistance).',
                'B': 'Metronidazole is for bacterial vaginosis and trichomoniasis, not gonorrhea.',
                'D': 'Doxycycline treats chlamydia but not gonorrhea.',
                'E': 'Ciprofloxacin resistance is widespread in gonorrhea.',
            },
            "educational_objective": 'Select appropriate antibiotic therapy for gonococcal cervicitis.',
            "major_takeaway": 'Gonorrhea: ceftriaxone 500 mg IM + azithromycin 1 g PO. Chlamydia: azithromycin 1 g PO or doxycycline 7 days. Treat both empirically.',
        }
    },
    {
        "stem": 'A 22-year-old woman presents with painful menstruation (dysmenorrhea) and pelvic pain. She has been trying to conceive for 6 months without success. Laparoscopy reveals endometrial implants on the ovaries and uterosacral ligaments. Which of the following best describes the pathophysiology?',
        "system": QuestionSystem.REPRODUCTIVE,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Excess estrogen production by ovarian theca cells', "order": 1},
            {"label": 'B', "text": 'Retrograde menstruation with implantation of endometrial tissue on pelvic structures', "order": 2},
            {"label": 'C', "text": 'Metaplasia of coelomic epithelium into endometrial tissue', "order": 3},
            {"label": 'D', "text": 'Lymphatic spread of endometrial cells to pelvic lymph nodes', "order": 4},
            {"label": 'E', "text": 'Autoimmune destruction of endometrial tissue', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Endometriosis is most commonly explained by Sampson theory: retrograde menstruation through fallopian tubes deposits viable endometrial cells on pelvic structures. Associated with dysmenorrhea, dyspareunia, infertility, and chronic pelvic pain.',
            "distractors_rationale": {
                'A': 'Estrogen promotes endometrial growth but is not the primary cause.',
                'C': 'Coelomic metaplasia is an alternative theory but less supported.',
                'D': 'Lymphatic spread is a theory for distant endometriosis but less common.',
                'E': 'Endometriosis is not autoimmune; there is inflammation but not autoantibody-mediated destruction.',
            },
            "educational_objective": 'Explain the pathophysiology of endometriosis.',
            "major_takeaway": 'Endometriosis: retrograde menstruation -> endometrial implants on pelvic structures. Treatment: NSAIDs, OCPs, GnRH agonists, surgery. Infertility common.',
        }
    },
    {
        "stem": 'A 45-year-old woman presents with abnormal uterine bleeding and iron deficiency anemia. Endometrial biopsy shows complex atypical hyperplasia. Which of the following is the most appropriate management?',
        "system": QuestionSystem.REPRODUCTIVE,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Oral contraceptives and observation', "order": 1},
            {"label": 'B', "text": 'Dilation and curettage alone', "order": 2},
            {"label": 'C', "text": 'Levonorgestrel IUD', "order": 3},
            {"label": 'D', "text": 'Total hysterectomy with bilateral salpingo-oophorectomy', "order": 4},
            {"label": 'E', "text": 'Medroxyprogesterone acetate therapy for 6 months', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Complex atypical hyperplasia (endometrial intraepithelial neoplasia) has high risk of concurrent or future endometrial carcinoma (up to 30-40%). For women who have completed childbearing, hysterectomy is standard. Progestin therapy is an option for those wishing to preserve fertility.',
            "distractors_rationale": {
                'A': 'OCPs are inadequate for treating complex atypical hyperplasia.',
                'B': 'D&C provides diagnosis but not definitive treatment.',
                'C': 'LNG-IUS can be used for progestin therapy in women wanting fertility preservation.',
                'E': 'Progestin therapy is an option for fertility preservation, not first-line for all.',
            },
            "educational_objective": 'Determine appropriate management of complex atypical endometrial hyperplasia.',
            "major_takeaway": 'Complex atypical hyperplasia: hysterectomy is definitive. Progestin therapy for fertility preservation with close surveillance. High risk of concurrent endometrial cancer.',
        }
    },
    {
        "stem": 'A 30-year-old woman at 8 weeks gestation presents with vaginal bleeding and pelvic pain. Ultrasound shows a gestational sac in the fallopian tube with fetal cardiac activity. Which of the following is the most appropriate next step?',
        "system": QuestionSystem.REPRODUCTIVE,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Administer methotrexate 50 mg/m2 IM', "order": 1},
            {"label": 'B', "text": 'Schedule for salpingostomy next week', "order": 2},
            {"label": 'C', "text": 'Start misoprostol for medical abortion', "order": 3},
            {"label": 'D', "text": 'Obtain serial hCG levels weekly', "order": 4},
            {"label": 'E', "text": 'Perform laparoscopic salpingectomy or salpingostomy', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Ectopic pregnancy with fetal cardiac activity and high hCG is a relative contraindication to methotrexate therapy (higher failure rate). Surgical management (laparoscopic salpingectomy or salpingostomy) is indicated. Methotrexate is preferred for unruptured ectopic without cardiac activity, low hCG, and reliable follow-up.',
            "distractors_rationale": {
                'A': 'Methotrexate has higher failure rate with fetal cardiac activity and high hCG.',
                'B': 'Surgery should be performed urgently, not delayed a week, given risk of rupture.',
                'C': 'Misoprostol is for termination of intrauterine pregnancy, not ectopic.',
                'D': 'Serial hCG monitoring without intervention is inappropriate with fetal cardiac activity.',
            },
            "educational_objective": 'Select management for ectopic pregnancy based on clinical factors.',
            "major_takeaway": 'Ectopic pregnancy: if ruptured or fetal cardiac activity +/- high hCG -> surgical. If unruptured, low hCG, no cardiac activity, reliable patient -> methotrexate.',
        }
    },
    {
        "stem": 'A 28-year-old woman presents with hirsutism, deepening voice, and clitoromegaly over 6 months. Testosterone markedly elevated. DHEAS-S normal. Ultrasound shows a 3 cm ovarian mass. Which of the following is the most likely type of ovarian tumor?',
        "system": QuestionSystem.REPRODUCTIVE,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'A',
        "options": [
            {"label": 'A', "text": 'Sertoli-Leydig cell tumor', "order": 1},
            {"label": 'B', "text": 'Granulosa-theca cell tumor', "order": 2},
            {"label": 'C', "text": 'Krukenberg tumor', "order": 3},
            {"label": 'D', "text": 'Mucinous cystadenoma', "order": 4},
            {"label": 'E', "text": 'Teratoma', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Sertoli-Leydig cell tumors are sex cord-stromal tumors that produce androgens, causing virilization (hirsutism, clitoromegaly, deepening voice, male-pattern balding). They are rare and typically benign in most cases. DHEAS-S normal confirms ovarian rather than adrenal source.',
            "distractors_rationale": {
                'B': 'Granulosa-theca tumors produce estrogen, causing precocious puberty or endometrial hyperplasia.',
                'C': 'Krukenberg tumor is a metastatic signet-ring cell carcinoma (usually from stomach) to ovaries.',
                'D': 'Mucinous cystadenoma is a benign epithelial tumor, not hormone-producing.',
                'E': 'Teratomas can contain thyroid tissue (struma ovarii) but do not typically cause virilization.',
            },
            "educational_objective": 'Identify ovarian tumors associated with androgen production.',
            "major_takeaway": 'Sertoli-Leydig cell tumor -> virilization (androgen). Granulosa-theca cell tumor -> estrogen excess. Krukenberg -> metastatic signet-ring from stomach.',
        }
    },
    # ========================================================================
    # Hematology/Oncology (7 questions)
    # ========================================================================
    {
        "stem": 'A 72-year-old man presents with fatigue, pallor, and easy bruising. CBC: Hb 8.5, WBC 2.0, platelets 45,000. Peripheral smear shows pancytopenia with < 5% blasts. Bone marrow biopsy shows marked hypocellularity with fatty replacement. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.HEMATOLOGY_ONCOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Acute myeloid leukemia', "order": 1},
            {"label": 'B', "text": 'Aplastic anemia', "order": 2},
            {"label": 'C', "text": 'Myelodysplastic syndrome', "order": 3},
            {"label": 'D', "text": 'Multiple myeloma', "order": 4},
            {"label": 'E', "text": 'Chronic lymphocytic leukemia', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Aplastic anemia: pancytopenia with hypocellular bone marrow replaced by fat. Can be idiopathic, drug-induced, or due to toxins. < 5% blasts rules out leukemia. Treatment: immunosuppressive therapy (ATG + cyclosporine) or hematopoietic stem cell transplant.',
            "distractors_rationale": {
                'A': 'AML would have > 20% blasts in marrow or blood.',
                'C': 'MDS has hypercellular or normocellular marrow with dysplasia, not hypocellular.',
                'D': 'Multiple myeloma: plasma cell proliferation, lytic lesions, M spike.',
                'E': 'CLL: lymphocytosis, smudge cells on smear.',
            },
            "educational_objective": 'Differentiate aplastic anemia from other causes of pancytopenia.',
            "major_takeaway": 'Aplastic anemia: pancytopenia + hypocellular fatty marrow. Treatment: IS (ATG + cyclosporine) or HSCT. Avoid causative drugs/toxins.',
        }
    },
    {
        "stem": 'A 60-year-old woman presents with a painless, enlarging neck mass over 3 months. On exam, she has firm, matted lymph nodes in the cervical and supraclavicular regions. She reports night sweats and 10-lb weight loss. Excisional biopsy shows Reed-Sternberg cells. Which of the following is the most likely CD antigen profile?',
        "system": QuestionSystem.HEMATOLOGY_ONCOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'CD20+, CD3-, CD10+', "order": 1},
            {"label": 'B', "text": 'CD3+, CD4+, CD8-', "order": 2},
            {"label": 'C', "text": 'CD15+, CD30+, CD20-', "order": 3},
            {"label": 'D', "text": 'CD19+, CD20+, CD5+', "order": 4},
            {"label": 'E', "text": 'CD10+, BCL2+, CD20+', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Classical Hodgkin lymphoma: Reed-Sternberg cells (CD15+, CD30+, CD20-, PAX5 weak+). B symptoms (fever, night sweats, weight loss) are present in about 40%. Nodular sclerosis is the most common subtype. Treatment: ABVD chemotherapy +/- radiation.',
            "distractors_rationale": {
                'A': 'CD20+, CD10+ suggests follicular lymphoma.',
                'B': 'CD3+, CD4+ suggests T-cell lymphoma.',
                'D': 'CD19+, CD20+, CD5+ suggests CLL/small lymphocytic lymphoma.',
                'E': 'CD10+, BCL2+ suggests follicular lymphoma.',
            },
            "educational_objective": 'Identify immunophenotype of Reed-Sternberg cells in Hodgkin lymphoma.',
            "major_takeaway": 'Hodgkin lymphoma: RS cells = CD15+, CD30+, CD20-. B symptoms (fever, night sweats, weight loss) = worse prognosis. Treatment: ABVD.',
        }
    },
    {
        "stem": 'A 68-year-old man with atrial fibrillation on warfarin presents with spontaneous bruising and hematuria. INR is 8.5. He needs urgent surgery for hip fracture. Which of the following is the most appropriate reversal agent?',
        "system": QuestionSystem.HEMATOLOGY_ONCOLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Vitamin K 10 mg IV', "order": 1},
            {"label": 'B', "text": 'Fresh frozen plasma (FFP)', "order": 2},
            {"label": 'C', "text": 'Protamine sulfate', "order": 3},
            {"label": 'D', "text": 'Aminocaproic acid', "order": 4},
            {"label": 'E', "text": 'Four-factor prothrombin complex concentrate (4F-PCC) plus vitamin K', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'For urgent warfarin reversal before surgery: 4F-PCC (Kcentra) provides rapid, complete reversal by replacing vitamin K-dependent factors (II, VII, IX, X). Vitamin K should also be given for sustained reversal, but takes 6-24 hours. FFP is an alternative but requires larger volume and carries infection risk.',
            "distractors_rationale": {
                'A': 'Vitamin K alone takes too long (6-24h) for urgent reversal.',
                'B': 'FFP is effective but requires large volume and has higher reaction risk.',
                'C': 'Protamine reverses heparin, not warfarin.',
                'D': 'Aminocaproic acid is an antifibrinolytic, not a reversal agent.',
            },
            "educational_objective": 'Select appropriate agent for urgent warfarin reversal.',
            "major_takeaway": 'Urgent warfarin reversal: 4F-PCC + vitamin K. Non-urgent: vitamin K alone (PO or IV). Avoid vitamin K in patients who will need to resume anticoagulation soon.',
        }
    },
    {
        "stem": 'A 65-year-old woman presents with fatigue, bone pain, and recurrent infections. Labs: Hb 9.0, Cr 1.8, Ca 11.0. Serum electrophoresis shows an M spike. Skeletal survey shows lytic lesions in the skull and spine. Which of the following is the most appropriate next step in diagnosis?',
        "system": QuestionSystem.HEMATOLOGY_ONCOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'CT-guided bone biopsy of lytic lesion', "order": 1},
            {"label": 'B', "text": 'PET-CT scan for staging', "order": 2},
            {"label": 'C', "text": 'Repeat serum protein electrophoresis in 3 months', "order": 3},
            {"label": 'D', "text": 'Bone marrow aspiration and biopsy with flow cytometry and cytogenetics', "order": 4},
            {"label": 'E', "text": 'Serum cryoglobulin levels', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Multiple myeloma diagnosis requires: (1) clonal plasma cells > 10% on bone marrow biopsy OR biopsy-proven plasmacytoma, (2) CRAB criteria (hyperCalcemia, Renal failure, Anemia, Bone lesions) or myeloma-defining events. Bone marrow biopsy with flow cytometry is essential.',
            "distractors_rationale": {
                'A': 'Lytic lesion biopsy is not necessary and not diagnostic of marrow involvement.',
                'B': 'PET-CT is for staging after confirmed diagnosis, not initial diagnostic step.',
                'C': 'Three-month wait is inappropriate with active CRAB features.',
                'E': 'Cryoglobulins are associated with hepatitis C and vasculitis, not myeloma.',
            },
            "educational_objective": 'Determine appropriate diagnostic workup for multiple myeloma.',
            "major_takeaway": 'Myeloma: M spike + CRAB criteria + > 10% plasma cells on marrow biopsy. Treatment: chemotherapy, proteasome inhibitors, immunomodulators, HSCT.',
        }
    },
    {
        "stem": 'A 35-year-old woman presents with severe fatigue, pallor, and tingling in her hands and feet. She is a strict vegan. Hb 7.5, MCV 120 fL (macrocytic). Serum B12 is 80 pg/mL (low). Which of the following is the most appropriate initial treatment?',
        "system": QuestionSystem.HEMATOLOGY_ONCOLOGY,
        "discipline": QuestionDiscipline.BIOCHEMISTRY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Folic acid 1 mg PO daily', "order": 1},
            {"label": 'B', "text": 'Iron sulfate 325 mg PO daily', "order": 2},
            {"label": 'C', "text": 'Erythropoietin injections', "order": 3},
            {"label": 'D', "text": 'Oral vitamin B12 1000 mcg daily', "order": 4},
            {"label": 'E', "text": 'Vitamin B12 1000 mcg IM monthly', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Vitamin B12 deficiency (due to dietary insufficiency) requires B12 replacement. While oral B12 can work, IM B12 is standard initial treatment to ensure rapid repletion and because many causes (pernicious anemia, malabsorption) require IM. Folate deficiency must be ruled out before giving folic acid alone (can mask B12 deficiency).',
            "distractors_rationale": {
                'A': 'Folic acid alone in B12 deficiency can worsen neurologic symptoms.',
                'B': 'Iron is for iron deficiency (microcytic), not macrocytic anemia.',
                'C': 'Erythropoietin is for anemia of CKD or chronic disease.',
                'D': 'Oral B12 can be used for maintenance once stores repleted, but IM is standard initially.',
            },
            "educational_objective": 'Select appropriate treatment for vitamin B12 deficiency.',
            "major_takeaway": 'B12 deficiency: IM B12 (1000 mcg/month). Macrocytic anemia + neurologic symptoms = B12 until proven otherwise. Always check folate too.',
        }
    },
    {
        "stem": 'A 55-year-old woman with stage III breast cancer (ER+, PR+, HER2-) is being started on tamoxifen. Which of the following is the mechanism of action of this medication?',
        "system": QuestionSystem.HEMATOLOGY_ONCOLOGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Inhibition of aromatase, reducing estrogen production', "order": 1},
            {"label": 'B', "text": 'Inhibition of HER2/neu tyrosine kinase receptor', "order": 2},
            {"label": 'C', "text": 'Cross-linking of DNA strands causing cell death', "order": 3},
            {"label": 'D', "text": 'Selective estrogen receptor modulation (SERM) with antagonist activity in breast tissue', "order": 4},
            {"label": 'E', "text": 'Microtubule stabilization preventing cell division', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Tamoxifen is a selective estrogen receptor modulator (SERM) that acts as an estrogen receptor antagonist in breast tissue while having partial agonist activity in bone, uterus, and liver. It competes with estrogen for receptor binding, inhibiting ER+ breast cancer growth. Risk: endometrial cancer and DVT.',
            "distractors_rationale": {
                'A': 'Aromatase inhibitors (letrozole, anastrozole) reduce estrogen synthesis, used in postmenopausal women.',
                'B': 'Trastuzumab (Herceptin) inhibits HER2, indicated in HER2+ breast cancer.',
                'C': 'Alkylating agents (cyclophosphamide) cross-link DNA.',
                'E': 'Taxanes (paclitaxel, docetaxel) stabilize microtubules.',
            },
            "educational_objective": 'Explain the mechanism of action of tamoxifen.',
            "major_takeaway": 'Tamoxifen: SERM, estrogen antagonist in breast (agonist in bone/uterus). Used for ER+ breast cancer pre- and postmenopausal. Side effects: hot flashes, DVT, endometrial cancer.',
        }
    },
    {
        "stem": 'A 70-year-old man presents with fatigue, weight loss, and left upper quadrant fullness. CBC: WBC 120,000 with predominance of segmented neutrophils, bands, metamyelocytes, and myelocytes. LAP score is low. Which cytogenetic abnormality is most commonly associated?',
        "system": QuestionSystem.HEMATOLOGY_ONCOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 't(9;22) BCR-ABL', "order": 1},
            {"label": 'B', "text": 't(9;22) BCR-ABL leading to Philadelphia chromosome', "order": 2},
            {"label": 'C', "text": 't(15;17) PML-RARA', "order": 3},
            {"label": 'D', "text": 't(8;21) RUNX1-RUNX1T1', "order": 4},
            {"label": 'E', "text": 'Deletion 13q', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'CML is characterized by the Philadelphia chromosome, t(9;22) BCR-ABL fusion gene, which produces a constitutively active tyrosine kinase. The low LAP score helps distinguish CML from leukemoid reaction. Treatment: tyrosine kinase inhibitors (imatinib, dasatinib, nilotinib).',
            "distractors_rationale": {
                'A': 'Same translocation but the full answer includes the Philadelphia chromosome name.',
                'C': 't(15;17) is associated with acute promyelocytic leukemia (APML).',
                'D': 't(8;21) is associated with AML M2.',
                'E': 'Deletion 13q is associated with CLL and multiple myeloma.',
            },
            "educational_objective": 'Identify cytogenetic abnormality in chronic myeloid leukemia.',
            "major_takeaway": 'CML: t(9;22) BCR-ABL (Philadelphia chromosome) -> constitutive tyrosine kinase activity. Low LAP score. Treatment: TKI (imatinib).',
        }
    },
    # ========================================================================
    # Infectious Disease (7 questions)
    # ========================================================================
    {
        "stem": 'A 45-year-old man presents with fever, chills, and productive cough with rusty-colored sputum for 3 days. He has a history of COPD. CXR shows a right lower lobe consolidation. Sputum Gram stain shows Gram-positive diplococci. Which of the following is the most appropriate antibiotic?',
        "system": QuestionSystem.INFECTIOUS_DISEASE,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Azithromycin alone', "order": 1},
            {"label": 'B', "text": 'Ceftriaxone alone', "order": 2},
            {"label": 'C', "text": 'Amoxicillin or penicillin G for confirmed pneumococcal pneumonia', "order": 3},
            {"label": 'D', "text": 'Vancomycin and cefepime', "order": 4},
            {"label": 'E', "text": 'Ciprofloxacin and metronidazole', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Streptococcus pneumoniae (Gram-positive diplococci) is the most common cause of community-acquired pneumonia. For confirmed pneumococcal pneumonia, penicillin or amoxicillin is appropriate if the isolate is sensitive. Empiric CAP treatment depends on comorbidities and severity.',
            "distractors_rationale": {
                'A': 'Azithromycin alone is for empiric CAP in healthy outpatients without comorbidities.',
                'B': 'Ceftriaxone is used for empiric CAP with comorbidities or severe disease.',
                'D': 'Vancomycin and cefepime are for healthcare-associated or hospital-acquired pneumonia.',
                'E': 'Ciprofloxacin and metronidazole cover anaerobes and Gram-negatives, not first-line for CAP.',
            },
            "educational_objective": 'Select appropriate antibiotic therapy for pneumococcal pneumonia.',
            "major_takeaway": 'CAP: S. pneumoniae most common. Penicillin/amoxicillin for confirmed sensitive strain. Empiric: macrolide or doxycycline (outpatient healthy), respiratory fluoroquinolone or beta-lactam + macrolide (comorbidities).',
        }
    },
    {
        "stem": 'A 25-year-old man who has sex with men presents with a painless ulcer on his penis for 3 weeks. On exam, there is a single, clean-based, non-tender chancre with firm borders. Inguinal lymphadenopathy is present. Dark-field microscopy of the ulcer exudate shows spirochetes. Which of the following is the most appropriate treatment?',
        "system": QuestionSystem.INFECTIOUS_DISEASE,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Ceftriaxone 250 mg IM single dose', "order": 1},
            {"label": 'B', "text": 'Penicillin G benzathine 2.4 million units IM single dose', "order": 2},
            {"label": 'C', "text": 'Doxycycline 100 mg PO twice daily for 14 days', "order": 3},
            {"label": 'D', "text": 'Acyclovir 400 mg PO three times daily for 7 days', "order": 4},
            {"label": 'E', "text": 'Azithromycin 1 g PO single dose', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Primary syphilis (Treponema pallidum spirochetes on dark-field) is treated with penicillin G benzathine 2.4 million units IM once. Doxycycline is an alternative for penicillin-allergic patients. Follow-up serology (RPR/VDRL) should show a fourfold titer decrease at 6-12 months.',
            "distractors_rationale": {
                'A': 'Ceftriaxone is for gonorrhea, not syphilis.',
                'C': 'Doxycycline is an alternative for penicillin allergy, not first-line.',
                'D': 'Acyclovir is for HSV ulcers (painful, vesicular, recurrent).',
                'E': 'Azithromycin is not recommended for syphilis due to resistance concerns.',
            },
            "educational_objective": 'Select appropriate treatment for primary syphilis.',
            "major_takeaway": 'Syphilis: T. pallidum spirochete. Primary: painless chancre. Treatment: penicillin G benzathine 2.4 million units IM x1. Monitor RPR titers for treatment response.',
        }
    },
    {
        "stem": 'A 32-year-old woman presents with fever, headache, and stiff neck for 2 days. She has photophobia and confusion. CSF analysis: WBC 1500 (80% neutrophils), glucose 25 mg/dL (serum 100), protein 150 mg/dL. Gram stain shows Gram-negative diplococci. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.INFECTIOUS_DISEASE,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Viral meningitis (enterovirus)', "order": 1},
            {"label": 'B', "text": 'Tuberculous meningitis', "order": 2},
            {"label": 'C', "text": 'Fungal meningitis (cryptococcal)', "order": 3},
            {"label": 'D', "text": 'Bacterial meningitis (Neisseria meningitidis)', "order": 4},
            {"label": 'E', "text": 'Listeria monocytogenes meningitis', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Acute bacterial meningitis: PMN predominance, low glucose, high protein. N. meningitidis (Gram-negative diplococci) is a common cause in young adults. Treatment: empiric ceftriaxone + vancomycin while awaiting cultures. Dexamethasone reduces neurologic sequelae.',
            "distractors_rationale": {
                'A': 'Viral meningitis: lymphocytic predominance, normal glucose, normal to mildly elevated protein.',
                'B': 'TB meningitis: lymphocytic, low glucose, very high protein, slow onset.',
                'C': 'Cryptococcal: lymphocytic, low glucose, high protein, India ink positive, in immunocompromised.',
                'E': 'Listeria: Gram-positive rods, typically in neonates, elderly, and immunocompromised.',
            },
            "educational_objective": 'Differentiate bacterial from viral meningitis using CSF profile.',
            "major_takeaway": 'Bacterial meningitis: PMN + low glucose + high protein. N. meningitidis (Gram-negative diplococci) in young adults. S. pneumoniae (Gram-positive diplococci) in all ages. Empiric: ceftriaxone + vancomycin + dexamethasone.',
        }
    },
    {
        "stem": 'A 55-year-old man with HIV (CD4 120, not on ART) presents with dyspnea, dry cough, and fever for 2 weeks. CXR shows bilateral interstitial infiltrates. Bronchoalveolar lavage with silver stain shows organisms consistent with Pneumocystis jirovecii. Which of the following is the most appropriate treatment?',
        "system": QuestionSystem.INFECTIOUS_DISEASE,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Fluconazole 400 mg PO daily', "order": 1},
            {"label": 'B', "text": 'Amphotericin B IV', "order": 2},
            {"label": 'C', "text": 'Ciprofloxacin 500 mg PO twice daily', "order": 3},
            {"label": 'D', "text": 'Acyclovir 400 mg PO three times daily', "order": 4},
            {"label": 'E', "text": 'Trimethoprim-sulfamethoxazole (TMP-SMX) 15-20 mg/kg/day TMP in divided doses', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'PCP treatment: TMP-SMX is first-line (inhibits folate synthesis). Dose: 15-20 mg/kg/day TMP in 3-4 divided doses for 21 days. For severe disease (PaO2 < 70), add prednisone to reduce inflammation and improve outcomes. Prophylaxis with TMP-SMX when CD4 < 200.',
            "distractors_rationale": {
                'A': 'Fluconazole is for fungal infections (Candida, Cryptococcus).',
                'B': 'Amphotericin B is for severe systemic fungal infections, not PCP.',
                'C': 'Ciprofloxacin is a fluoroquinolone, not effective for PCP.',
                'D': 'Acyclovir is for HSV and VZV.',
            },
            "educational_objective": 'Select appropriate treatment for Pneumocystis jirovecii pneumonia.',
            "major_takeaway": 'PCP: TMP-SMX first-line. Add steroids if PaO2 < 70. Prophylaxis when CD4 < 200. Alternatives: dapsone, atovaquone, pentamidine.',
        }
    },
    {
        "stem": 'A 38-year-old woman presents with fever, erythema migrans (target lesion at site of tick bite), arthralgias, and headache. She recently went hiking in Connecticut. Which of the following is the most appropriate diagnostic test?',
        "system": QuestionSystem.INFECTIOUS_DISEASE,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Blood culture for Borrelia burgdorferi', "order": 1},
            {"label": 'B', "text": 'Polymerase chain reaction (PCR) of blood', "order": 2},
            {"label": 'C', "text": 'Lumbar puncture for CSF antibodies', "order": 3},
            {"label": 'D', "text": 'Clinical diagnosis based on erythema migrans with appropriate exposure history', "order": 4},
            {"label": 'E', "text": 'Western blot for IgM and IgG antibodies to B. burgdorferi', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Erythema migrans with tick exposure is diagnostic of early Lyme disease. Serologic testing (ELISA followed by Western blot) is recommended only for patients with atypical presentation or for extracutaneous manifestations. Early disease may be seronegative. Treatment: doxycycline 100 mg PO BID for 10-21 days.',
            "distractors_rationale": {
                'A': 'Blood culture for B. burgdorferi has low sensitivity and is not routinely used.',
                'B': 'PCR of blood is insensitive due to low spirochetemia.',
                'C': 'LP is indicated for neurologic Lyme, not isolated erythema migrans.',
                'E': 'Serology is indicated but clinical diagnosis is appropriate for classic erythema migrans.',
            },
            "educational_objective": 'Diagnose early localized Lyme disease based on clinical presentation.',
            "major_takeaway": 'Lyme: erythema migrans + tick exposure = clinical diagnosis. Treatment: doxycycline. Serology (ELISA + Western blot) for atypical presentations.',
        }
    },
    {
        "stem": 'A 60-year-old man with diabetes presents with fever, left flank pain, and dysuria. He had a urinary catheter placed during recent hospitalization. Urinalysis shows WBC casts and Gram-negative rods. Blood cultures grow a Gram-negative rod that is oxidase-positive and produces a blue-green pigment on culture. Which of the following is the most likely organism?',
        "system": QuestionSystem.INFECTIOUS_DISEASE,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Escherichia coli', "order": 1},
            {"label": 'B', "text": 'Klebsiella pneumoniae', "order": 2},
            {"label": 'C', "text": 'Proteus mirabilis', "order": 3},
            {"label": 'D', "text": 'Enterococcus faecalis', "order": 4},
            {"label": 'E', "text": 'Pseudomonas aeruginosa', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'P. aeruginosa is a Gram-negative rod, oxidase-positive, and produces a blue-green pigment (pyocyanin). It is a common cause of healthcare-associated UTIs, especially in patients with catheters, diabetes, or immunosuppression. It is intrinsically resistant to many antibiotics.',
            "distractors_rationale": {
                'A': 'E. coli: oxidase-negative, lactose-fermenter, no pigment.',
                'B': 'Klebsiella: oxidase-negative, lactose-fermenter, mucoid colonies.',
                'C': 'Proteus: oxidase-negative, swarming motility on agar, urease-positive.',
                'D': 'Enterococcus: Gram-positive coccus, not Gram-negative rod.',
            },
            "educational_objective": 'Identify Pseudomonas aeruginosa based on microbiologic characteristics.',
            "major_takeaway": 'Pseudomonas: Gram-negative rod, oxidase-positive, blue-green pigment (pyocyanin). Causes healthcare-associated infections. Treatment: anti-pseudomonal beta-lactam (cefepime, piperacillin-tazobactam).',
        }
    },
    {
        "stem": 'A 28-year-old man presents with fever, fatigue, and jaundice. He recently returned from Southeast Asia. He has a history of IV drug use. Labs: HBsAg positive, HBeAg positive, HBV DNA high, ALT 800, AST 600. Anti-HBc IgM positive. Which of the following best describes his infection status?',
        "system": QuestionSystem.INFECTIOUS_DISEASE,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Chronic HBV infection, immune tolerant phase', "order": 1},
            {"label": 'B', "text": 'Resolved HBV infection with immunity', "order": 2},
            {"label": 'C', "text": 'Chronic HBV infection with inactive carrier state', "order": 3},
            {"label": 'D', "text": 'Hepatitis D (delta) co-infection', "order": 4},
            {"label": 'E', "text": 'Acute HBV infection with active replication', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Acute HBV infection: HBsAg+, HBeAg+, high HBV DNA, elevated liver enzymes, and positive anti-HBc IgM. This patient has acute hepatitis B with active viral replication. Most adults (> 95%) will clear the infection spontaneously. Treatment is mainly supportive; antivirals considered in severe cases.',
            "distractors_rationale": {
                'A': 'Immune tolerant phase: HBeAg+, high HBV DNA but normal ALT (seen in perinatally acquired).',
                'B': 'Resolved: HBsAg-, anti-HBs+, anti-HBc IgG+.',
                'C': 'Inactive carrier: HBsAg+, HBeAg-, low HBV DNA, normal ALT.',
                'D': 'HDV requires HBV for replication; testing for anti-HDV would be needed.',
            },
            "educational_objective": 'Interpret HBV serology to differentiate acute from chronic infection.',
            "major_takeaway": 'Acute HBV: HBsAg+, HBeAg+, high DNA, elevated ALT, anti-HBc IgM+. Chronic: HBsAg+ > 6 months. Treatment: tenofovir, entecavir, pegylated interferon.',
        }
    },
    # ========================================================================
    # Dermatology (7 questions)
    # ========================================================================
    {
        "stem": 'A 45-year-old woman presents with an irregular, asymmetric, darkly pigmented mole on her back that has changed in shape and size over 3 months. Excisional biopsy shows melanoma with Breslow depth 2.1 mm and ulceration. Sentinel lymph node biopsy is positive. Which of the following is the most appropriate next step in management?',
        "system": QuestionSystem.DERMATOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Wide local excision alone with 1 cm margins', "order": 1},
            {"label": 'B', "text": 'Topical imiquimod therapy', "order": 2},
            {"label": 'C', "text": 'Radiation therapy to the primary site', "order": 3},
            {"label": 'D', "text": 'Chemotherapy with dacarbazine', "order": 4},
            {"label": 'E', "text": 'Wide local excision with 2 cm margins, lymph node dissection, and consider adjuvant immunotherapy (anti-PD-1)', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Melanoma > 2 mm with ulceration and positive sentinel node requires wide local excision (2 cm margins), completion lymph node dissection (or nodal observation based on trial data), and adjuvant immunotherapy (nivolumab or pembrolizumab) due to high risk of recurrence. BRAF testing guides targeted therapy options.',
            "distractors_rationale": {
                'A': '1 cm margins are inadequate for melanoma > 2 mm thickness.',
                'B': 'Imiquimod is for superficial basal cell carcinoma and actinic keratoses.',
                'C': 'Melanoma is relatively radioresistant; radiation is palliative.',
                'D': 'Dacarbazine has limited efficacy; immunotherapy is preferred.',
            },
            "educational_objective": 'Determine appropriate surgical and adjuvant management of high-risk melanoma.',
            "major_takeaway": 'Melanoma: Breslow depth determines excision margins (< 1 mm: 1 cm, 1-2 mm: 1-2 cm, > 2 mm: 2 cm). Sentinel node biopsy for staging. Adjuvant immunotherapy for node-positive disease.',
        }
    },
    {
        "stem": 'A 35-year-old man presents with a well-demarcated, erythematous, scaly plaque on his elbow that is pruritic. He has similar lesions on his knees and scalp. Nail pitting is noted. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.DERMATOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Atopic dermatitis', "order": 1},
            {"label": 'B', "text": 'Psoriasis vulgaris', "order": 2},
            {"label": 'C', "text": 'Seborrheic dermatitis', "order": 3},
            {"label": 'D', "text": 'Contact dermatitis', "order": 4},
            {"label": 'E', "text": 'Tinea corporis', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Psoriasis vulgaris: well-demarcated, erythematous scaly plaques on extensor surfaces (elbows, knees, scalp). Nail pitting, onycholysis, and oil spots are characteristic. Associated with psoriatic arthritis, HLA-Cw6, and Koebner phenomenon (lesions at trauma sites).',
            "distractors_rationale": {
                'A': 'Atopic dermatitis: flexural involvement (antecubital, popliteal), ill-defined, lichenified.',
                'C': 'Seborrheic dermatitis: scalp, eyebrows, nasolabial folds, greasy yellow scales.',
                'D': 'Contact dermatitis: acute onset, vesicular, linear pattern, history of exposure.',
                'E': 'Tinea corporis: annular scaly plaque with central clearing (ringworm), KOH positive.',
            },
            "educational_objective": 'Differentiate psoriasis from other papulosquamous disorders.',
            "major_takeaway": 'Psoriasis: extensor plaques, nail pitting, scalp involvement. Associated with psoriatic arthritis. Treatment: topical steroids, vitamin D analogs, phototherapy, biologics (TNF, IL-17, IL-23 inhibitors).',
        }
    },
    {
        "stem": 'A 28-year-old woman on oral contraceptives presents with an erythematous, tender, indurated plaque on her left lower leg. She reports preceding upper respiratory infection. Biopsy shows septal panniculitis with inflammation of the fat septa. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.DERMATOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Erythema multiforme', "order": 1},
            {"label": 'B', "text": 'Lupus erythematosus', "order": 2},
            {"label": 'C', "text": 'Polyarteritis nodosa', "order": 3},
            {"label": 'D', "text": 'Erythema nodosum', "order": 4},
            {"label": 'E', "text": 'Granuloma annulare', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Erythema nodosum: tender red nodules on the shins, more common in women. Associated with infections (strep), sarcoidosis, IBD, medications (OCPs, sulfonamides), and pregnancy. Pathology shows septal panniculitis without vasculitis. Treatment: treat underlying cause, NSAIDs, supportive care.',
            "distractors_rationale": {
                'A': 'Erythema multiforme: target lesions, associated with HSV and drug reactions.',
                'B': 'Lupus: malar rash, discoid lesions, photosensitivity.',
                'C': 'PAN: tender subcutaneous nodules along arteries, associated with HBV.',
                'E': 'Granuloma annulare: annular plaques on extremities, not typically tender.',
            },
            "educational_objective": 'Identify erythema nodosum based on clinical presentation and histopathology.',
            "major_takeaway": 'Erythema nodosum: tender shin nodules + septal panniculitis. Triggers: infection (strep), sarcoidosis, IBD, OCPs. Treatment: NSAIDs, treat underlying cause.',
        }
    },
    {
        "stem": 'A 52-year-old man presents with a rapidly growing, pearly, telangiectatic papule on his right nasolabial fold. He has significant sun damage and history of multiple skin cancers. Shave biopsy shows basaloid nests with peripheral palisading and stromal retraction. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.DERMATOLOGY,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Squamous cell carcinoma', "order": 1},
            {"label": 'B', "text": 'Basal cell carcinoma', "order": 2},
            {"label": 'C', "text": 'Malignant melanoma', "order": 3},
            {"label": 'D', "text": 'Seborrheic keratosis', "order": 4},
            {"label": 'E', "text": 'Actinic keratosis', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Basal cell carcinoma (BCC) is the most common skin cancer. Presentation: pearly, telangiectatic papule/nodule with rolled borders. Histology: basaloid nests with peripheral palisading and stromal retraction (clefting). Risk factors: UV exposure, fair skin, age. BCC rarely metastasizes but can be locally invasive.',
            "distractors_rationale": {
                'A': 'SCC: scaly, keratotic plaque or nodule, may ulcerate. Actinic keratosis precursor.',
                'C': 'Melanoma: ABCDE (asymmetric, irregular borders, color variation, diameter > 6 mm, evolution).',
                'D': "Seborrheic keratosis: 'stuck-on' waxy papule with horn cysts.",
                'E': 'Actinic keratosis: rough, scaly precancerous lesion on sun-damaged skin.',
            },
            "educational_objective": 'Identify basal cell carcinoma based on clinical and histologic features.',
            "major_takeaway": 'BCC: pearly telangiectatic papule, peripheral palisading on histology. Treatment: excision, Mohs surgery, or topical therapies (imiquimod, 5-FU).',
        }
    },
    {
        "stem": 'A 48-year-old woman presents with tense bullae on her trunk and oral mucosa. The blisters rupture easily, leaving painful erosions. Biopsy shows subepidermal blister with linear deposition of IgG and C3 along the basement membrane. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.DERMATOLOGY,
        "discipline": QuestionDiscipline.IMMUNOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Pemphigus vulgaris', "order": 1},
            {"label": 'B', "text": 'Bullous pemphigoid', "order": 2},
            {"label": 'C', "text": 'Dermatitis herpetiformis', "order": 3},
            {"label": 'D', "text": 'Erythema multiforme major', "order": 4},
            {"label": 'E', "text": 'Pemphigus vulgaris (suprabasal acantholysis) vs Bullous pemphigoid (subepidermal)', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Bullous pemphigoid: tense blisters on flexural areas and trunk, often in elderly. Subepidermal split with linear IgG/C3 along BMZ on immunofluorescence. Target antigen: BP180 (BPAG2) and BP230 (BPAG1). Treatment: topical/systemic corticosteroids, steroid-sparing agents (azathioprine, mycophenolate).',
            "distractors_rationale": {
                'A': "Pemphigus vulgaris: flaccid blisters, suprabasal acantholysis, desmoglein 3 Ab, 'tombstone' pattern.",
                'C': 'Dermatitis herpetiformis: intensely pruritic vesicles on extensor surfaces, granular IgA in dermal papillae, associated with celiac disease.',
                'D': 'Erythema multiforme: target lesions, atypical targets, associated with HSV or drugs.',
                'E': 'This is comparing two diagnoses; the correct choice distinguishes them.',
            },
            "educational_objective": 'Differentiate bullous pemphigoid from pemphigus vulgaris using immunofluorescence patterns.',
            "major_takeaway": 'Bullous pemphigoid: tense blisters, subepidermal, linear IgG/C3 along BMZ. Pemphigus: flaccid blisters, suprabasal, IgG in intercellular space (fishnet pattern).',
        }
    },
    {
        "stem": 'A 22-year-old man presents with an erythematous, annular, scaling plaque with central clearing on his thigh. He has a history of contact with stray cats. KOH preparation of skin scrapings shows septate hyphae. Which of the following is the most appropriate treatment?',
        "system": QuestionSystem.DERMATOLOGY,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Topical mupirocin twice daily for 5 days', "order": 1},
            {"label": 'B', "text": 'Oral fluconazole 150 mg weekly for 4 weeks', "order": 2},
            {"label": 'C', "text": 'Topical terbinafine or clotrimazole twice daily for 2-4 weeks', "order": 3},
            {"label": 'D', "text": 'Oral acyclovir 400 mg three times daily for 7 days', "order": 4},
            {"label": 'E', "text": 'Topical hydrocortisone 1% twice daily', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Tinea corporis (ringworm): annular scaling plaque with central clearing caused by dermatophytes (Microsporum, Trichophyton). KOH shows septate hyphae. Limited disease: topical antifungals (terbinafine, clotrimazole). Widespread or refractory: oral terbinafine or griseofulvin.',
            "distractors_rationale": {
                'A': 'Mupirocin is antibacterial for impetigo, not antifungal.',
                'B': 'Oral fluconazole is used for systemic fungal infections and candidiasis but not first-line for dermatophyte infections.',
                'D': 'Acyclovir is antiviral for HSV and VZV, not fungal infections.',
                'E': 'Hydrocortisone treats inflammation but not fungal infection; can worsen tinea (tinea incognito).',
            },
            "educational_objective": 'Select appropriate treatment for tinea corporis.',
            "major_takeaway": 'Tinea corporis: topical antifungals (terbinafine, clotrimazole) for limited disease. KOH positive for septate hyphae. Avoid topical steroids which worsen infection.',
        }
    },
    {
        "stem": 'A 55-year-old man presents with a non-healing ulcer on his right shin for 3 months. He has chronic venous insufficiency with varicose veins and lower extremity edema. The ulcer is shallow, irregularly shaped, and located over the medial malleolus. Which of the following is the most appropriate management?',
        "system": QuestionSystem.DERMATOLOGY,
        "discipline": QuestionDiscipline.PHYSIOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Apply topical antibiotic ointment and cover with dry gauze', "order": 1},
            {"label": 'B', "text": 'Refer for arterial duplex to rule out peripheral artery disease', "order": 2},
            {"label": 'C', "text": 'Start oral antibiotics for cellulitis', "order": 3},
            {"label": 'D', "text": 'Elevate the leg and apply topical silver sulfadiazine', "order": 4},
            {"label": 'E', "text": 'Compression therapy with moist wound dressings, leg elevation, and evaluate for venous insufficiency treatment', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Venous stasis ulcers: located over medial malleolus (gaiter area), shallow, irregular borders. Associated with venous insufficiency, edema, varicosities, hemosiderin deposition. Mainstay of treatment: compression therapy (30-40 mmHg stockings), leg elevation, moist wound care. ABCs (arterial brachial index) to rule out PAD before compression.',
            "distractors_rationale": {
                'A': 'Dry gauze is not optimal for wound healing; moist wound healing is preferred.',
                'B': 'Ankle-brachial index is important before compression, but the best answer includes compression therapy.',
                'C': 'Not all venous ulcers are infected; antibiotics only if signs of cellulitis.',
                'D': 'Elevation helps but compression is the mainstay; silver sulfadiazine is for burns.',
            },
            "educational_objective": 'Manage venous stasis ulcers with appropriate wound care and compression therapy.',
            "major_takeaway": 'Venous ulcers: medial malleolus, compression therapy (30-40 mmHg), leg elevation, moist wound care. Check ABI before compression. Treat underlying venous insufficiency.',
        }
    },
    # ========================================================================
    # Immunology/Allergy (7 questions)
    # ========================================================================
    {
        "stem": 'A 24-year-old man with no known allergies is stung by a bee and within minutes develops generalized urticaria, angioedema, wheezing, and hypotension. Which of the following is the most appropriate immediate management?',
        "system": QuestionSystem.IMMUNOLOGY_ALLERGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Subcutaneous epinephrine 0.3 mg, antihistamines, and observe for 4 hours', "order": 1},
            {"label": 'B', "text": 'IM epinephrine 0.3 mg, IV fluids, antihistamines, corticosteroids, and transfer to ED', "order": 2},
            {"label": 'C', "text": 'IM epinephrine 0.3 mg (repeat if needed), IV fluids, antihistamines (H1 + H2), corticosteroids, bronchodilators, and intensive care monitoring', "order": 3},
            {"label": 'D', "text": 'Start IV diphenhydramine 50 mg and methylprednisolone 125 mg', "order": 4},
            {"label": 'E', "text": 'Administer IM glucagon 1 mg and start IV fluids', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Anaphylaxis is a life-threatening IgE-mediated hypersensitivity reaction. IM epinephrine (0.3-0.5 mg anterolateral thigh) is first-line. Adjuncts: IV fluids for hypotension, H1/H2 antihistamines, corticosteroids (prevent biphasic reaction), bronchodilators for wheezing. Patients require ICU monitoring due to risk of biphasic reaction.',
            "distractors_rationale": {
                'A': 'Epinephrine SC has slower absorption than IM; observation alone is insufficient after severe anaphylaxis.',
                'B': 'Closer but the best answer includes monitoring for biphasic reaction and comprehensive management.',
                'D': 'Antihistamines and steroids are adjunctive, not first-line; epinephrine is the priority.',
                'E': 'Glucagon is for beta-blocker overdose or hypoglycemia, not anaphylaxis.',
            },
            "educational_objective": 'Manage acute anaphylaxis with appropriate pharmacotherapy.',
            "major_takeaway": 'Anaphylaxis: IM epinephrine (first-line, anterolateral thigh), IV fluids, H1/H2 antihistamines, steroids, bronchodilators. Monitor for biphasic reaction 4-12 hours later. Prescribe epinephrine auto-injector on discharge.',
        }
    },
    {
        "stem": 'A 30-year-old woman presents with recurrent sinusitis, recurrent pneumonia, and a family history of recurrent infections. Labs: IgG low, IgA absent, IgM normal. B-cell count is low. T-cell count and function are normal. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.IMMUNOLOGY_ALLERGY,
        "discipline": QuestionDiscipline.IMMUNOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Severe combined immunodeficiency (SCID)', "order": 1},
            {"label": 'B', "text": 'Wiskott-Aldrich syndrome', "order": 2},
            {"label": 'C', "text": 'Common variable immunodeficiency (CVID)', "order": 3},
            {"label": 'D', "text": 'Chronic granulomatous disease', "order": 4},
            {"label": 'E', "text": 'Ataxia-telangiectasia', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'CVID: low IgG, low IgA (variable), normal T cells, onset typically in young adults. Presents with recurrent sinopulmonary infections, autoimmune disease, and increased risk of lymphoma. Treatment: IVIG replacement and antibiotics for infections.',
            "distractors_rationale": {
                'A': 'SCID: severe T-cell deficiency, presents in infancy with severe infections.',
                'B': 'Wiskott-Aldrich: X-linked, eczema, thrombocytopenia with small platelets, recurrent infections.',
                'D': 'CGD: defective NADPH oxidase -> recurrent infections with catalase-positive organisms (S. aureus, Aspergillus), normal immunoglobulins.',
                'E': 'Ataxia-telangiectasia: cerebellar ataxia, telangiectasias, IgA deficiency, radiation sensitivity.',
            },
            "educational_objective": 'Differentiate common variable immunodeficiency from other primary immunodeficiencies.',
            "major_takeaway": 'CVID: low IgG +/- low IgA, low B cells, normal T cells, adult onset, recurrent sinopulmonary infections. Treatment: IVIG.',
        }
    },
    {
        "stem": 'A 45-year-old woman with HIV (CD4 80) on no ART presents with progressive dysphagia and odynophagia. Endoscopy shows white plaques throughout the esophagus that are easily scraped off, revealing erythematous mucosa. KOH preparation of scrapings shows budding yeast with pseudohyphae. Which of the following is the most appropriate treatment?',
        "system": QuestionSystem.IMMUNOLOGY_ALLERGY,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Clotrimazole troches 10 mg five times daily', "order": 1},
            {"label": 'B', "text": 'Nystatin suspension 500,000 U swish and swallow QID', "order": 2},
            {"label": 'C', "text": 'Terbinafine 250 mg PO daily', "order": 3},
            {"label": 'D', "text": 'Amphotericin B 0.5 mg/kg/day IV', "order": 4},
            {"label": 'E', "text": 'Fluconazole 200-400 mg PO daily for 14-21 days', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Esophageal candidiasis in an HIV patient is an AIDS-defining illness. Treatment: systemic antifungal (fluconazole 200-400 mg/day PO for 14-21 days). Topical therapies (nystatin, clotrimazole) are inadequate for esophageal disease. IV amphotericin B reserved for fluconazole-refractory cases.',
            "distractors_rationale": {
                'A': 'Clotrimazole troches are for mild oropharyngeal candidiasis, not esophageal.',
                'B': 'Nystatin is for topical treatment of oropharyngeal candidiasis, not esophageal penetration.',
                'C': 'Terbinafine is for dermatophyte infections, not Candida.',
                'D': 'Amphotericin B is reserved for refractory cases due to toxicity.',
            },
            "educational_objective": 'Select appropriate treatment for esophageal candidiasis in HIV.',
            "major_takeaway": 'Esophageal candidiasis (AIDS-defining): fluconazole PO. Topical agents are inadequate. IV amphotericin B for refractory cases. Start ART for immune reconstitution.',
        }
    },
    {
        "stem": 'A 6-year-old boy presents with recurrent deep-seated abscesses caused by Staphylococcus aureus and Aspergillus. He also has a history of severe gingivitis. Nitroblue tetrazolium (NBT) test is negative. Which of the following is the most likely underlying defect?',
        "system": QuestionSystem.IMMUNOLOGY_ALLERGY,
        "discipline": QuestionDiscipline.BIOCHEMISTRY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Deficiency of adenosine deaminase', "order": 1},
            {"label": 'B', "text": 'Defect in CD40 ligand expression', "order": 2},
            {"label": 'C', "text": 'Deficiency of C5-C9 complement components', "order": 3},
            {"label": 'D', "text": 'Deficiency of myeloperoxidase', "order": 4},
            {"label": 'E', "text": 'Defect in NADPH oxidase (phagocyte oxidase system)', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Chronic granulomatous disease: defect in NADPH oxidase, preventing respiratory burst. Phagocytes can ingest but cannot kill catalase-positive organisms (S. aureus, Serratia, Nocardia, Aspergillus). NBT test is negative (fails to reduce NBT to formazan). Treatment: prophylactic TMP-SMX, interferon-gamma, HSCT.',
            "distractors_rationale": {
                'A': 'ADA deficiency causes SCID (severe T, B, NK cell deficiency).',
                'B': 'CD40L defect causes hyper-IgM syndrome (recurrent infections with Pneumocystis, Cryptosporidium).',
                'C': 'Complement C5-9 deficiency -> recurrent Neisseria infections.',
                'D': 'Myeloperoxidase deficiency: normal NBT test, mild infection risk.',
            },
            "educational_objective": 'Identify NADPH oxidase defect in chronic granulomatous disease.',
            "major_takeaway": 'CGD: NADPH oxidase defect -> no respiratory burst -> recurrent catalase-positive bacterial and fungal infections. NBT test negative. Treatment: TMP-SMX prophylaxis, IFN-gamma, HSCT.',
        }
    },
    {
        "stem": 'A 32-year-old woman with seasonal allergies (hay fever) presents with sneezing, rhinorrhea, nasal congestion, and itchy eyes each spring. Skin prick testing is positive for grass pollen. Which type of hypersensitivity reaction is responsible?',
        "system": QuestionSystem.IMMUNOLOGY_ALLERGY,
        "discipline": QuestionDiscipline.IMMUNOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'A',
        "options": [
            {"label": 'A', "text": 'Type I (IgE-mediated immediate hypersensitivity)', "order": 1},
            {"label": 'B', "text": 'Type II (antibody-mediated cytotoxic)', "order": 2},
            {"label": 'C', "text": 'Type III (immune complex-mediated)', "order": 3},
            {"label": 'D', "text": 'Type IV (T-cell mediated delayed hypersensitivity)', "order": 4},
            {"label": 'E', "text": 'Type V (stimulatory antibody-mediated)', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Allergic rhinitis (hay fever) is a Type I hypersensitivity reaction: allergen cross-links IgE on mast cells -> degranulation -> histamine release -> vasodilation, increased permeability, smooth muscle contraction, mucus secretion. Treatment: antihistamines, intranasal corticosteroids, allergen avoidance, immunotherapy.',
            "distractors_rationale": {
                'B': 'Type II: IgG/IgM against cell surface antigens -> opsonization, ADCC (e.g., autoimmune hemolytic anemia, Goodpasture).',
                'C': 'Type III: immune complex deposition -> complement activation (e.g., SLE, serum sickness, post-strep GN).',
                'D': 'Type IV: sensitized T cells release cytokines (e.g., contact dermatitis, PPD test, granulomatous diseases).',
                'E': 'Type V: antibodies stimulate receptor (e.g., Graves disease - TSI).',
            },
            "educational_objective": 'Classify hypersensitivity reactions and identify Type I examples.',
            "major_takeaway": 'Type I: IgE + mast cell degranulation -> anaphylaxis, allergic rhinitis, asthma, food allergies. Treatment: antihistamines, epinephrine, steroids, immunotherapy.',
        }
    },
    {
        "stem": 'A 60-year-old man with a recent kidney transplant presents with fever, dyspnea, and bilateral pulmonary infiltrates 6 months post-transplant. He is on tacrolimus, mycophenolate, and prednisone. Bronchoalveolar lavage is positive for cytomegalovirus by PCR. Which of the following is the most appropriate treatment?',
        "system": QuestionSystem.IMMUNOLOGY_ALLERGY,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Start IV acyclovir 10 mg/kg every 8 hours', "order": 1},
            {"label": 'B', "text": 'Start oral valacyclovir 1 g three times daily', "order": 2},
            {"label": 'C', "text": 'Start IV ganciclovir and reduce immunosuppression', "order": 3},
            {"label": 'D', "text": 'Start IV ganciclovir (or valganciclovir) and reduce immunosuppression', "order": 4},
            {"label": 'E', "text": 'Start oral famciclovir 500 mg three times daily', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'CMV pneumonitis in transplant patients: IV ganciclovir (or oral valganciclovir for mild-moderate) plus reduction of immunosuppression. Ganciclovir inhibits CMV DNA polymerase. Foscarnet or cidofovir used for ganciclovir-resistant cases. CMV prophylaxis is standard post-transplant.',
            "distractors_rationale": {
                'A': 'Acyclovir has poor activity against CMV.',
                'B': 'Valacyclovir has limited CMV activity.',
                'C': 'Ganciclovir is correct but immunossuppression reduction is also important.',
                'E': 'Famciclovir has poor activity against CMV.',
            },
            "educational_objective": 'Select appropriate treatment for CMV pneumonitis in transplant recipients.',
            "major_takeaway": 'CMV in transplant: ganciclovir/valganciclovir + reduce immunosuppression. Prophylaxis: valganciclovir for 3-6 months post-transplant. Monitor CMV PCR.',
        }
    },
    {
        "stem": 'A 35-year-old woman with SLE presents with malar rash, arthritis, and serositis. ANA positive, anti-dsDNA positive. She develops progressive dyspnea and hemoptysis. Renal biopsy shows class IV lupus nephritis. Chest CT shows diffuse alveolar hemorrhage. Which of the following is the most appropriate next step?',
        "system": QuestionSystem.IMMUNOLOGY_ALLERGY,
        "discipline": QuestionDiscipline.IMMUNOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Start oral prednisone 40 mg daily and hydroxychloroquine', "order": 1},
            {"label": 'B', "text": 'Start mycophenolate mofetil as maintenance therapy', "order": 2},
            {"label": 'C', "text": 'Administer IV cyclophosphamide alone', "order": 3},
            {"label": 'D', "text": 'Start belimumab (anti-BAFF) therapy', "order": 4},
            {"label": 'E', "text": 'IV pulse methylprednisolone, cyclophosphamide, and consider plasmapheresis', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Diffuse alveolar hemorrhage (DAH) in SLE is a life-threatening emergency requiring aggressive immunosuppression: IV pulse methylprednisolone (1 g/day x 3), IV cyclophosphamide, and potentially plasmapheresis if DAH is severe. This is an indication for aggressive induction therapy due to organ-threatening disease.',
            "distractors_rationale": {
                'A': 'Oral prednisone and hydroxychloroquine are inadequate for life-threatening DAH.',
                'B': 'MMF is for maintenance after induction, not acute management of DAH.',
                'C': 'Cyclophosphamide alone without high-dose steroids is insufficient for DAH.',
                'D': 'Belimumab is for non-renal, non-severe lupus.',
            },
            "educational_objective": 'Manage life-threatening SLE manifestations with appropriate immunosuppression.',
            "major_takeaway": 'SLE with DAH: pulse IV methylprednisolone + cyclophosphamide +/- plasmapheresis. Organ-threatening lupus requires aggressive induction therapy.',
        }
    },
    # ========================================================================
    # Multisystem (8 questions)
    # ========================================================================
    {
        "stem": 'A 45-year-old woman presents with fever, erythema nodosum, bilateral hilar lymphadenopathy, and non-caseating granulomas on transbronchial biopsy. ACE level is elevated. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.MULTISYSTEM,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'B',
        "options": [
            {"label": 'A', "text": 'Tuberculosis', "order": 1},
            {"label": 'B', "text": 'Sarcoidosis', "order": 2},
            {"label": 'C', "text": 'Hypersensitivity pneumonitis', "order": 3},
            {"label": 'D', "text": 'Lymphoma', "order": 4},
            {"label": 'E', "text": 'Wegener granulomatosis (GPA)', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Sarcoidosis: non-caseating granulomas, bilateral hilar lymphadenopathy (1-2-3 sign), elevated ACE, erythema nodosum. Can affect any organ system: lungs (most common), skin, eyes, heart, nervous system. Treatment: corticosteroids for symptomatic disease.',
            "distractors_rationale": {
                'A': 'TB: caseating granulomas with central necrosis, positive AFB stain/culture.',
                'C': 'Hypersensitivity pneumonitis: lymphocytic interstitial inflammation, granulomas from inhaled antigen.',
                'D': 'Lymphoma: neoplastic lymphoid proliferation, not granulomatous.',
                'E': 'GPA: necrotizing granulomatous inflammation with vasculitis, c-ANCA (PR3) positive.',
            },
            "educational_objective": 'Diagnose sarcoidosis based on clinical and pathologic findings.',
            "major_takeaway": 'Sarcoidosis: non-caseating granulomas + bilateral hilar lymphadenopathy + elevated ACE. Multisystem disease. Treatment: steroids. Prognosis: good in Lofgren syndrome (fever, erythema nodosum, hilar adenopathy).',
        }
    },
    {
        "stem": 'A 50-year-old man presents with acute-onset oliguria, hemoptysis, and palpable purpura on his lower extremities. Labs: Cr 4.5, UA with RBC casts, c-ANCA (PR3) positive. Chest CT shows cavitary nodules. Renal biopsy shows crescentic glomerulonephritis with fibrinoid necrosis. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.MULTISYSTEM,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Goodpasture syndrome (anti-GBM disease)', "order": 1},
            {"label": 'B', "text": 'Microscopic polyangiitis', "order": 2},
            {"label": 'C', "text": 'Eosinophilic granulomatosis with polyangiitis (Churg-Strauss)', "order": 3},
            {"label": 'D', "text": 'Polyarteritis nodosa', "order": 4},
            {"label": 'E', "text": 'Granulomatosis with polyangiitis (Wegener)', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'GPA: necrotizing granulomatous inflammation of respiratory tract + necrotizing vasculitis + crescentic GN. c-ANCA (anti-PR3) positive in > 90%. Classic triad: upper respiratory (sinusitis, nasal ulcers), lower respiratory (cavitary nodules, hemoptysis), and renal (RPGN). Treatment: high-dose steroids + cyclophosphamide or rituximab.',
            "distractors_rationale": {
                'A': 'Goodpasture: anti-GBM antibodies, linear IgG on immunofluorescence, typically no upper airway involvement or ANCA.',
                'B': 'MPA: p-ANCA (MPO) positive, no granulomas.',
                'C': 'EGPA: asthma, eosinophilia, p-ANCA, small vessel vasculitis.',
                'D': 'PAN: medium vessel vasculitis, associated with HBV, no GN, no ANCA.',
            },
            "educational_objective": 'Differentiate ANCA-associated vasculitides based on clinical and serologic features.',
            "major_takeaway": 'GPA: c-ANCA (PR3) + necrotizing granulomatous inflammation + crescentic GN. Treatment: steroids + cyclophosphamide or rituximab. MPA: p-ANCA (MPO).',
        }
    },
    {
        "stem": 'A 25-year-old woman presents with painful oral and genital ulcers, uveitis, and erythema nodosum. Pathergy test is positive. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.MULTISYSTEM,
        "discipline": QuestionDiscipline.IMMUNOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Systemic lupus erythematosus', "order": 1},
            {"label": 'B', "text": 'Reactive arthritis', "order": 2},
            {"label": 'C', "text": 'Inflammatory bowel disease', "order": 3},
            {"label": 'D', "text": 'Behcet disease', "order": 4},
            {"label": 'E', "text": 'HSV infection', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Behcet disease: systemic vasculitis with recurrent oral ulcers (required), genital ulcers, uveitis, skin lesions (erythema nodosum, pseudofolliculitis), and positive pathergy test (pustule at needle puncture site). Associated with HLA-B51. Treatment: colchicine, corticosteroids, immunosuppressants.',
            "distractors_rationale": {
                'A': 'SLE: malar rash, photosensitivity, arthritis, serositis, ANA positive.',
                'B': 'Reactive arthritis: conjunctivitis, urethritis, arthritis (cannot see, cannot pee, cannot bend the knee).',
                'C': 'IBD: abdominal pain, diarrhea, weight loss; can have oral ulcers but not typically genital ulcers.',
                'E': 'HSV: painful vesicular lesions, recurrent, but no eye inflammation or pathergy.',
            },
            "educational_objective": 'Diagnose Behcet disease based on clinical criteria.',
            "major_takeaway": 'Behcet: recurrent oral + genital ulcers + uveitis + pathergy. HLA-B51 association. Treatment: colchicine for mucocutaneous, immunosuppressants for eye disease.',
        }
    },
    {
        "stem": 'A 55-year-old man presents with fever, hypotension, and altered mental status. He has a history of IV drug use. Blood cultures grow Gram-positive cocci in clusters. Echocardiogram shows a 2 cm vegetation on the aortic valve. He develops acute-onset right-sided weakness. Which of the following is the most likely cause?',
        "system": QuestionSystem.MULTISYSTEM,
        "discipline": QuestionDiscipline.MICROBIOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": 'Intracerebral hemorrhage from septic emboli', "order": 1},
            {"label": 'B', "text": 'Hypotension-induced watershed infarction', "order": 2},
            {"label": 'C', "text": 'Septic emboli causing embolic stroke', "order": 3},
            {"label": 'D', "text": 'Meningitis from hematogenous seeding', "order": 4},
            {"label": 'E', "text": 'Brain abscess formation', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Acute endocarditis (likely S. aureus given IVDU, acute presentation, Gram-positive clusters) with aortic valve vegetation. Embolization of the vegetation causes embolic stroke. S. aureus endocarditis has high embolic potential. Neurologic complications occur in 20-40% of IE patients. Management: urgent surgical consultation for valve surgery plus antibiotics.',
            "distractors_rationale": {
                'A': 'Hemorrhagic transformation of an embolic infarct can occur, but the initial event is embolic stroke.',
                'B': 'Watershed infarction occurs from global hypoperfusion, not focal deficits.',
                'D': 'Meningitis typically presents with headache, stiff neck, fever, not acute focal deficit.',
                'E': 'Brain abscess develops over days to weeks, not acute onset.',
            },
            "educational_objective": 'Recognize embolic stroke as a complication of infective endocarditis.',
            "major_takeaway": 'IE complications: embolic stroke (most common), heart failure, perivalvular abscess, septic shock. S. aureus most common cause in IVDU. Duke criteria for diagnosis.',
        }
    },
    {
        "stem": 'A 68-year-old man presents with acute-onset chest pain, dyspnea, and hypoxemia 24 hours after surgical fixation of a femoral neck fracture. HR 110, BP 100/70, RR 28, O2 sat 82% on room air. CTPA shows multiple filling defects in both pulmonary arteries. Which of the following prophylactic measures would most likely have prevented this complication?',
        "system": QuestionSystem.MULTISYSTEM,
        "discipline": QuestionDiscipline.PHARMACOLOGY,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Early ambulation and incentive spirometry', "order": 1},
            {"label": 'B', "text": 'Aspirin 325 mg daily starting preoperatively', "order": 2},
            {"label": 'C', "text": 'Inferior vena cava filter placement', "order": 3},
            {"label": 'D', "text": 'Intermittent pneumatic compression devices alone', "order": 4},
            {"label": 'E', "text": 'Subcutaneous unfractionated heparin or low-molecular-weight heparin with intermittent pneumatic compression', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Postoperative VTE prophylaxis for hip fracture surgery: pharmacologic (LMWH or UFH) plus mechanical (IPC) prophylaxis is recommended by guidelines. LMWH (enoxaparin) is preferred. Extended prophylaxis for up to 35 days post-operatively. This patient developed massive PE despite possible mechanical prophylaxis alone.',
            "distractors_rationale": {
                'A': 'Early ambulation and IS help prevent atelectasis but are insufficient for VTE prophylaxis.',
                'B': 'Aspirin has limited efficacy for VTE prevention compared to anticoagulants.',
                'C': 'IVC filter prevents PE but does not prevent DVT and has long-term complications.',
                'D': 'IPC alone is inferior to combination pharmacologic + mechanical prophylaxis.',
            },
            "educational_objective": 'Select appropriate VTE prophylaxis for orthopedic surgery patients.',
            "major_takeaway": 'Hip fracture/knee replacement: LMWH (enoxaparin) + IPC for VTE prophylaxis. Continue for 10-35 days post-op. Rivaroxaban/apixaban are alternatives.',
        }
    },
    {
        "stem": 'A 55-year-old man presents with asynchronous pulses, hypertension in the arms, and aortic regurgitation murmur. ESR is 70. CT angiography shows thickening of the aortic arch and great vessels with stenosis. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.MULTISYSTEM,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Giant cell arteritis', "order": 1},
            {"label": 'B', "text": 'Takayasu arteritis', "order": 2},
            {"label": 'C', "text": 'Atherosclerosis', "order": 3},
            {"label": 'D', "text": 'Syphilitic aortitis', "order": 4},
            {"label": 'E', "text": 'Takayasu arteritis (pulseless disease)', "order": 5},
        ],
        "explanation": {
            "correct_rationale": "Takayasu arteritis: granulomatous large vessel vasculitis affecting aorta and its branches. 'Pulseless disease' — decreased or absent pulses, blood pressure differences between arms, aortic regurgitation, and constitutional symptoms. Most common in young Asian women but can occur in middle-aged. Treatment: corticosteroids.",
            "distractors_rationale": {
                'A': 'Giant cell (temporal) arteritis: > 50 years, headache, scalp tenderness, jaw claudication, elevated ESR, associated with polymyalgia rheumatica.',
                'C': 'Atherosclerosis: not inflammatory, no elevated ESR.',
                'D': 'Syphilitic aortitis: tertiary syphilis, tree-barking appearance, involves ascending aorta, no arm BP difference.',
            },
            "educational_objective": 'Differentiate large vessel vasculitides based on age and clinical features.',
            "major_takeaway": 'Takayasu: large vessel vasculitis, pulseless disease, young adults. GCA: > 50 years, headache, jaw claudication. Both treated with steroids.',
        }
    },
    {
        "stem": 'A 40-year-old woman presents with progressive dyspnea, Raynaud phenomenon, and telangiectasias. She has sclerodactyly and calcium deposits on her fingertips. Anti-centromere antibodies are positive. Which internal organ should be screened annually?',
        "system": QuestionSystem.MULTISYSTEM,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Renal artery stenosis', "order": 1},
            {"label": 'B', "text": 'Interstitial lung disease', "order": 2},
            {"label": 'C', "text": 'Esophageal dysmotility', "order": 3},
            {"label": 'D', "text": 'Pulmonary arterial hypertension', "order": 4},
            {"label": 'E', "text": 'Scleroderma renal crisis', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Limited cutaneous systemic sclerosis (CREST: Calcinosis, Raynaud, Esophageal dysmotility, Sclerodactyly, Telangiectasias) with anti-centromere antibodies has high risk of pulmonary arterial hypertension (PAH). Annual screening with echocardiogram and pulmonary function tests is recommended. PAH is the leading cause of death in limited scleroderma.',
            "distractors_rationale": {
                'A': 'Renal artery stenosis is more common in diffuse scleroderma, not limited (CREST).',
                'B': 'ILD is more common in diffuse scleroderma (anti-Scl-70).',
                'C': 'Esophageal dysmotility occurs but does not require annual screening.',
                'E': 'Scleroderma renal crisis is more common in early diffuse disease.',
            },
            "educational_objective": 'Identify appropriate screening for complications of limited systemic sclerosis (CREST).',
            "major_takeaway": 'CREST: anti-centromere -> PAH (leading cause of death). Diffuse scleroderma: anti-Scl-70 -> ILD, renal crisis. Annual echo and PFT for PAH screening.',
        }
    },
    {
        "stem": 'A 65-year-old man presents with unintentional weight loss, night sweats, and generalized lymphadenopathy. Excisional biopsy of a lymph node shows a monotonous population of large lymphocytes with diffuse effacement of architecture. Immunohistochemistry: CD20+, CD10+, BCL2+, BCL6+, Ki-67 > 90%. Which of the following is the most likely diagnosis?',
        "system": QuestionSystem.MULTISYSTEM,
        "discipline": QuestionDiscipline.PATHOLOGY,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Nodular sclerosis Hodgkin lymphoma', "order": 1},
            {"label": 'B', "text": 'Mantle cell lymphoma', "order": 2},
            {"label": 'C', "text": 'Follicular lymphoma', "order": 3},
            {"label": 'D', "text": 'Marginal zone lymphoma', "order": 4},
            {"label": 'E', "text": 'Diffuse large B-cell lymphoma', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'DLBCL is the most common type of non-Hodgkin lymphoma. It presents with rapidly enlarging lymph nodes, B symptoms, and extranodal involvement. CD20+, with high Ki-67 indicating aggressive proliferation. Treatment: R-CHOP (rituximab, cyclophosphamide, doxorubicin, vincristine, prednisone). Advanced stage at diagnosis is common.',
            "distractors_rationale": {
                'A': 'Hodgkin: Reed-Sternberg cells, CD15+, CD30+.',
                'B': 'Mantle cell: CD5+, cyclin D1+, t(11;14).',
                'C': 'Follicular: CD10+, BCL2+, low Ki-67, indolent course.',
                'D': 'Marginal zone: CD20+, low-grade, often extranodal (MALT).',
            },
            "educational_objective": 'Differentiate aggressive (DLBCL) from indolent (follicular) B-cell lymphomas.',
            "major_takeaway": 'DLBCL: aggressive NHL, CD20+, high Ki-67. Treatment: R-CHOP. Follicular: indolent, t(14;18), BCL2+, watch and wait or rituximab.',
        }
    },
    # ========================================================================
    # Biostatistics/Epidemiology (3 questions)
    # ========================================================================
    {
        "stem": 'A new screening test for colorectal cancer has a sensitivity of 90% and specificity of 95%. The prevalence of colorectal cancer in the screened population is 5%. A 55-year-old man tests positive. What is the approximate positive predictive value of this test?',
        "system": QuestionSystem.GASTROENTEROLOGY,
        "discipline": QuestionDiscipline.BIOSTATISTICS_EPIDEMIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": '90%', "order": 1},
            {"label": 'B', "text": '95%', "order": 2},
            {"label": 'C', "text": '49%', "order": 3},
            {"label": 'D', "text": '86%', "order": 4},
            {"label": 'E', "text": '32%', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'PPV = TP / (TP + FP). With 5% prevalence in 1000 people: 50 have disease (45 TP, 5 FN), 950 do not (47.5 FN/FP? Actually 950 * 0.05 = 47.5 FP). TP = 50 * 0.90 = 45. FP = 950 * 0.05 = 47.5. PPV = 45 / (45 + 47.5) = 45 / 92.5 = 0.486 or about 49%. PPV depends on prevalence; as prevalence decreases, PPV decreases.',
            "distractors_rationale": {
                'A': '90% is the sensitivity, not PPV.',
                'B': '95% is the specificity, not PPV.',
                'D': '86% is close to the NPV calculation.',
                'E': '32% is not the correct calculation.',
            },
            "educational_objective": 'Calculate positive predictive value given sensitivity, specificity, and prevalence.',
            "major_takeaway": 'PPV = TP/(TP+FP). PPV decreases with lower disease prevalence. NPV = TN/(TN+FN). Sensitivity = TP/(TP+FN). Specificity = TN/(TN+FP).',
        }
    },
    {
        "stem": 'A cohort study examines the relationship between smoking and lung cancer. The relative risk is 10, and the 95% confidence interval is (5.0, 20.0). Which of the following is the best interpretation of these results?',
        "system": QuestionSystem.PULMONOLOGY,
        "discipline": QuestionDiscipline.BIOSTATISTICS_EPIDEMIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Smokers have a 10% higher risk of lung cancer compared to nonsmokers, and this result is not statistically significant.', "order": 1},
            {"label": 'B', "text": 'There is a 95% probability that the true relative risk is exactly 10.', "order": 2},
            {"label": 'C', "text": 'The study had insufficient power to detect a difference because the confidence interval is wide.', "order": 3},
            {"label": 'D', "text": 'Smoking causes 10 times more lung cancer cases in this population.', "order": 4},
            {"label": 'E', "text": 'Smokers have 10 times the risk of lung cancer compared to nonsmokers, and the result is statistically significant because the CI does not include 1.', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Relative risk = 10 means smokers have 10 times the risk of lung cancer. The 95% CI (5.0, 20.0) does not include 1.0, indicating statistical significance at alpha = 0.05. RR = incidence in exposed / incidence in unexposed. The CI provides a range of plausible values for the true population RR.',
            "distractors_rationale": {
                'A': 'RR of 10 is not 10% higher but 10 times (1000%) higher. The CI does not include 1, so it IS statistically significant.',
                'B': 'The CI does not represent probability about a single parameter; it means that if the study were repeated many times, 95% of CIs would contain the true RR.',
                'C': 'The CI is wide, suggesting imprecision, but it still excludes 1.0, so the result is statistically significant.',
                'D': "RR measures association, not causation; confounding may exist. 'Causes' implies a causal relationship that a single observational study cannot establish.",
            },
            "educational_objective": 'Interpret relative risk and confidence intervals in epidemiologic studies.',
            "major_takeaway": 'RR = incidence exposed / incidence unexposed. CI excluding 1.0 means p < 0.05. RR measures association strength but does not prove causation.',
        }
    },
    {
        "stem": 'A clinical trial randomly assigns 200 patients with hypertension to receive either a new antihypertensive drug or placebo. Researchers and patients are blinded to treatment assignment. After 12 weeks, mean blood pressure reduction is significantly greater in the drug group (p < 0.01). Which of the following biases is most effectively eliminated by randomization?',
        "system": QuestionSystem.MULTISYSTEM,
        "discipline": QuestionDiscipline.BIOSTATISTICS_EPIDEMIOLOGY,
        "exam": QuestionExam.STEP_1,
        "difficulty": QuestionDifficulty.EASY,
        "correct_label": 'D',
        "options": [
            {"label": 'A', "text": 'Recall bias', "order": 1},
            {"label": 'B', "text": 'Lead-time bias', "order": 2},
            {"label": 'C', "text": 'Observer bias', "order": 3},
            {"label": 'D', "text": 'Selection bias (confounding by indication)', "order": 4},
            {"label": 'E', "text": 'Publication bias', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Randomization balances known and unknown confounders between groups, eliminating selection bias (confounding by indication). Blinding eliminates observer/performance bias. In observational studies, treatment groups may differ systematically (sicker patients get different treatments), leading to confounding by indication.',
            "distractors_rationale": {
                'A': 'Recall bias is minimized by prospective data collection, not randomization.',
                'B': 'Lead-time bias affects screening studies, unrelated to randomization.',
                'C': 'Observer bias is minimized by blinding, not randomization.',
                'E': 'Publication bias is about which studies get published, unrelated to trial design.',
            },
            "educational_objective": 'Identify which biases randomization and blinding address in clinical trials.',
            "major_takeaway": 'Randomization eliminates selection bias/confounding by indication. Blinding eliminates performance/detection bias. The RCT is the gold standard for establishing efficacy.',
        }
    },
    # ========================================================================
    # Ethics (3 questions)
    # ========================================================================
    {
        "stem": "A 78-year-old man with advanced dementia and no advance directive develops acute respiratory failure requiring mechanical ventilation. His adult children disagree about whether to intubate: one wants 'everything done,' while the other believes their father would not want to live on life support. Which of the following is the most appropriate ethical framework for decision-making?",
        "system": QuestionSystem.MULTISYSTEM,
        "discipline": QuestionDiscipline.ETHICS,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'C',
        "options": [
            {"label": 'A', "text": "Follow the eldest child's decision as the default surrogate", "order": 1},
            {"label": 'B', "text": 'Provide mechanical ventilation while the family deliberates', "order": 2},
            {"label": 'C', "text": "Use substituted judgment based on the patient's previously expressed wishes, or if unknown, base decisions on the patient's best interests", "order": 3},
            {"label": 'D', "text": 'Refer the case to the hospital ethics committee for a binding decision', "order": 4},
            {"label": 'E', "text": "Defer to the attending physician's clinical judgment", "order": 5},
        ],
        "explanation": {
            "correct_rationale": "When a patient lacks decision-making capacity and has no advance directive, surrogate decision-makers should use substituted judgment (what the patient would have wanted based on known values/beliefs). If the patient's wishes are unknown, the best interests standard applies. Ethics committees provide recommendations but do not make binding decisions.",
            "distractors_rationale": {
                'A': "No hierarchy based on birth order exists; decisions should be based on patient's wishes, not family hierarchy.",
                'B': 'In an emergency, life-sustaining treatment should be provided, but once the situation is stable, the ethical framework should guide decisions about continuing care.',
                'D': 'Ethics committees provide consultation and recommendations, not binding decisions.',
                'E': "Physician's judgment does not override the patient's autonomy and surrogate decision-making.",
            },
            "educational_objective": 'Apply ethical principles of surrogate decision-making for incapacitated patients.',
            "major_takeaway": "Surrogate decision-making: substituted judgment (patient's known wishes) > best interests (what benefits patient most). Ethics committee = consultation, not binding. Advance directives guide care.",
        }
    },
    {
        "stem": 'A 16-year-old girl presents to the clinic requesting oral contraceptives. She is sexually active and does not want her parents to know. She is mature and understands the risks and benefits. Which of the following is the most appropriate course of action?',
        "system": QuestionSystem.REPRODUCTIVE,
        "discipline": QuestionDiscipline.ETHICS,
        "exam": QuestionExam.STEP_2_CK,
        "difficulty": QuestionDifficulty.MEDIUM,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Refuse to prescribe because she is a minor and requires parental consent', "order": 1},
            {"label": 'B', "text": 'Inform her parents since she is under 18', "order": 2},
            {"label": 'C', "text": 'Prescribe oral contraceptives and inform her parents afterward', "order": 3},
            {"label": 'D', "text": 'Refer her to another physician to avoid legal liability', "order": 4},
            {"label": 'E', "text": 'Prescribe oral contraceptives and maintain confidentiality, as minors can consent to contraceptive services without parental permission', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'Minors can consent to contraceptive services, STI testing/treatment, and prenatal care without parental consent under federal and most state laws (Title X). Confidentiality should be maintained. The mature minor doctrine recognizes that some minors have capacity to make informed decisions about certain healthcare services. Encouraging family communication is appropriate but not mandatory.',
            "distractors_rationale": {
                'A': 'Parental consent is not required for contraceptive services for minors.',
                'B': 'Confidentiality should be maintained; informing parents without consent violates privacy.',
                'C': "Prescribing is appropriate but informing parents without the patient's consent is a breach of confidentiality.",
                'D': 'Referring the patient is not necessary; the physician can legally prescribe.',
            },
            "educational_objective": 'Apply legal and ethical principles regarding minor consent for reproductive health services.',
            "major_takeaway": 'Minors can consent to contraception, STI testing, and pregnancy-related care without parental consent. Confidentiality must be maintained. Encourage but do not require family involvement.',
        }
    },
    {
        "stem": 'A 65-year-old man with metastatic pancreatic cancer and severe pain is on high-dose opioids. He develops respiratory depression (RR 6) and is somnolent. His family requests that he not be intubated because his advance directive states no life-sustaining treatment. The nursing staff is concerned about opioid toxicity and wants to administer naloxone. Which of the following is the most appropriate next step?',
        "system": QuestionSystem.MULTISYSTEM,
        "discipline": QuestionDiscipline.ETHICS,
        "exam": QuestionExam.STEP_3,
        "difficulty": QuestionDifficulty.HARD,
        "correct_label": 'E',
        "options": [
            {"label": 'A', "text": 'Administer naloxone immediately to reverse respiratory depression', "order": 1},
            {"label": 'B', "text": 'Intubate as an emergency measure despite the advance directive', "order": 2},
            {"label": 'C', "text": 'Continue observation without intervention as per the advance directive', "order": 3},
            {"label": 'D', "text": 'Reduce the opioid dose and monitor closely', "order": 4},
            {"label": 'E', "text": 'Administer low-dose naloxone to partially reverse respiratory depression while preserving pain control, and clarify goals of care with the family', "order": 5},
        ],
        "explanation": {
            "correct_rationale": 'This is the principle of double effect: providing opioids for pain control may cause respiratory depression, but the intent is pain relief. Administering low-dose naloxone (titrated) can improve respiratory status without fully reversing analgesia. The advance directive against life support does not preclude palliative measures. Goals of care should be clarified with the family.',
            "distractors_rationale": {
                'A': 'Full-dose naloxone may precipitate severe pain and withdrawal; it should be used cautiously.',
                'B': "Intubation would violate the patient's advance directive.",
                'C': 'Observation alone without addressing respiratory depression may hasten death unacceptably.',
                'D': 'Simply reducing the dose may not address the acute respiratory depression.',
            },
            "educational_objective": 'Apply the principle of double effect and palliative sedation in end-of-life care.',
            "major_takeaway": 'Principle of double effect: an action with good effect (pain relief) is permissible even if it has a foreseeable bad effect (respiratory depression), as long as the bad effect is not intended. Titrated naloxone for opioid-induced respiratory depression can preserve analgesia.',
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
