"use client"

import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { CheckCircle2, XCircle, Target, Lightbulb, BookOpen } from "lucide-react"

interface DistractorInfo {
  text: string
  is_correct: boolean
  rationale: string
}

interface AiExplanationProps {
  stem: string
  correct_answer: string
  correct_rationale: string
  distractors_rationale: Record<string, DistractorInfo>
  educational_objective: string
  major_takeaway: string
  references: Record<string, unknown> | null
  confidence: string
  selected_label?: string
  was_correct?: boolean
}

export function AiExplanation({
  stem,
  correct_answer,
  correct_rationale,
  distractors_rationale,
  educational_objective,
  major_takeaway,
  references,
  confidence,
  selected_label,
  was_correct,
}: AiExplanationProps) {
  const confidenceColor =
    confidence === "high" ? "text-green-600 bg-green-50 border-green-200" :
    confidence === "medium" ? "text-yellow-600 bg-yellow-50 border-yellow-200" :
    "text-red-600 bg-red-50 border-red-200"

  const distractorEntries = Object.entries(distractors_rationale || {})

  return (
    <div className="space-y-4">
      {was_correct !== undefined && (
        <div className={`flex items-center gap-2 rounded-lg border p-3 text-sm ${
          was_correct ? "border-green-200 bg-green-50 text-green-700" : "border-red-200 bg-red-50 text-red-700"
        }`}>
          {was_correct ? (
            <CheckCircle2 className="h-4 w-4" />
          ) : (
            <XCircle className="h-4 w-4" />
          )}
          <span className="font-medium">{was_correct ? "Correct!" : "Incorrect"}</span>
          {selected_label && <span className="text-neutral-500">(Selected: {selected_label})</span>}
        </div>
      )}

      <Card>
        <CardHeader className="pb-3">
          <div className="flex items-start justify-between">
            <CardTitle className="text-base">Question</CardTitle>
            <span className={`rounded-full border px-2.5 py-0.5 text-xs font-medium ${confidenceColor}`}>
              {confidence} confidence
            </span>
          </div>
        </CardHeader>
        <CardContent>
          <p className="text-sm leading-relaxed text-neutral-700">{stem}</p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-3">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="h-4 w-4 text-green-600" />
            <CardTitle className="text-base">Correct Answer</CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <p className="mb-3 font-medium text-green-700">{correct_answer}</p>
          <div className="rounded-lg bg-blue-50 p-3">
            <p className="text-sm leading-relaxed text-neutral-700">{correct_rationale}</p>
          </div>
        </CardContent>
      </Card>

      {distractorEntries.length > 0 && (
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <XCircle className="h-4 w-4 text-red-500" />
              <CardTitle className="text-base">Distractor Analysis</CardTitle>
            </div>
          </CardHeader>
          <CardContent className="space-y-3">
            {distractorEntries.map(([label, info]) => (
              <div key={label} className="rounded-lg border border-neutral-100 bg-neutral-50 p-3">
                <div className="mb-1 flex items-center gap-2">
                  <span className="rounded bg-neutral-200 px-1.5 py-0.5 text-xs font-mono font-bold">{label}</span>
                  <span className="text-sm font-medium text-neutral-700">{info.text}</span>
                  {info.is_correct && <Badge variant="outline" className="text-green-600 border-green-200">Correct</Badge>}
                </div>
                {info.rationale && (
                  <p className="mt-1 text-xs leading-relaxed text-neutral-500">{info.rationale}</p>
                )}
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader className="pb-3">
          <div className="flex items-center gap-2">
            <Target className="h-4 w-4 text-blue-600" />
            <CardTitle className="text-base">Educational Objective</CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-neutral-700">{educational_objective}</p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-3">
          <div className="flex items-center gap-2">
            <Lightbulb className="h-4 w-4 text-yellow-600" />
            <CardTitle className="text-base">High-Yield Takeaway</CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <p className="rounded-lg border border-yellow-100 bg-yellow-50 p-3 text-sm font-medium text-yellow-800">
            {major_takeaway}
          </p>
        </CardContent>
      </Card>

      {references && Object.keys(references).length > 0 && (
        <Card>
          <CardHeader className="pb-3">
            <div className="flex items-center gap-2">
              <BookOpen className="h-4 w-4 text-neutral-600" />
              <CardTitle className="text-base">References</CardTitle>
            </div>
          </CardHeader>
          <CardContent>
            <ul className="space-y-1 text-sm text-neutral-500">
              {Object.entries(references).map(([key, value]) => (
                <li key={key}>{key}: {String(value)}</li>
              ))}
            </ul>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
