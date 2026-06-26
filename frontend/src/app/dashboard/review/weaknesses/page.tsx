"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { WeaknessHeatmap } from "@/components/weakness/WeaknessHeatmap"
import { WeaknessList } from "@/components/weakness/WeaknessList"
import { weakness } from "@/lib/api"
import { ArrowLeft, FileText, Sparkles, Loader2 } from "lucide-react"

export default function WeaknessesPage() {
  const [analysis, setAnalysis] = useState<any>(null)
  const [heatmap, setHeatmap] = useState<any>(null)
  const [generating, setGenerating] = useState(false)
  const [generateResult, setGenerateResult] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      weakness.analysis(),
      weakness.heatmap(),
    ]).then(([a, h]) => {
      setAnalysis(a)
      setHeatmap(h)
    }).catch(() => {}).finally(() => setLoading(false))
  }, [])

  async function handleGenerateCards() {
    setGenerating(true)
    setGenerateResult(null)
    try {
      const result = await weakness.generateCards(20)
      setGenerateResult(`Created ${result.cards_created} review card${result.cards_created === 1 ? "" : "s"} from missed questions.`)
    } catch {
      setGenerateResult("Failed to generate cards. Try again.")
    } finally {
      setGenerating(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="h-6 w-6 animate-spin text-neutral-400" />
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-6xl space-y-8 p-6">
      <div className="flex items-center justify-between">
        <div>
          <div className="flex items-center gap-2">
            <Link href="/dashboard/review" className="text-neutral-400 hover:text-neutral-600">
              <ArrowLeft className="h-4 w-4" />
            </Link>
            <h1 className="text-2xl font-bold tracking-tight">Weakness Analysis</h1>
          </div>
          <p className="mt-1 text-sm text-neutral-500">
            Identify weak systems and disciplines, then generate targeted review cards.
          </p>
        </div>
        <Button
          onClick={handleGenerateCards}
          disabled={generating}
          className="gap-2"
        >
          {generating ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <Sparkles className="h-4 w-4" />
          )}
          Generate Review Cards
        </Button>
      </div>

      {generateResult && (
        <div className="rounded-lg border border-green-200 bg-green-50 p-4 text-sm text-green-800">
          {generateResult}
        </div>
      )}

      {analysis && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Performance by System &amp; Discipline</CardTitle>
            <CardDescription>
              Overall accuracy: {analysis.overall_accuracy}% &middot;{" "}
              {analysis.weaknesses.length} system-discipline combinations analyzed
            </CardDescription>
          </CardHeader>
          <CardContent>
            <WeaknessList weaknesses={analysis.weaknesses} />
          </CardContent>
        </Card>
      )}

      {heatmap && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Heatmap</CardTitle>
            <CardDescription>System x Discipline performance matrix</CardDescription>
          </CardHeader>
          <CardContent>
            <WeaknessHeatmap
              systems={heatmap.systems}
              disciplines={heatmap.disciplines}
              cells={heatmap.cells}
            />
          </CardContent>
        </Card>
      )}
    </div>
  )
}
