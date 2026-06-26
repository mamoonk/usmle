"use client"

import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { TrendingUp, TrendingDown, Minus, ArrowUp, ArrowDown } from "lucide-react"

interface TrendPoint {
  week: string
  accuracy: number
  predicted_score: number | null
  questions_done: number
}

interface SystemBreakdown {
  system: string
  current_accuracy: number
  previous_accuracy: number
  change: number
}

interface TrendChartProps {
  weeklyTrends: TrendPoint[]
  systemBreakdown: SystemBreakdown[]
  overallAccuracy: number
  totalQuestionsDone: number
}

function MiniSparkline({ data, width = 120, height = 32 }: { data: number[]; width?: number; height?: number }) {
  if (data.length < 2) return null
  const max = Math.max(...data)
  const min = Math.min(...data)
  const range = max - min || 1
  const points = data.map((v, i) => {
    const x = (i / (data.length - 1)) * width
    const y = height - ((v - min) / range) * (height - 4) - 2
    return `${x},${y}`
  })
  const d = `M${points.join(" L")}`
  return (
    <svg width={width} height={height} className="overflow-visible">
      <path d={d} fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

function SystemRadar({ systems }: { systems: SystemBreakdown[] }) {
  if (systems.length === 0) {
    return <p className="text-sm text-neutral-400">No system data available yet.</p>
  }

  return (
    <div className="space-y-2">
      {systems.map((s) => {
        const ArrowIcon = s.change > 0 ? ArrowUp : s.change < 0 ? ArrowDown : Minus
        const changeColor = s.change > 0 ? "text-green-600" : s.change < 0 ? "text-red-600" : "text-neutral-400"
        return (
          <div key={s.system} className="flex items-center gap-3 rounded-lg border border-neutral-100 px-3 py-2">
            <div className="flex-1">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium capitalize text-neutral-700">
                  {s.system.replace(/_/g, " ")}
                </span>
                <div className={`flex items-center gap-1 text-xs font-medium ${changeColor}`}>
                  <ArrowIcon className="h-3 w-3" />
                  {s.change > 0 ? "+" : ""}{s.change.toFixed(1)}%
                </div>
              </div>
              <div className="mt-1 flex items-center gap-2">
                <div className="flex-1">
                  <div className="h-1.5 overflow-hidden rounded-full bg-neutral-100">
                    <div
                      className="h-full rounded-full bg-blue-500"
                      style={{ width: `${s.current_accuracy}%` }}
                    />
                  </div>
                </div>
                <span className="text-xs font-medium text-neutral-500">{s.current_accuracy.toFixed(0)}%</span>
              </div>
            </div>
          </div>
        )
      })}
    </div>
  )
}

export function TrendChart({ weeklyTrends, systemBreakdown, overallAccuracy, totalQuestionsDone }: TrendChartProps) {
  const accuracyData = weeklyTrends.map((t) => t.accuracy)
  const scoreData = weeklyTrends.map((t) => t.predicted_score).filter((s): s is number => s !== null)

  const latestAccuracy = accuracyData[accuracyData.length - 1] || 0
  const earliestAccuracy = accuracyData[0] || 0
  const accuracyChange = latestAccuracy - earliestAccuracy
  const isImproving = accuracyChange >= 0

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <Card>
        <CardHeader className="pb-3">
          <div className="flex items-center justify-between">
            <div>
              <CardTitle className="text-lg">Accuracy Trend</CardTitle>
              <CardDescription>Weekly performance over time</CardDescription>
            </div>
            <div className={`flex items-center gap-1 text-sm font-medium ${
              isImproving ? "text-green-600" : "text-red-600"
            }`}>
              {isImproving ? <TrendingUp className="h-4 w-4" /> : <TrendingDown className="h-4 w-4" />}
              {accuracyChange > 0 ? "+" : ""}{accuracyChange.toFixed(1)}%
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {weeklyTrends.length > 0 ? (
            <div className="space-y-4">
              <div className="flex items-end justify-center">
                <MiniSparkline data={accuracyData} width={200} height={48} />
              </div>
              <div className="grid grid-cols-3 gap-2 text-center text-xs">
                <div>
                  <div className="font-medium text-neutral-900">{overallAccuracy.toFixed(1)}%</div>
                  <div className="text-neutral-400">Overall</div>
                </div>
                <div>
                  <div className="font-medium text-neutral-900">{weeklyTrends.length}</div>
                  <div className="text-neutral-400">Weeks</div>
                </div>
                <div>
                  <div className="font-medium text-neutral-900">{totalQuestionsDone}</div>
                  <div className="text-neutral-400">Questions</div>
                </div>
              </div>
              {weeklyTrends.length > 1 && (
                <div className="max-h-40 space-y-1 overflow-y-auto">
                  {[...weeklyTrends].reverse().map((tw) => (
                    <div key={tw.week} className="flex items-center justify-between rounded px-2 py-1 text-xs hover:bg-neutral-50">
                      <span className="text-neutral-500">{tw.week}</span>
                      <div className="flex items-center gap-3">
                        <span className="font-medium text-neutral-700">{tw.accuracy.toFixed(1)}%</span>
                        <span className="text-neutral-400">{tw.questions_done}q</span>
                        {tw.predicted_score && (
                          <span className="text-neutral-400">score: {tw.predicted_score}</span>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <p className="text-sm text-neutral-400">No trend data available yet.</p>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-lg">System Breakdown</CardTitle>
          <CardDescription>Accuracy change vs previous week</CardDescription>
        </CardHeader>
        <CardContent>
          <SystemRadar systems={systemBreakdown} />
        </CardContent>
      </Card>
    </div>
  )
}
