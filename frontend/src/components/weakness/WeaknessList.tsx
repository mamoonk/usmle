"use client"

import { cn } from "@/lib/utils"
import { AlertTriangle, TrendingDown, Target } from "lucide-react"

interface WeaknessItem {
  system: string
  discipline: string
  accuracy: number
  questions_attempted: number
  gap_score: number
}

interface WeaknessListProps {
  weaknesses: WeaknessItem[]
  compact?: boolean
}

export function WeaknessList({ weaknesses, compact = false }: WeaknessListProps) {
  const formatLabel = (s: string) =>
    s.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())

  const getAccuracyColor = (acc: number) => {
    if (acc >= 80) return "text-green-600"
    if (acc >= 60) return "text-yellow-600"
    if (acc >= 40) return "text-orange-600"
    return "text-red-600"
  }

  const getSuggestAction = (item: WeaknessItem): string => {
    if (item.questions_attempted < 3) return "Practice more questions to confirm weakness"
    if (item.accuracy < 40) return "Focus review on this system/discipline"
    if (item.accuracy < 60) return "Reinforce with targeted study"
    if (item.accuracy < 80) return "Light review needed"
    return "Maintain with spaced repetition"
  }

  if (weaknesses.length === 0) {
    return (
      <div className="flex flex-col items-center gap-2 py-8 text-neutral-400">
        <Target className="h-8 w-8" />
        <p className="text-sm">No weakness data yet. Start practicing to identify weak areas.</p>
      </div>
    )
  }

  return (
    <div className="space-y-2">
      {weaknesses.slice(0, compact ? 5 : undefined).map((item, i) => (
        <div
          key={`${item.system}-${item.discipline}`}
          className="flex items-center justify-between rounded-lg border border-neutral-100 p-3 transition-colors hover:bg-neutral-50"
        >
          <div className="flex items-start gap-3">
            <span className={cn(
              "mt-0.5 flex h-6 w-6 items-center justify-center rounded-full text-xs font-bold text-white",
              item.accuracy < 40 ? "bg-red-500" : item.accuracy < 60 ? "bg-orange-500" : "bg-yellow-500",
            )}>
              {i + 1}
            </span>
            <div>
              <p className="text-sm font-medium text-neutral-900">
                {formatLabel(item.system)}
                <span className="mx-1.5 text-neutral-300">/</span>
                {formatLabel(item.discipline)}
              </p>
              <p className="mt-0.5 text-xs text-neutral-500">{getSuggestAction(item)}</p>
            </div>
          </div>
          <div className="flex items-center gap-4 text-right">
            <div>
              <p className={cn("text-sm font-semibold", getAccuracyColor(item.accuracy))}>
                {item.accuracy}%
              </p>
              <p className="text-[10px] text-neutral-400">{item.questions_attempted} q</p>
            </div>
            {item.accuracy < 60 && (
              <AlertTriangle className="h-4 w-4 text-orange-400" />
            )}
          </div>
        </div>
      ))}
    </div>
  )
}
