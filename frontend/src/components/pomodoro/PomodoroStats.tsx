"use client"

import { useEffect, useState } from "react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { study } from "@/lib/api"

interface WeeklyStats {
  daily: Record<string, { focus_minutes: number; sessions: number }>
  total_focus_minutes: number
}

export default function PomodoroStats() {
  const [stats, setStats] = useState<WeeklyStats | null>(null)
  const [streak, setStreak] = useState(0)

  useEffect(() => {
    study.pomodoro.stats().then((data) => {
      setStreak(data.streak)
      setStats(data.weekly)
    }).catch(() => {})
  }, [])

  const days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
  const today = new Date()
  const weekDays = Array.from({ length: 7 }, (_, i) => {
    const d = new Date(today)
    d.setDate(d.getDate() - (6 - i))
    return d
  })

  const maxMinutes = Math.max(
    1,
    ...weekDays.map((d) => {
      const key = d.toISOString().split("T")[0]
      return stats?.daily?.[key]?.focus_minutes ?? 0
    })
  )

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Weekly Focus Time</CardTitle>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="flex items-center justify-around gap-2">
          {weekDays.map((d) => {
            const key = d.toISOString().split("T")[0]
            const minutes = stats?.daily?.[key]?.focus_minutes ?? 0
            const height = Math.max(4, (minutes / maxMinutes) * 120)
            return (
              <div key={key} className="flex flex-col items-center gap-1">
                <span className="text-xs text-neutral-400">{d.getDate()}</span>
                <div className="flex items-end" style={{ height: 120 }}>
                  <div
                    className="w-8 rounded-t-md bg-blue-500 transition-all"
                    style={{ height }}
                    title={`${minutes} min`}
                  />
                </div>
                <span className="text-xs text-neutral-500">{days[d.getDay()]}</span>
              </div>
            )
          })}
        </div>

        <div className="grid grid-cols-2 gap-4 border-t border-neutral-100 pt-4">
          <div className="text-center">
            <p className="text-2xl font-bold text-amber-600">{streak}</p>
            <p className="text-xs text-neutral-500">Current Streak (days)</p>
          </div>
          <div className="text-center">
            <p className="text-2xl font-bold text-blue-600">
              {stats ? Math.round(stats.total_focus_minutes / 6) / 10 : 0}
            </p>
            <p className="text-xs text-neutral-500">Hours This Week</p>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
