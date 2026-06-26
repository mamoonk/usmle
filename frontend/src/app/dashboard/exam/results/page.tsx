"use client"

import { Suspense, useState, useEffect } from "react"
import { useRouter, useSearchParams } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { CheckCircle, XCircle, Clock, ArrowLeft, BarChart3 } from "lucide-react"
import { cn } from "@/lib/utils"

interface BlockResult {
  score: number
  total: number
  timeSpent: number
  answers?: { questionId: string; selectedOptionId: string | null; marked: boolean }[]
  questions?: { id: string; stem: string; correctOptionId?: string }[]
}

function ResultsContent() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const [blocks, setBlocks] = useState<BlockResult[]>([])
  const [expandedBlock, setExpandedBlock] = useState<number | null>(null)

  useEffect(() => {
    try {
      const raw = searchParams.get("blocks")
      if (raw) {
        const parsed = JSON.parse(decodeURIComponent(raw))
        setBlocks(Array.isArray(parsed) ? parsed : [])
      }
    } catch {
      setBlocks([])
    }
  }, [searchParams])

  const totalCorrect = blocks.reduce((s, b) => s + (b.score || 0), 0)
  const totalQuestions = blocks.reduce((s, b) => s + (b.total || 0), 0)
  const totalTime = blocks.reduce((s, b) => s + (b.timeSpent || 0), 0)
  const accuracy = totalQuestions > 0 ? Math.round((totalCorrect / totalQuestions) * 100) : 0

  if (blocks.length === 0) {
    return (
      <div className="mx-auto max-w-2xl space-y-6 p-6">
        <div className="text-center">
          <BarChart3 className="mx-auto mb-2 h-12 w-12 text-neutral-300" />
          <h1 className="text-2xl font-bold">No Results Available</h1>
          <p className="mt-1 text-sm text-neutral-500">
            Complete an exam first to see detailed results.
          </p>
          <Button className="mt-4" onClick={() => router.push("/dashboard/exam")}>
            Take an Exam
          </Button>
        </div>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-4xl space-y-8 p-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="sm" onClick={() => router.push("/dashboard/exam")}>
          <ArrowLeft className="mr-1 h-4 w-4" /> Back to Exam
        </Button>
        <div>
          <h1 className="text-2xl font-bold">Exam Results</h1>
          <p className="text-sm text-neutral-500">Detailed performance review</p>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Score</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold text-blue-700">
              {totalCorrect}/{totalQuestions}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Accuracy</CardTitle>
          </CardHeader>
          <CardContent>
            <p className={cn(
              "text-2xl font-bold",
              accuracy >= 70 ? "text-green-600" : accuracy >= 50 ? "text-amber-600" : "text-red-600"
            )}>
              {accuracy}%
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Total Time</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold text-neutral-800">
              {Math.floor(totalTime / 60)}m {totalTime % 60}s
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Blocks</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold text-neutral-800">{blocks.length}</p>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Block-by-Block Review</CardTitle>
          <CardDescription>Click on a block to expand and review questions</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {blocks.map((block, bi) => {
            const blockAcc = block.total > 0 ? Math.round(((block.score || 0) / block.total) * 100) : 0
            return (
              <div key={bi} className="rounded-lg border border-neutral-200">
                <button
                  onClick={() => setExpandedBlock(expandedBlock === bi ? null : bi)}
                  className="flex w-full items-center justify-between px-4 py-3 text-left transition-colors hover:bg-neutral-50"
                >
                  <div className="flex items-center gap-3">
                    <span className="text-sm font-medium text-neutral-700">Block {bi + 1}</span>
                    <div className="flex items-center gap-2 text-xs text-neutral-500">
                      <span className="flex items-center gap-1">
                        <CheckCircle className="h-3 w-3 text-green-500" />
                        {block.score || 0}
                      </span>
                      <span className="flex items-center gap-1">
                        <XCircle className="h-3 w-3 text-red-500" />
                        {(block.total || 0) - (block.score || 0)}
                      </span>
                      <span className="flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        {Math.floor((block.timeSpent || 0) / 60)}m
                      </span>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="h-2 w-20 overflow-hidden rounded-full bg-neutral-100">
                      <div
                        className={cn(
                          "h-full rounded-full transition-all",
                          blockAcc >= 70
                            ? "bg-green-500"
                            : blockAcc >= 50
                              ? "bg-amber-500"
                              : "bg-red-500"
                        )}
                        style={{ width: `${blockAcc}%` }}
                      />
                    </div>
                    <span className="text-xs font-medium text-neutral-600">{blockAcc}%</span>
                  </div>
                </button>

                {expandedBlock === bi && (
                  <div className="border-t border-neutral-100 px-4 py-3">
                    <p className="text-sm text-neutral-400">
                      {block.questions
                        ? "Detailed question-level review will appear here in a future update."
                        : "Question-level detail is available when answers are recorded per question."}
                    </p>
                    {block.score !== undefined && (
                      <div className="mt-3 grid grid-cols-5 gap-1">
                        {Array.from({ length: block.total || 20 }).map((_, qi) => (
                          <div
                            key={qi}
                            className={cn(
                              "flex h-8 items-center justify-center rounded text-xs font-medium",
                              qi < (block.score || 0)
                                ? "bg-green-100 text-green-700"
                                : "bg-red-100 text-red-700"
                            )}
                          >
                            {qi + 1}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            )
          })}
        </CardContent>
      </Card>

      <div className="flex gap-3">
        <Button
          variant="outline"
          className="flex-1"
          onClick={() => router.push("/dashboard/exam")}
        >
          Take Another Exam
        </Button>
        <Button
          variant="ghost"
          className="flex-1"
          onClick={() => router.push("/dashboard")}
        >
          Back to Dashboard
        </Button>
      </div>
    </div>
  )
}

export default function ExamResultsPage() {
  return (
    <Suspense fallback={<div className="p-6 text-sm text-neutral-400">Loading results...</div>}>
      <ResultsContent />
    </Suspense>
  )
}
