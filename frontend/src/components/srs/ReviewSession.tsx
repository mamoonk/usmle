"use client"

import { useState, useEffect, useCallback } from "react"
import { useRouter } from "next/navigation"
import { ReviewCard } from "./ReviewCard"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { cards } from "@/lib/api"
import { Clock, CheckCircle2, BarChart3, LogOut } from "lucide-react"

interface SessionCard {
  id: string
  front_content: string
  back_content: string
}

export function ReviewSession({ onEnd }: { onEnd?: () => void }) {
  const router = useRouter()
  const [sessionCards, setSessionCards] = useState<SessionCard[]>([])
  const [currentIndex, setCurrentIndex] = useState(0)
  const [results, setResults] = useState<{ rating: number }[]>([])
  const [startTime] = useState(Date.now())
  const [elapsed, setElapsed] = useState(0)
  const [loading, setLoading] = useState(true)
  const [finished, setFinished] = useState(false)

  useEffect(() => {
    cards.due(20).then((data) => {
      setSessionCards(data || [])
      setLoading(false)
    }).catch(() => setLoading(false))
  }, [])

  useEffect(() => {
    if (!finished) {
      const interval = setInterval(() => {
        setElapsed(Math.floor((Date.now() - startTime) / 1000))
      }, 1000)
      return () => clearInterval(interval)
    }
  }, [startTime, finished])

  const handleRate = useCallback(async (rating: 1 | 2 | 3 | 4) => {
    const card = sessionCards[currentIndex]
    if (!card) return

    try {
      await cards.review(card.id, rating)
    } catch {
      // continue even if API fails
    }

    const newResults = [...results, { rating }]
    setResults(newResults)

    if (currentIndex < sessionCards.length - 1) {
      setCurrentIndex(currentIndex + 1)
    } else {
      setFinished(true)
    }
  }, [currentIndex, results, sessionCards])

  const formatTime = (seconds: number) => {
    const m = Math.floor(seconds / 60)
    const s = seconds % 60
    return `${m}:${s.toString().padStart(2, "0")}`
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <p className="text-neutral-400">Loading cards...</p>
      </div>
    )
  }

  if (sessionCards.length === 0) {
    return (
      <div className="flex flex-col items-center gap-4 py-20">
        <CheckCircle2 className="h-12 w-12 text-green-500" />
        <h2 className="text-xl font-semibold">All caught up!</h2>
        <p className="text-neutral-500">No cards due for review right now.</p>
        <Button variant="outline" onClick={() => router.push("/dashboard/review")}>
          Back to Review Hub
        </Button>
      </div>
    )
  }

  if (finished) {
    const correct = results.filter((r) => r.rating >= 3).length
    const total = results.length
    return (
      <div className="mx-auto max-w-lg space-y-6 py-10">
        <div className="text-center">
          <CheckCircle2 className="mx-auto h-12 w-12 text-green-500" />
          <h2 className="mt-4 text-2xl font-bold">Session Complete!</h2>
          <p className="mt-1 text-neutral-500">Great work. Keep the momentum going.</p>
        </div>

        <div className="grid grid-cols-3 gap-4">
          <Card>
            <CardContent className="flex flex-col items-center py-6">
              <BarChart3 className="mb-2 h-5 w-5 text-neutral-400" />
              <p className="text-2xl font-bold">{total}</p>
              <p className="text-xs text-neutral-500">Reviewed</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="flex flex-col items-center py-6">
              <CheckCircle2 className="mb-2 h-5 w-5 text-green-500" />
              <p className="text-2xl font-bold">{Math.round((correct / total) * 100)}%</p>
              <p className="text-xs text-neutral-500">Accuracy</p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="flex flex-col items-center py-6">
              <Clock className="mb-2 h-5 w-5 text-neutral-400" />
              <p className="text-2xl font-bold">{formatTime(elapsed)}</p>
              <p className="text-xs text-neutral-500">Time</p>
            </CardContent>
          </Card>
        </div>

        <div className="flex justify-center gap-3">
          <Button onClick={() => router.push("/dashboard/review")}>
            Back to Review Hub
          </Button>
          <Button variant="outline" onClick={() => router.push("/dashboard/review/session")}>
            Start New Session
          </Button>
        </div>
      </div>
    )
  }

  const currentCard = sessionCards[currentIndex]
  if (!currentCard) return null

  return (
    <div className="mx-auto max-w-3xl space-y-6 py-6">
      <div className="flex items-center justify-between text-sm">
        <div className="flex items-center gap-2 text-neutral-500">
          <Clock className="h-4 w-4" />
          {formatTime(elapsed)}
        </div>
        <div className="flex items-center gap-2 text-neutral-500">
          <BarChart3 className="h-4 w-4" />
          {results.filter((r) => r.rating >= 3).length}/{results.length} correct
        </div>
        <Button variant="ghost" size="sm" onClick={onEnd || (() => router.push("/dashboard/review"))}>
          <LogOut className="mr-1 h-4 w-4" />
          End Session
        </Button>
      </div>

      <ReviewCard
        front={currentCard.front_content}
        back={currentCard.back_content}
        onRate={handleRate}
        cardNumber={currentIndex + 1}
        totalCards={sessionCards.length}
      />
    </div>
  )
}
