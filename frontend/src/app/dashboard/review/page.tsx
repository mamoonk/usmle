"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { cards } from "@/lib/api"
import { Brain, Target, Flame, BarChart3, AlertTriangle, Play, Download, Loader2 } from "lucide-react"

interface Stats {
  total_cards: number
  cards_due_today: number
  cards_reviewed_today: number
  average_retention: number
  streak: number
}

export default function ReviewPage() {
  const [stats, setStats] = useState<Stats | null>(null)
  const [loading, setLoading] = useState(true)
  const [exporting, setExporting] = useState(false)
  const [exportMsg, setExportMsg] = useState<string | null>(null)

  useEffect(() => {
    cards.stats().then(setStats).catch(() => {}).finally(() => setLoading(false))
  }, [])

  async function handleExportAnki() {
    setExporting(true)
    setExportMsg(null)
    try {
      const result = await cards.exportAnki()
      const blob = new Blob([JSON.stringify(result, null, 2)], { type: "application/json" })
      const url = URL.createObjectURL(blob)
      const a = document.createElement("a")
      a.href = url
      a.download = "usmle-cards.json"
      a.click()
      URL.revokeObjectURL(url)
      setExportMsg(`Exported ${result.cards.length} card${result.cards.length === 1 ? "" : "s"} to Anki-compatible JSON.`)
    } catch {
      setExportMsg("Export failed. Try again.")
    } finally {
      setExporting(false)
    }
  }

  return (
    <div className="mx-auto max-w-4xl space-y-8 p-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Review Hub</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Spaced repetition powered by FSRS-5.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Due Today</CardTitle>
            <Brain className="h-4 w-4 text-blue-500" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{stats?.cards_due_today ?? 0}</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Retention</CardTitle>
            <Target className="h-4 w-4 text-green-500" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{stats?.average_retention ?? 0}%</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Streak</CardTitle>
            <Flame className="h-4 w-4 text-orange-500" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{stats?.streak ?? 0} days</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Reviewed Today</CardTitle>
            <BarChart3 className="h-4 w-4 text-neutral-400" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{stats?.cards_reviewed_today ?? 0}</p>
          </CardContent>
        </Card>
      </div>

      <div className="flex flex-col gap-4 sm:flex-row">
        <Link href="/dashboard/review/session" className="flex-1">
          <Button size="lg" className="w-full gap-2" disabled={!stats || stats.cards_due_today === 0}>
            <Play className="h-5 w-5" />
            {stats && stats.cards_due_today > 0
              ? `Start Review (${stats.cards_due_today} cards)`
              : "No Cards Due"}
          </Button>
        </Link>
        <Link href="/dashboard/review/weaknesses">
          <Button variant="outline" size="lg" className="w-full gap-2 sm:w-auto">
            <AlertTriangle className="h-5 w-5" />
            Weakness Analysis
          </Button>
        </Link>
        <Button
          variant="outline"
          size="lg"
          className="gap-2"
          onClick={handleExportAnki}
          disabled={exporting || !stats || stats.total_cards === 0}
        >
          {exporting ? <Loader2 className="h-5 w-5 animate-spin" /> : <Download className="h-5 w-5" />}
          Export to Anki
        </Button>
      </div>

      {exportMsg && (
        <div className="rounded-lg border border-blue-200 bg-blue-50 p-4 text-sm text-blue-800">
          {exportMsg}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">How It Works</CardTitle>
            <CardDescription>FSRS-5 spaced repetition</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3 text-sm text-neutral-600">
            <p>Each card has a <strong>stability</strong> and <strong>difficulty</strong> parameter that adapts based on your recall performance.</p>
            <ul className="list-inside list-disc space-y-1">
              <li><strong>Again</strong> — you didn&apos;t recall it at all</li>
              <li><strong>Hard</strong> — you recalled it with significant effort</li>
              <li><strong>Good</strong> — you recalled it correctly with some effort</li>
              <li><strong>Easy</strong> — you recalled it immediately</li>
            </ul>
            <p>Cards you struggle with appear more frequently; cards you know well are spaced further apart.</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Total Cards</CardTitle>
            <CardDescription>All review cards in your deck</CardDescription>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">{stats?.total_cards ?? 0}</p>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
