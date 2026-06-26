"use client"

import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Clock, Brain, BookOpen, FileQuestion } from "lucide-react"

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

interface WeeklyScheduleProps {
  days: DayPlan[]
  totalHours: number
  hoursRemaining: number
  hoursCompleted: number
}

const TYPE_CONFIG: Record<string, { icon: React.ReactNode; color: string; bg: string; border: string }> = {
  practice_questions: {
    icon: <FileQuestion className="h-3 w-3" />,
    color: "text-blue-700",
    bg: "bg-blue-50",
    border: "border-blue-200",
  },
  card_review: {
    icon: <Brain className="h-3 w-3" />,
    color: "text-green-700",
    bg: "bg-green-50",
    border: "border-green-200",
  },
  courseware: {
    icon: <BookOpen className="h-3 w-3" />,
    color: "text-orange-700",
    bg: "bg-orange-50",
    border: "border-orange-200",
  },
}

export function WeeklySchedule({ days, totalHours, hoursRemaining, hoursCompleted }: WeeklyScheduleProps) {
  if (days.length === 0) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Weekly Schedule</CardTitle>
          <CardDescription>No plan generated yet</CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-neutral-400">
            Generate a study plan to see your weekly schedule.
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-lg">Weekly Schedule</CardTitle>
        <CardDescription>Day-by-day breakdown</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex items-center gap-4 text-sm">
          <div className="flex items-center gap-1.5">
            <div className="h-2.5 w-2.5 rounded-full bg-blue-500" />
            <span className="text-neutral-500">Questions</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="h-2.5 w-2.5 rounded-full bg-green-500" />
            <span className="text-neutral-500">Review</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className="h-2.5 w-2.5 rounded-full bg-orange-500" />
            <span className="text-neutral-500">Courseware</span>
          </div>
          <div className="ml-auto flex items-center gap-2 text-xs">
            <Clock className="h-3 w-3 text-neutral-400" />
            <span className="text-neutral-500">{hoursRemaining.toFixed(1)}h remaining</span>
          </div>
        </div>

        <div className="space-y-3">
          {days.map((day) => {
            const today = new Date().toLocaleDateString("en-US", { weekday: "long" })
            const isToday = day.day === today
            const dayCompleted = day.completed_hours || 0

            return (
              <div
                key={day.day}
                className={`rounded-lg border p-3 ${
                  isToday ? "border-blue-300 bg-blue-50/50" : "border-neutral-100"
                }`}
              >
                <div className="mb-2 flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className={`text-sm font-medium ${isToday ? "text-blue-800" : "text-neutral-700"}`}>
                      {day.day}
                    </span>
                    {isToday && (
                      <span className="rounded bg-blue-100 px-1.5 py-0.5 text-[10px] font-medium text-blue-700">
                        TODAY
                      </span>
                    )}
                  </div>
                  <div className="flex items-center gap-2 text-xs text-neutral-500">
                    <span>{dayCompleted.toFixed(1)}h / {day.total_hours.toFixed(1)}h</span>
                    <div className="h-1.5 w-12 overflow-hidden rounded-full bg-neutral-100">
                      <div
                        className="h-full rounded-full bg-blue-500"
                        style={{ width: `${day.total_hours > 0 ? (dayCompleted / day.total_hours) * 100 : 0}%` }}
                      />
                    </div>
                  </div>
                </div>

                <div className="space-y-1">
                  {day.blocks.map((block, i) => {
                    const cfg = TYPE_CONFIG[block.activity_type] || {
                      icon: null, color: "text-neutral-700", bg: "bg-neutral-50", border: "border-neutral-200",
                    }
                    return (
                      <div
                        key={i}
                        className={`flex items-center gap-2 rounded border px-2.5 py-1.5 text-xs ${cfg.bg} ${cfg.border}`}
                      >
                        <span className={cfg.color}>{cfg.icon}</span>
                        <span className={`flex-1 ${cfg.color}`}>{block.description}</span>
                        <span className="text-neutral-400">
                          {block.start_time} - {block.end_time}
                        </span>
                        <span className="text-neutral-400">({block.duration_minutes}m)</span>
                      </div>
                    )
                  })}
                </div>
              </div>
            )
          })}
        </div>
      </CardContent>
    </Card>
  )
}
