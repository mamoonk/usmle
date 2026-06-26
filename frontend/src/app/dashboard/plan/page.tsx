"use client"

import { useEffect, useState } from "react"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { dss } from "@/lib/api"
import { StudyPlanCard } from "@/components/dss/StudyPlanCard"
import { WeeklySchedule } from "@/components/dss/WeeklySchedule"
import { Loader2, Calendar, Clock, Target } from "lucide-react"

interface DayBlock {
  start_time: string
  end_time: string
  activity_type: string
  system: string | null
  duration_minutes: number
  description: string
}

interface DayPlan {
  day: string
  date: string
  total_hours: number
  blocks: DayBlock[]
  completed_hours?: number
}

export default function PlanPage() {
  const [plan, setPlan] = useState<{
    id: string
    week_start: string
    total_hours: number
    days: DayPlan[]
  } | null>(null)
  const [weekly, setWeekly] = useState<{
    week_start: string
    days: DayPlan[]
    total_hours: number
    hours_remaining: number
    hours_completed: number
  } | null>(null)
  const [loading, setLoading] = useState(true)
  const [showGenerate, setShowGenerate] = useState(false)
  const [weeklyHours, setWeeklyHours] = useState("35")
  const [targetScore, setTargetScore] = useState("")
  const [generating, setGenerating] = useState(false)

  useEffect(() => {
    loadPlan()
  }, [])

  async function loadPlan() {
    setLoading(true)
    try {
      const [planData, weeklyData] = await Promise.all([
        dss.plan(),
        dss.weekly(),
      ])
      setPlan(planData)
      setWeekly(weeklyData)
      if (!planData) setShowGenerate(true)
    } catch {
      setShowGenerate(true)
    } finally {
      setLoading(false)
    }
  }

  async function handleGenerate() {
    if (!weeklyHours) return
    setGenerating(true)
    try {
      const result = await dss.generate(
        parseFloat(weeklyHours),
        targetScore ? parseInt(targetScore) : undefined
      )
      setPlan(result)
      const weeklyData = await dss.weekly()
      setWeekly(weeklyData)
      setShowGenerate(false)
    } catch {
      // ignore
    } finally {
      setGenerating(false)
    }
  }

  async function handleRegenerate() {
    setShowGenerate(true)
  }

  async function handleAdjust() {
    try {
      const result = await dss.adjust()
      setPlan(result)
      const weeklyData = await dss.weekly()
      setWeekly(weeklyData)
    } catch {
      // ignore
    }
  }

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
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Study Plan</h1>
          <p className="mt-1 text-sm text-neutral-500">
            Personalized weekly study schedule based on your goals and performance.
          </p>
        </div>
        {plan && (
          <Button variant="outline" size="sm" onClick={handleAdjust}>
            <Clock className="mr-1 h-3 w-3" />
            Adjust Plan
          </Button>
        )}
      </div>

      {showGenerate ? (
        <Card className="mx-auto max-w-md">
          <CardHeader>
            <CardTitle className="text-lg">Generate Your Study Plan</CardTitle>
            <CardDescription>
              Set your weekly study target and optionally a target score.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-medium text-neutral-700">Weekly Study Hours</label>
              <Input
                type="number"
                value={weeklyHours}
                onChange={(e) => setWeeklyHours(e.target.value)}
                placeholder="e.g. 35"
                min={1}
                max={168}
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium text-neutral-700">
                Target Score (optional)
              </label>
              <Input
                type="number"
                value={targetScore}
                onChange={(e) => setTargetScore(e.target.value)}
                placeholder="e.g. 250"
                min={150}
                max={300}
              />
            </div>
          </CardContent>
          <CardFooter>
            <Button
              className="w-full"
              onClick={handleGenerate}
              disabled={generating || !weeklyHours}
            >
              {generating ? (
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
              ) : (
                <Calendar className="mr-2 h-4 w-4" />
              )}
              Generate Plan
            </Button>
          </CardFooter>
        </Card>
      ) : (
        <div className="grid gap-6 lg:grid-cols-12">
          <div className="lg:col-span-5">
            <StudyPlanCard
              days={plan?.days || []}
              totalHours={plan?.total_hours || 0}
              onRegenerate={handleRegenerate}
            />
          </div>
          <div className="lg:col-span-7">
            <WeeklySchedule
              days={weekly?.days || []}
              totalHours={weekly?.total_hours || 0}
              hoursRemaining={weekly?.hours_remaining || 0}
              hoursCompleted={weekly?.hours_completed || 0}
            />
          </div>
        </div>
      )}
    </div>
  )
}
