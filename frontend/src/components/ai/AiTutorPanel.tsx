"use client"

import { useState, useRef, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardHeader, CardTitle, CardContent, CardFooter } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { ai } from "@/lib/api"
import { AiExplanation } from "./AiExplanation"
import {
  Send, ThumbsUp, ThumbsDown, Flag, RotateCcw, AlertTriangle,
  Loader2, ChevronDown, ExternalLink,
} from "lucide-react"

interface Message {
  id: string
  role: "user" | "assistant"
  content: string
  type: "text" | "explanation"
  explanation?: {
    question_id: string
    stem: string
    correct_answer: string
    correct_rationale: string
    distractors_rationale: Record<string, { text: string; is_correct: boolean; rationale: string }>
    educational_objective: string
    major_takeaway: string
    references: Record<string, unknown> | null
    confidence: string
    selected_label?: string
    was_correct?: boolean
  }
  citations?: Array<{ question_id: string; question_stem: string; source: string }>
  confidence?: string
  rating?: number
  flagged?: boolean
}

const SUGGESTED_QUESTIONS = [
  "Explain the pathophysiology of heart failure",
  "What are the first-line treatments for hypertension?",
  "Summarize the approach to chest pain",
  "How do you differentiate between Crohn's and UC?",
]

const FLAG_REASONS = [
  { value: "incorrect", label: "Incorrect information" },
  { value: "unclear", label: "Unclear explanation" },
  { value: "incomplete", label: "Incomplete answer" },
  { value: "other", label: "Other issue" },
]

export function AiTutorPanel() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [loading, setLoading] = useState(false)
  const [suggestedOpen, setSuggestedOpen] = useState(true)
  const [flagOpen, setFlagOpen] = useState<string | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages])

  async function handleSend() {
    const query = input.trim()
    if (!query || loading) return

    setInput("")
    setSuggestedOpen(false)

    const userMsg: Message = {
      id: `user-${Date.now()}`,
      role: "user",
      content: query,
      type: "text",
    }
    setMessages((prev) => [...prev, userMsg])
    setLoading(true)

    try {
      const result = await ai.query(query)
      const assistantMsg: Message = {
        id: result.interaction_id,
        role: "assistant",
        content: result.response,
        type: "text",
        citations: result.citations,
        confidence: result.confidence,
      }
      setMessages((prev) => [...prev, assistantMsg])
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: "assistant",
          content: "Sorry, I couldn't process that request. Please try again.",
          type: "text",
          confidence: "low",
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  async function handleExplain(questionId: string, userAnswer?: string) {
    setLoading(true)
    try {
      const result = await ai.explain(questionId, userAnswer)
      const msg: Message = {
        id: `explain-${Date.now()}`,
        role: "assistant",
        content: "",
        type: "explanation",
        explanation: result,
      }
      setMessages((prev) => [...prev, msg])
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: "assistant",
          content: "Failed to load explanation.",
          type: "text",
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  async function handleRating(msgId: string, rating: number) {
    setMessages((prev) =>
      prev.map((m) => (m.id === msgId ? { ...m, rating } : m))
    )
  }

  async function handleFlag(msgId: string, reason: string) {
    try {
      await ai.flag(msgId, reason)
      setMessages((prev) =>
        prev.map((m) => (m.id === msgId ? { ...m, flagged: true } : m))
      )
      setFlagOpen(null)
    } catch {
      // ignore
    }
  }

  function handleSuggested(q: string) {
    setInput(q)
  }

  return (
    <div className="flex h-full gap-4">
      <div className="flex flex-1 flex-col">
        <Card className="flex flex-1 flex-col">
          <CardHeader className="border-b pb-3">
            <div className="flex items-center justify-between">
              <CardTitle className="text-lg">AI Tutor</CardTitle>
              {messages.length > 0 && (
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => {
                    setMessages([])
                    setSuggestedOpen(true)
                  }}
                >
                  <RotateCcw className="mr-1 h-3 w-3" />
                  Clear
                </Button>
              )}
            </div>
          </CardHeader>
          <CardContent className="flex-1 space-y-4 overflow-y-auto p-4">
            {messages.length === 0 && (
              <div className="flex h-full flex-col items-center justify-center text-center text-sm text-neutral-400">
                <div className="mb-4 rounded-full bg-blue-50 p-4">
                  <Loader2 className="h-8 w-8 text-blue-500" />
                </div>
                <p className="mb-1 font-medium text-neutral-600">Ask me anything about USMLE</p>
                <p className="max-w-sm">
                  I can explain concepts, answer practice questions, and generate summaries
                  based on verified question content.
                </p>
              </div>
            )}

            {messages.map((msg) => (
              <div key={msg.id} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                <div className={`max-w-[85%] space-y-2 ${
                  msg.role === "user" ? "order-1" : "order-2"
                }`}>
                  {msg.type === "explanation" && msg.explanation ? (
                    <div className="rounded-lg border border-blue-100 bg-white p-4 shadow-sm">
                      <AiExplanation {...msg.explanation} />
                    </div>
                  ) : (
                    <div className={`rounded-lg px-4 py-3 text-sm ${
                      msg.role === "user"
                        ? "bg-blue-600 text-white"
                        : "border border-neutral-200 bg-white"
                    }`}>
                      <div className="whitespace-pre-wrap leading-relaxed">{msg.content}</div>

                      {msg.citations && msg.citations.length > 0 && (
                        <div className="mt-3 border-t border-neutral-100 pt-2">
                          <p className="mb-1 text-xs font-medium text-neutral-400">Sources:</p>
                          {msg.citations.map((c, i) => (
                            <div key={i} className="flex items-start gap-1 text-xs text-neutral-400">
                              <ExternalLink className="mt-0.5 h-3 w-3 shrink-0" />
                              <span className="line-clamp-1">{c.question_stem}</span>
                            </div>
                          ))}
                        </div>
                      )}

                      {msg.confidence && (
                        <div className="mt-2">
                          <span className={`inline-block rounded px-1.5 py-0.5 text-xs font-medium ${
                            msg.confidence === "high" ? "bg-green-100 text-green-700" :
                            msg.confidence === "medium" ? "bg-yellow-100 text-yellow-700" :
                            "bg-red-100 text-red-700"
                          }`}>
                            {msg.confidence} confidence
                          </span>
                        </div>
                      )}
                    </div>
                  )}

                  {msg.role === "assistant" && msg.type === "text" && (
                    <div className="flex items-center gap-1 px-1">
                      <button
                        onClick={() => handleRating(msg.id, 1)}
                        className={`rounded p-1 transition-colors ${
                          msg.rating === 1 ? "text-green-600" : "text-neutral-300 hover:text-neutral-500"
                        }`}
                      >
                        <ThumbsUp className="h-3 w-3" />
                      </button>
                      <button
                        onClick={() => handleRating(msg.id, -1)}
                        className={`rounded p-1 transition-colors ${
                          msg.rating === -1 ? "text-red-600" : "text-neutral-300 hover:text-neutral-500"
                        }`}
                      >
                        <ThumbsDown className="h-3 w-3" />
                      </button>
                      {!msg.flagged && (
                        <div className="relative">
                          <button
                            onClick={() => setFlagOpen(flagOpen === msg.id ? null : msg.id)}
                            className="rounded p-1 text-neutral-300 hover:text-neutral-500"
                          >
                            <Flag className="h-3 w-3" />
                          </button>
                          {flagOpen === msg.id && (
                            <div className="absolute bottom-full left-0 mb-2 w-48 rounded-lg border border-neutral-200 bg-white p-2 shadow-lg">
                              <p className="mb-1.5 text-xs font-medium text-neutral-600">Flag issue:</p>
                              {FLAG_REASONS.map((r) => (
                                <button
                                  key={r.value}
                                  onClick={() => handleFlag(msg.id, r.value)}
                                  className="block w-full rounded px-2 py-1 text-left text-xs text-neutral-600 hover:bg-neutral-50"
                                >
                                  {r.label}
                                </button>
                              ))}
                            </div>
                          )}
                        </div>
                      )}
                      {msg.flagged && (
                        <span className="flex items-center gap-1 text-xs text-amber-600">
                          <AlertTriangle className="h-3 w-3" />
                          Flagged
                        </span>
                      )}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="flex justify-start">
                <div className="flex items-center gap-2 rounded-lg border border-neutral-200 bg-white px-4 py-3">
                  <Loader2 className="h-4 w-4 animate-spin text-neutral-400" />
                  <span className="text-sm text-neutral-400">Thinking...</span>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </CardContent>
          <CardFooter className="border-t p-3">
            <form
              onSubmit={(e) => { e.preventDefault(); handleSend() }}
              className="flex w-full gap-2"
            >
              <Input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask a question..."
                disabled={loading}
                className="flex-1"
              />
              <Button type="submit" size="icon" disabled={loading || !input.trim()}>
                <Send className="h-4 w-4" />
              </Button>
            </form>
          </CardFooter>
        </Card>
      </div>

      <div className="hidden w-72 shrink-0 lg:block">
        <Card>
          <CardHeader className="pb-3">
            <button
              onClick={() => setSuggestedOpen(!suggestedOpen)}
              className="flex w-full items-center justify-between"
            >
              <CardTitle className="text-sm font-medium">Suggested</CardTitle>
              <ChevronDown className={`h-4 w-4 transition-transform ${suggestedOpen ? "rotate-180" : ""}`} />
            </button>
          </CardHeader>
          {suggestedOpen && (
            <CardContent className="space-y-2 pt-0">
              {SUGGESTED_QUESTIONS.map((q, i) => (
                <button
                  key={i}
                  onClick={() => handleSuggested(q)}
                  className="w-full rounded-lg border border-neutral-100 bg-neutral-50 px-3 py-2 text-left text-xs text-neutral-600 transition-colors hover:border-blue-200 hover:bg-blue-50"
                >
                  {q}
                </button>
              ))}
              <div className="mt-4 border-t border-neutral-100 pt-4">
                <p className="mb-2 text-xs font-medium text-neutral-500">Quick Actions</p>
                <Button
                  variant="outline"
                  size="sm"
                  className="w-full justify-start text-xs"
                  onClick={() => handleExplain("00000000-0000-0000-0000-000000000000")}
                >
                  Explain a Question
                </Button>
              </div>
            </CardContent>
          )}
        </Card>
      </div>
    </div>
  )
}
