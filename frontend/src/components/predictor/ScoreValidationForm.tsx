"use client"

import { useState } from "react"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { predictor } from "@/lib/api"

export function ScoreValidationForm() {
  const [exam, setExam] = useState("step_1")
  const [score, setScore] = useState("")
  const [dateTaken, setDateTaken] = useState("")
  const [submitting, setSubmitting] = useState(false)
  const [success, setSuccess] = useState(false)
  const [error, setError] = useState("")

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setSubmitting(true)
    setError("")
    setSuccess(false)

    try {
      await predictor.validate({
        exam,
        score: parseInt(score, 10),
        date_taken: dateTaken,
      })
      setSuccess(true)
      setScore("")
      setDateTaken("")
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to submit")
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Submit Your Score</CardTitle>
        <CardDescription>
          Taken the exam? Let us know your real score for validation.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="exam">Exam</Label>
            <select
              id="exam"
              value={exam}
              onChange={(e) => setExam(e.target.value)}
              className="flex h-10 w-full rounded-md border border-neutral-200 bg-white px-3 py-2 text-sm ring-offset-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-neutral-900 focus-visible:ring-offset-2"
            >
              <option value="step_1">Step 1</option>
              <option value="step_2_ck">Step 2 CK</option>
            </select>
          </div>
          <div className="space-y-2">
            <Label htmlFor="score">Score</Label>
            <Input
              id="score"
              type="number"
              value={score}
              onChange={(e) => setScore(e.target.value)}
              placeholder={exam === "step_1" ? "Pass / Fail" : "Score (150-280)"}
              required
            />
          </div>
          <div className="space-y-2">
            <Label htmlFor="date">Date Taken</Label>
            <Input
              id="date"
              type="date"
              value={dateTaken}
              onChange={(e) => setDateTaken(e.target.value)}
              required
            />
          </div>
          {error && <p className="text-sm text-red-600">{error}</p>}
          {success && (
            <p className="text-sm text-green-600">Score submitted. Thank you!</p>
          )}
          <Button type="submit" disabled={submitting} className="w-full">
            {submitting ? "Submitting..." : "Submit"}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
