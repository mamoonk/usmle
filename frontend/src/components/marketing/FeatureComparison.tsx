import { Check, X } from "lucide-react"

const features = [
  { name: "Q-Bank (3,000+ questions)", usmle: true, uworld: true, amboss: true, sketchy: false },
  { name: "Mock NBME Exams", usmle: true, uworld: true, amboss: true, sketchy: false },
  { name: "AI-Powered Tutor", usmle: true, uworld: false, amboss: false, sketchy: false },
  { name: "Adaptive Spaced Repetition", usmle: true, uworld: false, amboss: true, sketchy: false },
  { name: "Integrated SRS + Q-Bank", usmle: true, uworld: false, amboss: false, sketchy: false },
  { name: "CCS (Computer-based Case Sims)", usmle: true, uworld: false, amboss: false, sketchy: false },
  { name: "Detailed Analytics & Peer Comparison", usmle: true, uworld: false, amboss: false, sketchy: false },
  { name: "AI-Generated Study Plans", usmle: true, uworld: false, amboss: false, sketchy: false },
  { name: "Modern 2026 Interface", usmle: true, uworld: false, amboss: false, sketchy: false },
  { name: "2026 NBME Content Updates", usmle: true, uworld: "partial" as const, amboss: "partial" as const, sketchy: false },
  { name: "Anki Export / Import", usmle: true, uworld: false, amboss: true, sketchy: false },
  { name: "Price (Monthly)", usmle: "$29/mo", uworld: "$159/3mo", amboss: "$399/6mo", sketchy: "N/A" },
]

const products = ["usmle", "uworld", "amboss", "sketchy"] as const
const productLabels: Record<string, string> = {
  usmle: "USMLE Prep",
  uworld: "UWorld",
  amboss: "Amboss",
  sketchy: "Sketchy",
}
const productColors: Record<string, string> = {
  usmle: "text-blue-600",
  uworld: "text-red-500",
  amboss: "text-emerald-600",
  sketchy: "text-purple-600",
}

function Cell({ value }: { value: boolean | string }) {
  if (value === true) return <Check className="mx-auto h-5 w-5 text-green-600" />
  if (value === false) return <X className="mx-auto h-5 w-5 text-neutral-300" />
  return <span className="text-xs text-neutral-500">{value}</span>
}

export default function FeatureComparison() {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b border-neutral-200">
            <th className="py-3 pr-4 font-medium text-neutral-500">Feature</th>
            {products.map((p) => (
              <th key={p} className={`px-3 py-3 text-center font-semibold ${productColors[p]}`}>
                {productLabels[p]}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {features.map((f) => (
            <tr key={f.name} className="border-b border-neutral-100">
              <td className="py-3 pr-4 text-neutral-700">{f.name}</td>
              {products.map((p) => (
                <td key={p} className="px-3 py-3 text-center">
                  <Cell value={f[p]} />
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
