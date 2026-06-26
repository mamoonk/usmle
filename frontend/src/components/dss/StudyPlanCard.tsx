"use client"

import { useState } from "react"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Checkbox } from "@/components/ui/checkbox"
import { RefreshCw, Clock, Calendar, Target, TrendingUp } from "lucide-react"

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

interface StudyPlanCardProps {
  days: DayPlan[]
  totalHours: number
  onRegenerate?: () => void
  onToggleComplete?: (day: string, blockIndex: number) => void
}

const ACTIVITY_COLORS: Record<string, string> = {
  practice_questions: "border-l-blue-500 bg-blue-50",
  card_review: "border-l-green-500 bg-green-50",
  courseware: "border-l-orange-500 bg-orange-50",
}

const ACTIVITY_ICONS: Record<string, string> = {
  practice_questions: "Q",
  card_review: "C",
  courseware: "W",
}

export function StudyPlanCard({ days, totalHours, onRegenerate, onToggleComplete }: StudyPlanCardProps) {
  const today = new Date().toLocaleDateString("en-US", { weekday: "long" })
  const todayPlan = days.find((d) => d.day === today) || days[0]

  const completedHours = days.reduce((sum, d) => sum + (d.completed_hours || 0), 0)
  const progressPct = totalHours > 0 ? Math.min(100, (completedHours / totalHours) * 100) : 0

  return (
    <Card>
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <div>
            <CardTitle className="text-lg">Study Plan</CardTitle>
            <CardDescription>This week&apos;s schedule</CardDescription>
          </div>
          {onRegenerate && (
            <Button variant="outline" size="sm" onClick={onRegenerate}>
              <RefreshCw className="mr-1 h-3 w-3" />
              Regenerate
            </Button>
          )}
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-1">
          <div className="flex items-center justify-between text-sm">
            <span className="text-neutral-500">Progress</span>
            <span className="font-medium">{completedHours.toFixed(1)} / {totalHours.toFixed(1)} hours</span>
          </div>
          <div className="h-2 overflow-hidden rounded-full bg-neutral-100">
            <div
              className="h-full rounded-full bg-blue-600 transition-all duration-500"
              style={{ width: `${progressPct}%` }}
            />
          </div>
        </div>

        {todayPlan && (
          <div className="rounded-lg border border-blue-100 bg-blue-50 p-3">
            <div className="mb-2 flex items-center gap-2 text-sm font-medium text-blue-800">
              <Calendar className="h-4 w-4" />
              Today - {today}
            </div>
            <p className="mb-2 text-sm text-blue-700">
              <Clock className="mr-1 inline h-3 w-3" />
              {todayPlan.total_hours.toFixed(1)} hours planned
            </p>
            <div className="space-y-1.5">
              {todayPlan.blocks.map((block, i) => (
                <div
                  key={i}
                  className={`flex items-center gap-2 rounded border-l-2 px-2.5 py-1.5 text-xs ${
                    ACTIVITY_COLORS[block.activity_type] || "border-l-neutral-300 bg-neutral-50"
                  }`}
                >
                  <Checkbox
                    id={`today-block-${i}`}
                    onChange={() => onToggleComplete?.(today, i)}
                  />
                  <label htmlFor={`today-block-${i}`} className="flex-1 cursor-pointer">
                    <span className="font-medium">{block.description}</span>
                    <span className="ml-2 text-neutral-500">
                      {block.start_time} - {block.end_time}
                    </span>
                  </label>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="space-y-2">
          <h4 className="text-xs font-medium text-neutral-500">This Week</h4>
          <div className="grid gap-1.5 sm:grid-cols-7">
            {days.map((day) => {
              const isToday = day.day === today
              const dayCompleted = day.completed_hours || 0
              const dayPct = day.total_hours > 0 ? (dayCompleted / day.total_hours) * 100 : 0
              return (
                <div
                  key={day.day}
                  className={`rounded-lg p-2 text-center text-xs ${
                    isToday ? "bg-blue-600 text-white" : "bg-neutral-50 text-neutral-600"
                  }`}
                >
                  <div className="font-medium">{day.day.slice(0, 3)}</div>
                  <div className={isToday ? "text-blue-100" : "text-neutral-400"}>{day.total_hours.toFixed(1)}h</div>
                  <div className="mt-1 h-1 overflow-hidden rounded-full bg-neutral-200">
                    <div
                      className={`h-full rounded-full ${isToday ? "bg-white" : "bg-blue-500"}`}
                      style={{ width: `${dayPct}%` }}
                    />
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
