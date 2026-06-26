"use client"

import { useState, useEffect, useRef, useCallback } from "react"
import { Button } from "@/components/ui/button"
import { Play, Pause, RotateCcw, Coffee, Brain } from "lucide-react"
import { study } from "@/lib/api"

const CIRCUMFERENCE = 2 * Math.PI * 90

export default function PomodoroTimer() {
  const [phase, setPhase] = useState<"focus" | "break">("focus")
  const [timeLeft, setTimeLeft] = useState(25 * 60)
  const [isRunning, setIsRunning] = useState(false)
  const [completedPomodoros, setCompletedPomodoros] = useState(0)
  const [totalFocusToday, setTotalFocusToday] = useState(0)
  const [streak, setStreak] = useState(0)
  const [focusDuration, setFocusDuration] = useState(25)
  const [breakDuration, setBreakDuration] = useState(5)
  const [sessionId, setSessionId] = useState<string | null>(null)
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const totalTime = phase === "focus" ? focusDuration * 60 : breakDuration * 60
  const progress = totalTime > 0 ? 1 - timeLeft / totalTime : 0
  const offset = CIRCUMFERENCE * (1 - progress)

  const playNotification = useCallback(() => {
    if (typeof window !== "undefined" && "Notification" in window) {
      if (Notification.permission === "granted") {
        new Notification("Pomodoro Timer", {
          body: phase === "focus" ? "Focus session complete! Take a break." : "Break over! Time to focus.",
        })
      }
    }
    try {
      const ctx = new AudioContext()
      const osc = ctx.createOscillator()
      const gain = ctx.createGain()
      osc.connect(gain)
      gain.connect(ctx.destination)
      osc.frequency.value = 880
      gain.gain.value = 0.3
      osc.start()
      setTimeout(() => { osc.stop(); ctx.close() }, 500)
    } catch {}
  }, [phase])

  const fetchStats = useCallback(async () => {
    try {
      const data = await study.pomodoro.stats()
      setStreak(data.streak)
      const today = new Date().toISOString().split("T")[0]
      const daily = data.weekly?.daily?.[today]
      if (daily) {
        setTotalFocusToday(daily.focus_minutes || 0)
      }
    } catch {}
  }, [])

  const startSession = useCallback(async () => {
    try {
      const data = await study.pomodoro.start(focusDuration, breakDuration)
      setSessionId(data.id)
    } catch {}
  }, [focusDuration, breakDuration])

  const completePomodoro = useCallback(async () => {
    if (sessionId) {
      try {
        await study.pomodoro.complete(sessionId)
        setCompletedPomodoros((p) => p + 1)
        fetchStats()
      } catch {}
    }
  }, [sessionId, fetchStats])

  const endSession = useCallback(async () => {
    if (sessionId) {
      try {
        await study.pomodoro.end(sessionId)
      } catch {}
      setSessionId(null)
    }
  }, [sessionId])

  useEffect(() => {
    if (typeof window !== "undefined" && "Notification" in window && Notification.permission === "default") {
      Notification.requestPermission()
    }
  }, [])

  useEffect(() => {
    if (isRunning && timeLeft > 0) {
      intervalRef.current = setInterval(() => {
        setTimeLeft((t) => t - 1)
      }, 1000)
    } else if (timeLeft === 0 && isRunning) {
      playNotification()
      if (phase === "focus") {
        completePomodoro()
        setPhase("break")
        setTimeLeft(breakDuration * 60)
      } else {
        setPhase("focus")
        setTimeLeft(focusDuration * 60)
      }
    }
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current)
    }
  }, [isRunning, timeLeft, phase, focusDuration, breakDuration, playNotification, completePomodoro])

  const handleStart = () => {
    if (!sessionId) startSession()
    setIsRunning(true)
  }

  const handlePause = () => setIsRunning(false)

  const handleReset = () => {
    setIsRunning(false)
    endSession()
    setPhase("focus")
    setTimeLeft(focusDuration * 60)
    setCompletedPomodoros(0)
  }

  const formatTime = (seconds: number) => {
    const m = Math.floor(seconds / 60)
    const s = seconds % 60
    return `${m.toString().padStart(2, "0")}:${s.toString().padStart(2, "0")}`
  }

  return (
    <div className="flex flex-col items-center gap-6">
      <div className="relative flex items-center justify-center">
        <svg width="220" height="220" className="-rotate-90">
          <circle cx="110" cy="110" r="90" fill="none" stroke="#e5e7eb" strokeWidth="8" />
          <circle
            cx="110"
            cy="110"
            r="90"
            fill="none"
            stroke={phase === "focus" ? "#2563eb" : "#16a34a"}
            strokeWidth="8"
            strokeDasharray={CIRCUMFERENCE}
            strokeDashoffset={offset}
            strokeLinecap="round"
            className="transition-all duration-1000 ease-linear"
          />
        </svg>
        <div className="absolute flex flex-col items-center">
          <span className="text-4xl font-bold tabular-nums tracking-tight">
            {formatTime(timeLeft)}
          </span>
          <span className="mt-1 flex items-center gap-1 text-sm text-neutral-500">
            {phase === "focus" ? (
              <><Brain className="h-4 w-4 text-blue-600" /> Focus</>
            ) : (
              <><Coffee className="h-4 w-4 text-green-600" /> Break</>
            )}
          </span>
        </div>
      </div>

      <div className="flex items-center gap-3">
        {!isRunning ? (
          <Button onClick={handleStart} size="lg" className="gap-2">
            <Play className="h-5 w-5" /> Start
          </Button>
        ) : (
          <Button onClick={handlePause} variant="outline" size="lg" className="gap-2">
            <Pause className="h-5 w-5" /> Pause
          </Button>
        )}
        <Button onClick={handleReset} variant="ghost" size="icon">
          <RotateCcw className="h-5 w-5" />
        </Button>
      </div>

      <div className="grid grid-cols-3 gap-4 text-center text-sm">
        <div>
          <p className="text-2xl font-bold text-blue-600">{completedPomodoros}</p>
          <p className="text-neutral-500">Pomodoros</p>
        </div>
        <div>
          <p className="text-2xl font-bold text-green-600">{totalFocusToday}</p>
          <p className="text-neutral-500">Focus Min</p>
        </div>
        <div>
          <p className="text-2xl font-bold text-amber-600">{streak}</p>
          <p className="text-neutral-500">Day Streak</p>
        </div>
      </div>
    </div>
  )
}
