"use client"

import { useState, useCallback } from "react"
import { useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Clock, Brain, Trophy, ArrowRight, Stethoscope } from "lucide-react"
import ExamBlock from "@/components/exam/ExamBlock"
import { cn } from "@/lib/utils"

type ExamStep = "select" | "instructions" | "block" | "complete"
type ExamType = "step1" | "step2"

interface BlockResult {
  score: number
  total: number
  timeSpent: number
}

export default function ExamPage() {
  const router = useRouter()
  const [step, setStep] = useState<ExamStep>("select")
  const [examType, setExamType] = useState<ExamType>("step1")
  const [currentBlock, setCurrentBlock] = useState(0)
  const [blockResults, setBlockResults] = useState<BlockResult[]>([])

  const totalBlocks = examType === "step1" ? 14 : 16
  const questionsPerBlock = 20

  const handleBlockComplete = useCallback(
    (result: BlockResult) => {
      const newResults = [...blockResults, result]
      setBlockResults(newResults)
      if (currentBlock + 1 < totalBlocks) {
        setCurrentBlock((b) => b + 1)
      } else {
        setStep("complete")
      }
    },
    [currentBlock, totalBlocks, blockResults]
  )

  const totalCorrect = blockResults.reduce((sum, r) => sum + r.score, 0)
  const totalTime = blockResults.reduce((sum, r) => sum + r.timeSpent, 0)

  if (step === "block") {
    return (
      <ExamBlock
        blockIndex={currentBlock}
        onComplete={(r) => handleBlockComplete(r)}
        onExit={() => {
          setStep("select")
          setCurrentBlock(0)
          setBlockResults([])
        }}
      />
    )
  }

  if (step === "complete") {
    const totalQuestions = blockResults.reduce((sum, r) => sum + r.total, 0)
    return (
      <div className="mx-auto max-w-2xl space-y-6 p-6">
        <div className="text-center">
          <Trophy className="mx-auto mb-2 h-12 w-12 text-yellow-500" />
          <h1 className="text-2xl font-bold">Exam Complete!</h1>
          <p className="mt-1 text-sm text-neutral-500">
            {examType === "step1" ? "USMLE Step 1" : "USMLE Step 2 CK"} &middot; {totalBlocks} blocks
          </p>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Score Summary</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-3 gap-4 text-center">
              <div className="rounded-lg bg-blue-50 p-4">
                <p className="text-2xl font-bold text-blue-700">
                  {totalCorrect}/{totalQuestions}
                </p>
                <p className="text-xs text-neutral-500">Correct</p>
              </div>
              <div className="rounded-lg bg-green-50 p-4">
                <p className="text-2xl font-bold text-green-700">
                  {totalQuestions > 0 ? Math.round((totalCorrect / totalQuestions) * 100) : 0}%
                </p>
                <p className="text-xs text-neutral-500">Accuracy</p>
              </div>
              <div className="rounded-lg bg-amber-50 p-4">
                <p className="text-2xl font-bold text-amber-700">
                  {Math.floor(totalTime / 60)}m {totalTime % 60}s
                </p>
                <p className="text-xs text-neutral-500">Total Time</p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Block Breakdown</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {blockResults.map((r, i) => (
                <div
                  key={i}
                  className="flex items-center justify-between rounded-md border border-neutral-100 px-3 py-2 text-sm"
                >
                  <span className="text-neutral-500">Block {i + 1}</span>
                  <div className="flex items-center gap-4">
                    <span className="text-neutral-600">
                      {Math.floor(r.timeSpent / 60)}m {r.timeSpent % 60}s
                    </span>
                    <span className="font-medium text-neutral-800">
                      {r.score}/{r.total}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
          <CardFooter>
            <Button
              className="w-full"
              onClick={() => router.push("/dashboard/exam/results") + "?blocks=" + encodeURIComponent(JSON.stringify(blockResults))}
            >
              Review Detailed Results
            </Button>
          </CardFooter>
        </Card>

        <div className="flex gap-3">
          <Button
            variant="outline"
            className="flex-1"
            onClick={() => {
              setStep("select")
              setCurrentBlock(0)
              setBlockResults([])
            }}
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

  return (
    <div className="mx-auto max-w-3xl space-y-6 p-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">NBME-Style Exam Simulator</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Simulate the real USMLE exam experience with timed blocks and NBME-style questions.
        </p>
      </div>

      {step === "select" && (
        <div className="grid gap-4 sm:grid-cols-2">
          <Card
            className={cn(
              "cursor-pointer transition-all hover:ring-2 hover:ring-blue-400",
              examType === "step1" && "ring-2 ring-blue-500"
            )}
            onClick={() => setExamType("step1")}
          >
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-lg">
                <Brain className="h-5 w-5 text-blue-600" />
                USMLE Step 1
              </CardTitle>
              <CardDescription>
                14 blocks &middot; 20 questions each &middot; 30 min per block
              </CardDescription>
            </CardHeader>
            <CardContent className="text-sm text-neutral-600">
              <p>Basic sciences &mdash; anatomy, physiology, pharmacology, pathology, microbiology, biochemistry.</p>
            </CardContent>
          </Card>

          <Card
            className={cn(
              "cursor-pointer transition-all hover:ring-2 hover:ring-blue-400",
              examType === "step2" && "ring-2 ring-blue-500"
            )}
            onClick={() => setExamType("step2")}
          >
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-lg">
                <Stethoscope className="h-5 w-5 text-green-600" />
                USMLE Step 2 CK
              </CardTitle>
              <CardDescription>
                16 blocks &middot; 20 questions each &middot; 30 min per block
              </CardDescription>
            </CardHeader>
            <CardContent className="text-sm text-neutral-600">
              <p>Clinical knowledge &mdash; internal medicine, surgery, pediatrics, OB/GYN, psychiatry, preventive care.</p>
            </CardContent>
          </Card>
        </div>
      )}

      {step === "instructions" && (
        <Card>
          <CardHeader>
            <CardTitle>Exam Instructions</CardTitle>
            <CardDescription>
              {examType === "step1" ? "USMLE Step 1" : "USMLE Step 2 CK"}
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4 text-sm text-neutral-600">
            <div className="flex items-start gap-3">
              <Clock className="mt-0.5 h-4 w-4 shrink-0 text-neutral-400" />
              <div>
                <p className="font-medium text-neutral-800">Timed Blocks</p>
                <p>Each block has {questionsPerBlock} questions with 30 minutes to complete. The block auto-submits when time expires.</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <Brain className="mt-0.5 h-4 w-4 shrink-0 text-neutral-400" />
              <div>
                <p className="font-medium text-neutral-800">{totalBlocks} Total Blocks</p>
                <p>Complete all {totalBlocks} blocks to finish the exam. You can take breaks between blocks.</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <Trophy className="mt-0.5 h-4 w-4 shrink-0 text-neutral-400" />
              <div>
                <p className="font-medium text-neutral-800">Scoring</p>
                <p>Scores are calculated based on the number of correct answers. Results are shown after each block and cumulatively at the end.</p>
              </div>
            </div>

            <div className="rounded-md bg-neutral-50 p-3 text-xs text-neutral-500">
              <p className="font-medium text-neutral-700 mb-1">Keyboard Shortcuts</p>
              <p>1&ndash;0: Select option &middot; N/P or Arrow keys: Navigate &middot; M: Mark &middot; H: Highlight mode &middot; S: Settings</p>
            </div>
          </CardContent>
          <CardFooter className="flex gap-3">
            <Button variant="outline" onClick={() => setStep("select")}>
              Back
            </Button>
            <Button
              className="flex-1"
              onClick={() => {
                setCurrentBlock(0)
                setBlockResults([])
                setStep("block")
              }}
            >
              Start Exam <ArrowRight className="ml-1 h-4 w-4" />
            </Button>
          </CardFooter>
        </Card>
      )}

      <div className="flex justify-center">
        {step === "select" && (
          <Button onClick={() => setStep("instructions")}>
            Continue <ArrowRight className="ml-1 h-4 w-4" />
          </Button>
        )}
      </div>
    </div>
  )
}
