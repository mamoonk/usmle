"use client"

import { useState, useEffect, useCallback, useRef } from "react"
import {
  Clock,
  ChevronLeft,
  ChevronRight,
  FlaskConical,
  Calculator,
  Settings,
  Bookmark,
  BookmarkCheck,
  Highlighter,
  Type,
  Sun,
  Moon,
  Keyboard,
} from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"
import { cn } from "@/lib/utils"
import { apiClient } from "@/lib/api"
import LabValuesModal from "./LabValuesModal"
import ImageWithContrast from "./ImageWithContrast"
import OldNewToggle from "./OldNewToggle"

interface Option {
  id: string
  label: string
  text: string
  order: number
}

interface QuestionData {
  id: string
  stem: string
  image_url?: string
  system?: string
  options: Option[]
}

interface AnswerRecord {
  questionId: string
  selectedOptionId: string | null
  marked: boolean
  strikethroughs: string[]
}

interface ExamBlockProps {
  blockIndex: number
  onComplete: (results: { answers: AnswerRecord[]; timeSpent: number; score: number; total: number }) => void
  onExit: () => void
}

const BLOCK_TIME = 30 * 60
const QUESTIONS_PER_BLOCK = 20

export default function ExamBlock({ blockIndex, onComplete, onExit }: ExamBlockProps) {
  const [questions, setQuestions] = useState<QuestionData[]>([])
  const [currentIndex, setCurrentIndex] = useState(0)
  const [answers, setAnswers] = useState<AnswerRecord[]>([])
  const [timeRemaining, setTimeRemaining] = useState(BLOCK_TIME)
  const [isSubmitted, setIsSubmitted] = useState(false)
  const [loading, setLoading] = useState(true)
  const [showLabValues, setShowLabValues] = useState(false)
  const [showCalculator, setShowCalculator] = useState(false)
  const [showSettings, setShowSettings] = useState(false)
  const [highlightMode, setHighlightMode] = useState(false)
  const [fontSize, setFontSize] = useState(16)
  const [highContrast, setHighContrast] = useState(false)
  const [showKeyboardHints, setShowKeyboardHints] = useState(true)
  const [interfaceStyle, setInterfaceStyle] = useState<"old" | "new">("new")
  const [highlightedTexts, setHighlightedTexts] = useState<Record<string, { start: number; end: number; text: string }[]>>({})
  const stemRef = useRef<HTMLDivElement>(null)

  const currentQuestion = questions[currentIndex]

  useEffect(() => {
    async function load() {
      try {
        const res = await apiClient<{ items: QuestionData[] }>(
          `/questions?limit=${QUESTIONS_PER_BLOCK}&offset=${blockIndex * QUESTIONS_PER_BLOCK}`
        )
        const qs = (res.items || []).slice(0, QUESTIONS_PER_BLOCK)
        setQuestions(qs)
        setAnswers(
          qs.map((q) => ({
            questionId: q.id,
            selectedOptionId: null,
            marked: false,
            strikethroughs: [],
          }))
        )
      } catch {
        setQuestions([])
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [blockIndex])

  useEffect(() => {
    if (isSubmitted || loading) return
    const interval = setInterval(() => {
      setTimeRemaining((t) => {
        if (t <= 1) {
          clearInterval(interval)
          handleAutoSubmit()
          return 0
        }
        return t - 1
      })
    }, 1000)
    return () => clearInterval(interval)
  }, [isSubmitted, loading])

  function handleAutoSubmit() {
    setIsSubmitted(true)
    const score = calculateScore()
    onComplete({
      answers,
      timeSpent: BLOCK_TIME - timeRemaining,
      score,
      total: questions.length,
    })
  }

  function formatTime(seconds: number): string {
    const m = Math.floor(seconds / 60)
    const s = seconds % 60
    return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`
  }

  const currentAnswer = answers[currentIndex]
  const answeredCount = answers.filter((a) => a.selectedOptionId !== null).length
  const markedCount = answers.filter((a) => a.marked).length

  function updateAnswer(index: number, upd: Partial<AnswerRecord>) {
    setAnswers((prev) => {
      const next = [...prev]
      next[index] = { ...next[index], ...upd }
      return next
    })
  }

  function selectOption(optionId: string) {
    if (isSubmitted) return
    updateAnswer(currentIndex, { selectedOptionId: optionId })
  }

  function toggleMark() {
    if (isSubmitted) return
    updateAnswer(currentIndex, { marked: !currentAnswer?.marked })
  }

  function toggleStrikethrough(optionId: string) {
    if (isSubmitted) return
    const has = currentAnswer?.strikethroughs.includes(optionId)
    updateAnswer(currentIndex, {
      strikethroughs: has
        ? currentAnswer.strikethroughs.filter((id) => id !== optionId)
        : [...(currentAnswer?.strikethroughs || []), optionId],
    })
  }

  function handleHighlight() {
    if (!highlightMode) return
    const sel = window.getSelection()
    if (!sel || sel.isCollapsed || !stemRef.current) return
    const range = sel.getRangeAt(0)
    if (!stemRef.current.contains(range.commonAncestorContainer)) return
    const text = sel.toString()
    const fullText = stemRef.current.textContent || ""
    const start = fullText.indexOf(text)
    if (start === -1) return
    setHighlightedTexts((prev) => {
      const existing = prev[currentQuestion?.id] || []
      if (existing.some((h) => h.start === start && h.end === start + text.length)) return prev
      return {
        ...prev,
        [currentQuestion.id]: [...existing, { start, end: start + text.length, text }],
      }
    })
    sel.removeAllRanges()
    setHighlightMode(false)
  }

  const handleKeyDown = useCallback(
    (e: KeyboardEvent) => {
      if (showLabValues || showCalculator || showSettings) return
      const num = parseInt(e.key)
      if (num >= 1 && num <= 9 && currentQuestion) {
        const opt = currentQuestion.options[num - 1]
        if (opt) selectOption(opt.id)
        return
      }
      if (e.key === "0" && currentQuestion) {
        const opt = currentQuestion.options[9]
        if (opt) selectOption(opt.id)
        return
      }
      if (e.key === "n" || e.key === "N" || e.key === "ArrowRight") {
        e.preventDefault()
        if (currentIndex < questions.length - 1) setCurrentIndex((i) => i + 1)
        return
      }
      if (e.key === "p" || e.key === "P" || e.key === "ArrowLeft") {
        e.preventDefault()
        if (currentIndex > 0) setCurrentIndex((i) => i - 1)
        return
      }
      if (e.key === "m" || e.key === "M") {
        e.preventDefault()
        toggleMark()
        return
      }
      if (e.key === "h" || e.key === "H") {
        e.preventDefault()
        setHighlightMode((v) => !v)
        return
      }
      if (e.key === "s" || e.key === "S") {
        e.preventDefault()
        setShowSettings((v) => !v)
        return
      }
    },
    [currentIndex, currentQuestion, questions.length, showLabValues, showCalculator, showSettings]
  )

  useEffect(() => {
    window.addEventListener("keydown", handleKeyDown)
    return () => window.removeEventListener("keydown", handleKeyDown)
  }, [handleKeyDown])

  function calculateScore() {
    return 0
  }

  function handleSubmitBlock() {
    setIsSubmitted(true)
    handleAutoSubmit()
  }

  const timerColor =
    timeRemaining < 120
      ? "text-red-600"
      : timeRemaining < 300
        ? "text-amber-600"
        : "text-neutral-700"

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20 text-sm text-neutral-400">
        Loading exam block...
      </div>
    )
  }

  if (questions.length === 0) {
    return (
      <div className="flex items-center justify-center py-20 text-sm text-neutral-400">
        No questions available.
      </div>
    )
  }

  return (
    <div className={cn(
      "flex h-[calc(100vh-3.5rem)]",
      interfaceStyle === "old" && "bg-amber-50",
      highContrast && "contrast-150"
    )}>
      <div
        className={cn(
          "flex w-20 flex-col border-r bg-neutral-50 p-2",
          interfaceStyle === "old" ? "border-amber-200 bg-amber-50/50" : "border-neutral-200"
        )}
      >
        <div className="mb-2 text-center text-[10px] font-medium uppercase tracking-wider text-neutral-400">
          Block {blockIndex + 1}
        </div>
        <div className="flex-1 space-y-1 overflow-y-auto">
          {questions.map((q, i) => {
            const ans = answers[i]
            let bg = "bg-white border-neutral-200 text-neutral-500"
            if (isSubmitted) {
              bg = "bg-neutral-100 border-neutral-200 text-neutral-400"
            } else if (ans?.marked) {
              bg = "bg-purple-100 border-purple-300 text-purple-700"
            } else if (ans?.selectedOptionId) {
              bg = "bg-blue-100 border-blue-300 text-blue-700"
            }
            return (
              <button
                key={q.id}
                onClick={() => !isSubmitted && setCurrentIndex(i)}
                className={cn(
                  "flex h-9 w-full items-center justify-center rounded-md border text-sm font-medium transition-colors",
                  bg,
                  currentIndex === i && !isSubmitted && "ring-2 ring-blue-500 ring-offset-1"
                )}
              >
                {i + 1}
              </button>
            )
          })}
        </div>
        <div className="mt-2 space-y-1 border-t border-neutral-200 pt-2 text-[10px] text-neutral-400">
          <div className="flex items-center gap-1">
            <span className="inline-block h-2 w-2 rounded-sm bg-blue-100" />
            <span>Answered</span>
          </div>
          <div className="flex items-center gap-1">
            <span className="inline-block h-2 w-2 rounded-sm bg-purple-100" />
            <span>Marked</span>
          </div>
          <div className="flex items-center gap-1">
            <span className="inline-block h-2 w-2 rounded-sm bg-white border border-neutral-300" />
            <span>Unanswered</span>
          </div>
        </div>
      </div>

      <div className="flex flex-1 flex-col overflow-hidden">
        <div className={cn(
          "flex items-center justify-between border-b px-4 py-2",
          interfaceStyle === "old" ? "border-amber-200 bg-amber-50" : "border-neutral-200 bg-white"
        )}>
          <div className="flex items-center gap-2">
            <span className={cn("flex items-center gap-1 text-sm font-medium", timerColor)}>
              <Clock className="h-4 w-4" />
              {formatTime(timeRemaining)}
            </span>
            <span className="text-sm text-neutral-400">
              {currentIndex + 1}/{questions.length}
            </span>
          </div>

          <div className="flex items-center gap-1">
            <OldNewToggle value={interfaceStyle} onChange={setInterfaceStyle} />

            <Button
              variant="ghost"
              size="sm"
              onClick={() => setShowLabValues(true)}
              title="Lab Values (L)"
            >
              <FlaskConical className="h-4 w-4" />
            </Button>

            <Button
              variant="ghost"
              size="sm"
              onClick={() => setShowCalculator(true)}
              title="Calculator (C)"
            >
              <Calculator className="h-4 w-4" />
            </Button>

            <Button
              variant={highlightMode ? "secondary" : "ghost"}
              size="sm"
              onClick={() => setHighlightMode((v) => !v)}
              title="Highlight Text (H)"
            >
              <Highlighter className="h-4 w-4" />
            </Button>

            <Button
              variant={currentAnswer?.marked ? "secondary" : "ghost"}
              size="sm"
              onClick={toggleMark}
              title="Mark for Review (M)"
            >
              {currentAnswer?.marked ? (
                <BookmarkCheck className="h-4 w-4 text-purple-600" />
              ) : (
                <Bookmark className="h-4 w-4" />
              )}
            </Button>

            <div className="relative">
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setShowSettings((v) => !v)}
                title="Settings (S)"
              >
                <Settings className="h-4 w-4" />
              </Button>
              {showSettings && (
                <>
                  <div className="fixed inset-0 z-40" onClick={() => setShowSettings(false)} />
                  <Card className="absolute right-0 top-full z-50 mt-1 w-64 p-3 shadow-lg">
                    <div className="space-y-3">
                      <div>
                        <div className="mb-1 flex items-center gap-1.5 text-xs font-medium text-neutral-500">
                          <Type className="h-3 w-3" /> Font Size
                        </div>
                        <div className="flex items-center gap-2">
                          <input
                            type="range"
                            min="12"
                            max="24"
                            step="1"
                            value={fontSize}
                            onChange={(e) => setFontSize(Number(e.target.value))}
                            className="h-1.5 flex-1 cursor-pointer appearance-none rounded-full bg-neutral-200 accent-blue-600"
                          />
                          <span className="w-6 text-right text-xs text-neutral-500">{fontSize}</span>
                        </div>
                      </div>
                      <label className="flex items-center gap-2 text-xs text-neutral-600">
                        <input
                          type="checkbox"
                          checked={highContrast}
                          onChange={(e) => setHighContrast(e.target.checked)}
                          className="rounded border-neutral-300 text-blue-600"
                        />
                        <Sun className="h-3 w-3" /> High Contrast
                      </label>
                      <label className="flex items-center gap-2 text-xs text-neutral-600">
                        <input
                          type="checkbox"
                          checked={showKeyboardHints}
                          onChange={(e) => setShowKeyboardHints(e.target.checked)}
                          className="rounded border-neutral-300 text-blue-600"
                        />
                        <Keyboard className="h-3 w-3" /> Keyboard Hints
                      </label>
                    </div>
                  </Card>
                </>
              )}
            </div>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto p-6">
          {showKeyboardHints && highlightMode && (
            <div className="mb-4 rounded-md bg-yellow-50 px-3 py-2 text-xs text-yellow-800 ring-1 ring-yellow-200">
              Highlight mode active. Select text in the question stem to highlight it.
            </div>
          )}

          {currentQuestion && (
            <div
              className="mx-auto max-w-3xl"
              style={{ fontSize: `${fontSize}px` }}
            >
              <div className="mb-1 flex items-center gap-2">
                {currentQuestion.system && (
                  <span className="rounded-full bg-neutral-100 px-2 py-0.5 text-xs text-neutral-500">
                    {currentQuestion.system.replace("_", " ")}
                  </span>
                )}
                <span className="text-xs text-neutral-400">Question {currentIndex + 1}</span>
              </div>

              <div
                ref={stemRef}
                className="mb-6 leading-relaxed text-neutral-800"
                onClick={handleHighlight}
              >
                {renderHighlightedStem(currentQuestion.stem, highlightedTexts[currentQuestion.id] || [])}
              </div>

              {currentQuestion.image_url && (
                <ImageWithContrast
                  src={currentQuestion.image_url}
                  alt={`Question ${currentIndex + 1} image`}
                  className="mb-6"
                />
              )}

              <div className="space-y-2">
                {currentQuestion.options
                  .sort((a, b) => a.order - b.order)
                  .map((opt) => {
                    const isSelected = currentAnswer?.selectedOptionId === opt.id
                    const isStruck = currentAnswer?.strikethroughs.includes(opt.id)
                    return (
                      <div key={opt.id} className="flex items-start gap-2">
                        <button
                          onClick={() => selectOption(opt.id)}
                          className={cn(
                            "flex h-8 w-8 shrink-0 items-center justify-center rounded-full border text-sm font-medium transition-colors",
                            isSelected
                              ? "border-blue-600 bg-blue-600 text-white"
                              : "border-neutral-300 text-neutral-600 hover:border-blue-400"
                          )}
                          disabled={isSubmitted}
                        >
                          {opt.label}
                        </button>
                        <button
                          onClick={() => toggleStrikethrough(opt.id)}
                          className={cn(
                            "flex-1 rounded-md border px-3 py-2 text-left text-sm transition-colors",
                            isStruck
                              ? "border-neutral-200 bg-neutral-50 text-neutral-400 line-through"
                              : isSelected
                                ? "border-blue-200 bg-blue-50 text-neutral-800"
                                : "border-neutral-200 text-neutral-700 hover:border-neutral-300 hover:bg-neutral-50"
                          )}
                          disabled={isSubmitted}
                        >
                          {opt.text}
                        </button>
                      </div>
                    )
                  })}
              </div>
            </div>
          )}
        </div>

        <div className={cn(
          "flex items-center justify-between border-t px-4 py-3",
          interfaceStyle === "old" ? "border-amber-200 bg-amber-50" : "border-neutral-200 bg-white"
        )}>
          <Button
            variant="outline"
            size="sm"
            onClick={() => currentIndex > 0 && setCurrentIndex((i) => i - 1)}
            disabled={currentIndex === 0 || isSubmitted}
          >
            <ChevronLeft className="mr-1 h-4 w-4" /> Previous
          </Button>

          <div className="flex items-center gap-2">
            <span className="text-xs text-neutral-400">
              {answeredCount}/{questions.length} answered
              {markedCount > 0 && ` \u00B7 ${markedCount} marked`}
            </span>
            {!isSubmitted && (
              <Button variant="default" size="sm" onClick={handleSubmitBlock}>
                Submit Block
              </Button>
            )}
          </div>

          <Button
            variant="outline"
            size="sm"
            onClick={() => currentIndex < questions.length - 1 && setCurrentIndex((i) => i + 1)}
            disabled={currentIndex === questions.length - 1 || isSubmitted}
          >
            Next <ChevronRight className="ml-1 h-4 w-4" />
          </Button>
        </div>
      </div>

      <LabValuesModal open={showLabValues} onClose={() => setShowLabValues(false)} />

      {showCalculator && (
        <CalculatorModal onClose={() => setShowCalculator(false)} />
      )}
    </div>
  )
}

function renderHighlightedStem(
  stem: string,
  highlights: { start: number; end: number; text: string }[]
) {
  if (highlights.length === 0) return <>{stem}</>
  const sorted = [...highlights].sort((a, b) => a.start - b.start)
  const parts: { text: string; highlight: boolean }[] = []
  let lastEnd = 0
  for (const h of sorted) {
    if (h.start > lastEnd) {
      parts.push({ text: stem.slice(lastEnd, h.start), highlight: false })
    }
    parts.push({ text: stem.slice(h.start, h.end), highlight: true })
    lastEnd = h.end
  }
  if (lastEnd < stem.length) {
    parts.push({ text: stem.slice(lastEnd), highlight: false })
  }
  return (
    <>
      {parts.map((p, i) =>
        p.highlight ? (
          <mark key={i} className="rounded-sm bg-yellow-200 px-0.5">
            {p.text}
          </mark>
        ) : (
          <span key={i}>{p.text}</span>
        )
      )}
    </>
  )
}

function CalculatorModal({ onClose }: { onClose: () => void }) {
  const [display, setDisplay] = useState("0")
  const [prevValue, setPrevValue] = useState<number | null>(null)
  const [operator, setOperator] = useState<string | null>(null)
  const [waitingForOperand, setWaitingForOperand] = useState(false)

  function inputDigit(digit: string) {
    if (waitingForOperand) {
      setDisplay(digit)
      setWaitingForOperand(false)
    } else {
      setDisplay((d) => (d === "0" && digit !== "." ? digit : d + digit))
    }
  }

  function inputDecimal() {
    if (waitingForOperand) {
      setDisplay("0.")
      setWaitingForOperand(false)
      return
    }
    if (!display.includes(".")) setDisplay((d) => d + ".")
  }

  function performOperation(nextOp: string) {
    const current = parseFloat(display)
    if (prevValue === null) {
      setPrevValue(current)
    } else if (operator) {
      const result = compute(prevValue!, current, operator)
      setDisplay(String(result))
      setPrevValue(result)
    }
    setWaitingForOperand(true)
    setOperator(nextOp)
  }

  function compute(a: number, b: number, op: string): number {
    switch (op) {
      case "+": return a + b
      case "-": return a - b
      case "×": return a * b
      case "÷": return b !== 0 ? a / b : 0
      default: return b
    }
  }

  function handleEquals() {
    const current = parseFloat(display)
    if (prevValue !== null && operator) {
      const result = compute(prevValue, current, operator)
      setDisplay(String(result))
      setPrevValue(null)
      setOperator(null)
      setWaitingForOperand(true)
    }
  }

  function handleClear() {
    setDisplay("0")
    setPrevValue(null)
    setOperator(null)
    setWaitingForOperand(false)
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50">
      <div className="w-72 rounded-lg bg-white p-4 shadow-xl" onClick={(e) => e.stopPropagation()}>
        <div className="mb-3 text-right">
          <input
            readOnly
            value={display}
            className="w-full rounded-md border border-neutral-200 bg-neutral-50 px-3 py-2 text-right text-lg font-mono"
          />
        </div>
        <div className="grid grid-cols-4 gap-1.5">
          {["7", "8", "9", "÷", "4", "5", "6", "×", "1", "2", "3", "-", "0", ".", "=", "+"].map(
            (btn) => {
              if (btn === "=") {
                return (
                  <button
                    key={btn}
                    onClick={handleEquals}
                    className="col-span-1 rounded-md bg-blue-600 py-2 text-sm font-medium text-white hover:bg-blue-700"
                  >
                    =
                  </button>
                )
              }
              if (["÷", "×", "-", "+"].includes(btn)) {
                return (
                  <button
                    key={btn}
                    onClick={() => performOperation(btn)}
                    className="rounded-md bg-neutral-100 py-2 text-sm font-medium text-neutral-700 hover:bg-neutral-200"
                  >
                    {btn}
                  </button>
                )
              }
              if (btn === ".") {
                return (
                  <button
                    key={btn}
                    onClick={inputDecimal}
                    className="rounded-md bg-white py-2 text-sm font-medium text-neutral-700 ring-1 ring-neutral-200 hover:bg-neutral-50"
                  >
                    .
                  </button>
                )
              }
              return (
                <button
                  key={btn}
                  onClick={() => inputDigit(btn)}
                  className="rounded-md bg-white py-2 text-sm font-medium text-neutral-700 ring-1 ring-neutral-200 hover:bg-neutral-50"
                >
                  {btn}
                </button>
              )
            }
          )}
        </div>
        <div className="mt-2 grid grid-cols-2 gap-1.5">
          <button
            onClick={handleClear}
            className="rounded-md bg-red-50 py-2 text-sm font-medium text-red-600 hover:bg-red-100"
          >
            C
          </button>
          <button
            onClick={onClose}
            className="rounded-md bg-neutral-100 py-2 text-sm font-medium text-neutral-600 hover:bg-neutral-200"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  )
}
