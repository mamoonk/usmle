"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { courseware } from "@/lib/api"
import {
  Heart, Wind, UtensilsCrossed, Droplets, FlaskConical, Brain,
  Smile, Bone, VenusAndMars, Dna, Bug, Activity,
  Shield, BarChart3, MessageSquareText, Stethoscope,
} from "lucide-react"

const topicIcons: Record<string, React.ReactNode> = {
  cardiology: <Heart className="h-6 w-6 text-red-500" />,
  pulmonology: <Wind className="h-6 w-6 text-blue-500" />,
  gastroenterology: <UtensilsCrossed className="h-6 w-6 text-amber-600" />,
  nephrology: <Droplets className="h-6 w-6 text-purple-500" />,
  endocrinology: <FlaskConical className="h-6 w-6 text-teal-500" />,
  neurology: <Brain className="h-6 w-6 text-indigo-500" />,
  psychiatry: <Smile className="h-6 w-6 text-pink-500" />,
  musculoskeletal: <Bone className="h-6 w-6 text-stone-500" />,
  reproductive: <VenusAndMars className="h-6 w-6 text-rose-500" />,
  hematology_oncology: <Dna className="h-6 w-6 text-red-600" />,
  infectious_disease: <Bug className="h-6 w-6 text-green-600" />,
  dermatology: <Activity className="h-6 w-6 text-orange-500" />,
  immunology_allergy: <Shield className="h-6 w-6 text-cyan-500" />,
  biostatistics_epidemiology: <BarChart3 className="h-6 w-6 text-slate-600" />,
  ethics_communication: <MessageSquareText className="h-6 w-6 text-gray-500" />,
  ccs_guidance: <Stethoscope className="h-6 w-6 text-emerald-500" />,
}

export default function CoursewareHubPage() {
  const [topics, setTopics] = useState<Array<{ topic: string; label: string; article_count: number }>>([])

  useEffect(() => {
    courseware.topics().then(setTopics).catch(() => {})
  }, [])

  return (
    <div className="mx-auto max-w-7xl space-y-8 p-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">High-Yield Courseware</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Comprehensive reference library covering all USMLE topics with high-yield summaries.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {topics.map((t) => (
          <Link key={t.topic} href={`/dashboard/courseware/${t.topic}`}>
            <Card className="h-full transition-all hover:shadow-md hover:border-blue-200 cursor-pointer">
              <CardHeader className="pb-2">
                <div className="flex items-start justify-between">
                  <div className="rounded-lg bg-neutral-50 p-2">
                    {topicIcons[t.topic] || <Stethoscope className="h-6 w-6 text-neutral-400" />}
                  </div>
                  <span className="text-xs font-medium text-neutral-400">
                    {t.article_count} {t.article_count === 1 ? "article" : "articles"}
                  </span>
                </div>
                <CardTitle className="mt-2 text-base">{t.label}</CardTitle>
              </CardHeader>
              <CardContent>
                <CardDescription className="text-xs">
                  Browse high-yield articles for {t.label.toLowerCase()}.
                </CardDescription>
              </CardContent>
            </Card>
          </Link>
        ))}
      </div>
    </div>
  )
}
