"use client"

import { useEffect, useState } from "react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { analytics } from "@/lib/api"
import { PeerComparison } from "@/components/analytics/PeerComparison"
import { TrendChart } from "@/components/analytics/TrendChart"
import { Loader2, BarChart3, LineChart } from "lucide-react"

export default function AnalyticsPage() {
  const [peerData, setPeerData] = useState<{
    exam: string
    comparisons: Array<{
      metric: string
      user_value: number
      peer_average: number
      percentile: number
      best: number
    }>
  } | null>(null)
  const [trendData, setTrendData] = useState<{
    weekly_trends: Array<{
      week: string
      accuracy: number
      predicted_score: number | null
      questions_done: number
    }>
    system_breakdown: Array<{
      system: string
      current_accuracy: number
      previous_accuracy: number
      change: number
    }>
    overall_accuracy: number
    total_questions_done: number
  } | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      analytics.peerComparison(),
      analytics.trends(),
    ])
      .then(([peer, trends]) => {
        setPeerData(peer)
        setTrendData(trends)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="mx-auto max-w-7xl p-6">
        <div className="flex items-center justify-center py-20">
          <Loader2 className="h-6 w-6 animate-spin text-neutral-400" />
        </div>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-7xl space-y-8 p-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Analytics</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Track your performance, compare with peers, and identify trends.
        </p>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="lg:col-span-5">
          {peerData ? (
            <PeerComparison exam={peerData.exam} comparisons={peerData.comparisons} />
          ) : (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-lg">
                  <BarChart3 className="h-5 w-5 text-neutral-400" />
                  Peer Comparison
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-neutral-400">
                  Complete more questions to unlock peer comparison data.
                </p>
              </CardContent>
            </Card>
          )}
        </div>

        <div className="lg:col-span-7">
          {trendData ? (
            <TrendChart
              weeklyTrends={trendData.weekly_trends}
              systemBreakdown={trendData.system_breakdown}
              overallAccuracy={trendData.overall_accuracy}
              totalQuestionsDone={trendData.total_questions_done}
            />
          ) : (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2 text-lg">
                  <LineChart className="h-5 w-5 text-neutral-400" />
                  Performance Trends
                </CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-neutral-400">
                  Start practicing to see your performance trends over time.
                </p>
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}
