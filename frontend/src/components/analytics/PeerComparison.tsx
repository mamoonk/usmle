"use client"

import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { TrendingUp, TrendingDown, Minus, Users } from "lucide-react"

interface ComparisonItem {
  metric: string
  user_value: number
  peer_average: number
  percentile: number
  best: number
}

interface PeerComparisonProps {
  exam: string
  comparisons: ComparisonItem[]
}

function PercentileGauge({ percentile }: { percentile: number }) {
  const color =
    percentile >= 80 ? "text-green-600" :
    percentile >= 50 ? "text-yellow-600" :
    "text-red-600"

  const bgColor =
    percentile >= 80 ? "bg-green-100 border-green-200" :
    percentile >= 50 ? "bg-yellow-100 border-yellow-200" :
    "bg-red-100 border-red-200"

  return (
    <div className={`flex flex-col items-center rounded-lg border p-3 ${bgColor}`}>
      <span className={`text-2xl font-bold ${color}`}>{percentile}th</span>
      <span className={`text-xs ${color}`}>percentile</span>
    </div>
  )
}

function TrendIcon({ value, average }: { value: number; average: number }) {
  if (value > average) return <TrendingUp className="h-4 w-4 text-green-500" />
  if (value < average) return <TrendingDown className="h-4 w-4 text-red-500" />
  return <Minus className="h-4 w-4 text-neutral-400" />
}

export function PeerComparison({ exam, comparisons }: PeerComparisonProps) {
  const examLabel = exam.replace(/_/g, " ").replace(/\b\w/g, (l) => l.toUpperCase())

  if (comparisons.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Peer Comparison</CardTitle>
          <CardDescription>{examLabel}</CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-neutral-400">
            Complete more questions to see how you compare with peers.
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-lg">Peer Comparison</CardTitle>
            <CardDescription>{examLabel}</CardDescription>
          </div>
          <Users className="h-5 w-5 text-neutral-400" />
        </div>
      </CardHeader>
      <CardContent className="space-y-5">
        <div className="grid grid-cols-3 gap-3">
          {comparisons.map((c) => (
            <PercentileGauge key={c.metric} percentile={c.percentile} />
          ))}
        </div>

        <div className="space-y-3">
          {comparisons.map((c) => (
            <div key={c.metric} className="rounded-lg border border-neutral-100 bg-neutral-50 p-3">
              <div className="mb-2 flex items-center justify-between">
                <span className="text-xs font-medium text-neutral-500">{c.metric}</span>
                <TrendIcon value={c.user_value} average={c.peer_average} />
              </div>
              <div className="mb-2 flex items-baseline justify-between">
                <span className="text-xl font-bold text-neutral-900">{c.user_value}</span>
                <span className="text-sm text-neutral-400">avg: {c.peer_average}</span>
              </div>
              <div className="relative h-2 overflow-hidden rounded-full bg-neutral-200">
                <div
                  className="absolute h-full rounded-full bg-blue-500"
                  style={{ width: `${Math.min(100, (c.user_value / (c.best || 1)) * 100)}%` }}
                />
                <div
                  className="absolute h-full w-0.5 bg-neutral-900"
                  style={{ left: `${Math.min(100, (c.peer_average / (c.best || 1)) * 100)}%` }}
                />
              </div>
              <div className="mt-1 flex justify-between text-[10px] text-neutral-400">
                <span>0</span>
                <span>Best: {c.best}</span>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
