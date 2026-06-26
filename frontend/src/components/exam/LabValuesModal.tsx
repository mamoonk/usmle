"use client"

import { X } from "lucide-react"
import { cn } from "@/lib/utils"

interface LabValue {
  name: string
  range: string
  unit: string
}

interface LabCategory {
  name: string
  values: LabValue[]
}

const LAB_CATEGORIES: LabCategory[] = [
  {
    name: "Complete Blood Count (CBC)",
    values: [
      { name: "WBC", range: "4,500–11,000", unit: "/μL" },
      { name: "RBC (Male)", range: "4.5–5.5", unit: "×10⁶/μL" },
      { name: "RBC (Female)", range: "4.0–5.0", unit: "×10⁶/μL" },
      { name: "Hemoglobin (Male)", range: "13.5–17.5", unit: "g/dL" },
      { name: "Hemoglobin (Female)", range: "12.0–16.0", unit: "g/dL" },
      { name: "Hematocrit (Male)", range: "41–53", unit: "%" },
      { name: "Hematocrit (Female)", range: "36–46", unit: "%" },
      { name: "Platelets", range: "150,000–450,000", unit: "/μL" },
      { name: "MCV", range: "80–100", unit: "fL" },
      { name: "MCH", range: "27–34", unit: "pg" },
      { name: "MCHC", range: "32–36", unit: "g/dL" },
      { name: "RDW", range: "11.5–14.5", unit: "%" },
      { name: "Neutrophils", range: "40–70", unit: "%" },
      { name: "Lymphocytes", range: "20–40", unit: "%" },
      { name: "Monocytes", range: "2–8", unit: "%" },
      { name: "Eosinophils", range: "1–4", unit: "%" },
      { name: "Basophils", range: "0.5–1", unit: "%" },
    ],
  },
  {
    name: "Basic Metabolic Panel (BMP)",
    values: [
      { name: "Sodium", range: "135–145", unit: "mEq/L" },
      { name: "Potassium", range: "3.5–5.0", unit: "mEq/L" },
      { name: "Chloride", range: "95–105", unit: "mEq/L" },
      { name: "Bicarbonate", range: "22–28", unit: "mEq/L" },
      { name: "BUN", range: "7–20", unit: "mg/dL" },
      { name: "Creatinine", range: "0.6–1.2", unit: "mg/dL" },
      { name: "Glucose (Fasting)", range: "70–110", unit: "mg/dL" },
      { name: "Calcium", range: "8.5–10.5", unit: "mg/dL" },
      { name: "Albumin", range: "3.5–5.0", unit: "g/dL" },
    ],
  },
  {
    name: "Liver Function Tests (LFTs)",
    values: [
      { name: "ALT", range: "10–40", unit: "U/L" },
      { name: "AST", range: "10–40", unit: "U/L" },
      { name: "ALP", range: "30–120", unit: "U/L" },
      { name: "GGT", range: "5–40", unit: "U/L" },
      { name: "Total Bilirubin", range: "0.3–1.0", unit: "mg/dL" },
      { name: "Direct Bilirubin", range: "0.0–0.3", unit: "mg/dL" },
      { name: "Albumin", range: "3.5–5.0", unit: "g/dL" },
      { name: "Total Protein", range: "6.0–8.0", unit: "g/dL" },
      { name: "PT", range: "11–13.5", unit: "sec" },
    ],
  },
  {
    name: "Coagulation",
    values: [
      { name: "PT", range: "11–13.5", unit: "sec" },
      { name: "aPTT", range: "25–35", unit: "sec" },
      { name: "INR", range: "0.8–1.2", unit: "" },
      { name: "Fibrinogen", range: "200–400", unit: "mg/dL" },
    ],
  },
  {
    name: "Arterial Blood Gas (ABG)",
    values: [
      { name: "pH", range: "7.35–7.45", unit: "" },
      { name: "PaCO₂", range: "35–45", unit: "mmHg" },
      { name: "PaO₂", range: "80–100", unit: "mmHg" },
      { name: "HCO₃", range: "22–28", unit: "mEq/L" },
      { name: "O₂ Saturation", range: "95–100", unit: "%" },
      { name: "Base Excess", range: "-2 to +2", unit: "mEq/L" },
    ],
  },
  {
    name: "Lipid Panel",
    values: [
      { name: "Total Cholesterol", range: "<200", unit: "mg/dL" },
      { name: "LDL", range: "<130", unit: "mg/dL" },
      { name: "HDL (Male)", range: ">40", unit: "mg/dL" },
      { name: "HDL (Female)", range: ">50", unit: "mg/dL" },
      { name: "Triglycerides", range: "<150", unit: "mg/dL" },
    ],
  },
  {
    name: "Thyroid Function",
    values: [
      { name: "TSH", range: "0.4–4.0", unit: "mIU/L" },
      { name: "Free T₄", range: "0.8–1.8", unit: "ng/dL" },
      { name: "Free T₃", range: "2.3–4.2", unit: "pg/mL" },
    ],
  },
  {
    name: "Urinalysis",
    values: [
      { name: "Specific Gravity", range: "1.001–1.035", unit: "" },
      { name: "pH", range: "4.5–8.0", unit: "" },
      { name: "Protein", range: "Negative", unit: "" },
      { name: "Glucose", range: "Negative", unit: "" },
      { name: "Ketones", range: "Negative", unit: "" },
      { name: "RBCs", range: "0–2", unit: "/HPF" },
      { name: "WBCs", range: "0–5", unit: "/HPF" },
    ],
  },
  {
    name: "Other",
    values: [
      { name: "HbA1c", range: "<5.7", unit: "%" },
      { name: "Iron", range: "65–175", unit: "μg/dL" },
      { name: "Ferritin", range: "15–200", unit: "ng/mL" },
      { name: "TIBC", range: "250–450", unit: "μg/dL" },
      { name: "Vitamin B₁₂", range: "200–900", unit: "pg/mL" },
      { name: "Folate", range: "3–20", unit: "ng/mL" },
      { name: "Uric Acid", range: "3.5–7.2", unit: "mg/dL" },
      { name: "CRP", range: "<1.0", unit: "mg/dL" },
      { name: "ESR (Male)", range: "0–15", unit: "mm/hr" },
      { name: "ESR (Female)", range: "0–20", unit: "mm/hr" },
      { name: "Amylase", range: "30–110", unit: "U/L" },
      { name: "Lipase", range: "10–85", unit: "U/L" },
      { name: "CK-MB", range: "0–5", unit: "ng/mL" },
      { name: "Troponin I", range: "<0.04", unit: "ng/mL" },
      { name: "BNP", range: "<100", unit: "pg/mL" },
      { name: "Lactate", range: "0.5–2.0", unit: "mmol/L" },
      { name: "Ammonia", range: "15–55", unit: "μmol/L" },
    ],
  },
]

interface LabValuesModalProps {
  open: boolean
  onClose: () => void
}

export default function LabValuesModal({ open, onClose }: LabValuesModalProps) {
  if (!open) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50">
      <div className="relative mx-4 flex h-[80vh] max-h-[600px] w-full max-w-2xl flex-col rounded-lg bg-white shadow-xl">
        <div className="flex items-center justify-between border-b border-neutral-200 px-4 py-3">
          <h2 className="text-base font-semibold">Lab Values Reference</h2>
          <button
            onClick={onClose}
            className="rounded-md p-1 text-neutral-400 hover:bg-neutral-100 hover:text-neutral-600"
          >
            <X className="h-5 w-5" />
          </button>
        </div>
        <div className="flex-1 overflow-y-auto p-4">
          <div className="space-y-6">
            {LAB_CATEGORIES.map((category) => (
              <div key={category.name}>
                <h3 className="mb-2 text-sm font-semibold text-blue-700">{category.name}</h3>
                <div className="overflow-hidden rounded-lg border border-neutral-200">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="bg-neutral-50">
                        <th className="px-3 py-1.5 text-left font-medium text-neutral-600">Test</th>
                        <th className="px-3 py-1.5 text-left font-medium text-neutral-600">Reference Range</th>
                        <th className="px-3 py-1.5 text-left font-medium text-neutral-600">Unit</th>
                      </tr>
                    </thead>
                    <tbody>
                      {category.values.map((lab) => (
                        <tr key={lab.name} className="border-t border-neutral-100">
                          <td className="px-3 py-1.5 text-neutral-800">{lab.name}</td>
                          <td className="px-3 py-1.5 text-neutral-600">{lab.range}</td>
                          <td className="px-3 py-1.5 text-neutral-500">{lab.unit}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
