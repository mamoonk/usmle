"use client"

import Link from "next/link"
import { ArrowLeft } from "lucide-react"
import { Button } from "@/components/ui/button"
import PomodoroTimer from "@/components/pomodoro/PomodoroTimer"
import PomodoroStats from "@/components/pomodoro/PomodoroStats"

export default function PomodoroPage() {
  return (
    <div className="mx-auto max-w-2xl space-y-8 p-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="icon" asChild>
          <Link href="/dashboard/study">
            <ArrowLeft className="h-5 w-5" />
          </Link>
        </Button>
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Pomodoro Timer</h1>
          <p className="text-sm text-neutral-500">Focus, break, repeat.</p>
        </div>
      </div>

      <div className="flex justify-center">
        <PomodoroTimer />
      </div>

      <PomodoroStats />
    </div>
  )
}
