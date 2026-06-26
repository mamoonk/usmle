"use client"

import { useEffect, useState } from "react"
import { useParams, useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from "@/components/ui/card"
import { questions } from "@/lib/api"

interface Option {
  id: string
  label: string
  text: string
  order: number
}

interface Explanation {
  correct_rationale: string
  distractors_rationale: Record<string, string>
  educational_objective: string
  major_takeaway: string
}

interface QuestionData {
  id: string
  stem: string
  system: string
  discipline: string
  exam: string
  difficulty: string
  options: Option[]
  explanation: Explanation | null
}

export default function QuestionPage() {
  const { id } = useParams<{ id: string }>()
  const router = useRouter()
  const [question, setQuestion] = useState<QuestionData | null>(null)
  const [selected, setSelected] = useState<string | null>(null)
  const [submitted, setSubmitted] = useState(false)
  const [result, setResult] = useState<{ is_correct: boolean; correct_option_id: string; explanation: Explanation | null } | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    questions.get(id)
      .then(setQuestion)
      .catch(() => router.push("/dashboard/questions"))
      .finally(() => setLoading(false))
  }, [id, router])

  async function handleSubmit() {
    if (!selected) return
    try {
      const res = await questions.submit(question!.id, selected)
      setResult(res)
      setSubmitted(true)
    } catch (e) {
      console.error(e)
    }
  }

  if (loading) {
    return <div className="mx-auto max-w-3xl p-6 text-sm text-neutral-400">Loading question...</div>
  }

  if (!question) {
    return <div className="mx-auto max-w-3xl p-6 text-sm text-neutral-400">Question not found.</div>
  }

  const correctId = result?.correct_option_id

  return (
    <div className="mx-auto max-w-3xl space-y-6 p-6">
      <Button variant="ghost" size="sm" onClick={() => router.push("/dashboard/questions")}>
        &larr; Back to Q-Bank
      </Button>

      <Card>
        <CardHeader>
          <div className="flex flex-wrap gap-2">
            <span className="rounded-full bg-blue-50 px-2 py-0.5 text-xs font-medium text-blue-600">
              {question.exam.replace("_", " ").toUpperCase()}
            </span>
            <span className="rounded-full bg-neutral-100 px-2 py-0.5 text-xs text-neutral-600">
              {question.system.replace("_", " ")}
            </span>
          </div>
          <CardTitle className="mt-2 text-base font-normal leading-relaxed">
            {question.stem}
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {question.options
            .sort((a, b) => a.order - b.order)
            .map((opt) => {
              let borderClass = "border-neutral-200 hover:border-neutral-300"
              if (submitted) {
                if (opt.id === correctId) {
                  borderClass = "border-green-500 bg-green-50"
                } else if (opt.id === selected && selected !== correctId) {
                  borderClass = "border-red-500 bg-red-50"
                } else {
                  borderClass = "border-neutral-200 opacity-60"
                }
              } else if (selected === opt.id) {
                borderClass = "border-blue-500 bg-blue-50"
              }

              return (
                <button
                  key={opt.id}
                  className={`flex w-full items-start gap-3 rounded-lg border p-4 text-left text-sm transition-colors ${borderClass}`}
                  onClick={() => !submitted && setSelected(opt.id)}
                  disabled={submitted}
                >
                  <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-current text-xs font-medium">
                    {opt.label}
                  </span>
                  <span className="pt-0.5">{opt.text}</span>
                </button>
              )
            })}
        </CardContent>
        <CardFooter className="flex justify-between">
          <div className="text-sm text-neutral-500">
            {submitted && result && (
              <span className={result.is_correct ? "text-green-600 font-medium" : "text-red-600 font-medium"}>
                {result.is_correct ? "Correct!" : "Incorrect"}
              </span>
            )}
          </div>
          {!submitted ? (
            <Button onClick={handleSubmit} disabled={!selected}>
              Submit Answer
            </Button>
          ) : (
            <Button variant="outline" onClick={() => router.push("/dashboard/questions")}>
              Next Question
            </Button>
          )}
        </CardFooter>
      </Card>

      {submitted && result?.explanation && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Explanation</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <h4 className="mb-1 text-sm font-medium text-green-700">Why this is correct</h4>
              <p className="text-sm text-neutral-600">{result.explanation.correct_rationale}</p>
            </div>
            <div>
              <h4 className="mb-1 text-sm font-medium text-neutral-700">Educational Objective</h4>
              <p className="text-sm text-neutral-600">{result.explanation.educational_objective}</p>
            </div>
            <div>
              <h4 className="mb-1 text-sm font-medium text-blue-700">Major Takeaway</h4>
              <p className="text-sm text-neutral-600">{result.explanation.major_takeaway}</p>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
