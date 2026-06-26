"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import PomodoroTimer from "@/components/pomodoro/PomodoroTimer"
import { study } from "@/lib/api"
import { BookOpen, Palette, TrendingUp, Target } from "lucide-react"

export default function StudyHubPage() {
  const [weeklyMinutes, setWeeklyMinutes] = useState(0)
  const [streak, setStreak] = useState(0)
  const [mnemonicCount, setMnemonicCount] = useState(0)

  useEffect(() => {
    study.pomodoro.stats().then((data) => {
      setStreak(data.streak)
      setWeeklyMinutes(data.weekly?.total_focus_minutes || 0)
    }).catch(() => {})
    study.mnemonics.list().then((data) => {
      setMnemonicCount(data.length)
    }).catch(() => {})
  }, [])

  return (
    <div className="mx-auto max-w-7xl space-y-8 p-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Study Tools</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Pomodoro timer, mnemonics, and sketch tools to supercharge your study sessions.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Study Streak</CardTitle>
            <TrendingUp className="h-4 w-4 text-amber-500" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{streak} days</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Focus This Week</CardTitle>
            <Target className="h-4 w-4 text-blue-500" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{weeklyMinutes} min</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Mnemonics</CardTitle>
            <Palette className="h-4 w-4 text-purple-500" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{mnemonicCount}</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Sessions</CardTitle>
            <BookOpen className="h-4 w-4 text-green-500" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">-</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Pomodoro Timer</CardTitle>
            <CardDescription>Stay focused with timed study sessions</CardDescription>
          </CardHeader>
          <CardContent>
            <PomodoroTimer />
            <div className="mt-4 text-center">
              <Button variant="outline" asChild>
                <Link href="/dashboard/study/pomodoro">Full Pomodoro View</Link>
              </Button>
            </div>
          </CardContent>
        </Card>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Mnemonics</CardTitle>
              <CardDescription>Visual memory aids and sketches</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-col gap-3">
              <Button asChild>
                <Link href="/dashboard/study/mnemonics/new">
                  <Palette className="mr-2 h-4 w-4" /> Create Mnemonic
                </Link>
              </Button>
              <Button variant="outline" asChild>
                <Link href="/dashboard/study/mnemonics">Browse Library</Link>
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Pathway Sketcher</CardTitle>
              <CardDescription>Draw detailed pathway diagrams</CardDescription>
            </CardHeader>
            <CardContent>
              <Button variant="secondary" asChild className="w-full">
                <Link href="/dashboard/study/mnemonics/new?sketch=true">Open Canvas</Link>
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
