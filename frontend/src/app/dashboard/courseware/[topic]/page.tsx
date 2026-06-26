"use client"

import { useEffect, useState } from "react"
import { useParams } from "next/navigation"
import Link from "next/link"
import TopicNav from "@/components/courseware/TopicNav"
import ArticleCard from "@/components/courseware/ArticleCard"
import { Button } from "@/components/ui/button"
import { courseware } from "@/lib/api"
import { ArrowLeft, Search } from "lucide-react"

interface ArticleItem {
  id: string
  title: string
  topic: string
  exam: string | null
  summary: string
  updated_at: string
}

export default function TopicArticlesPage() {
  const params = useParams()
  const topic = params.topic as string
  const [articles, setArticles] = useState<ArticleItem[]>([])
  const [loading, setLoading] = useState(true)

  const topicLabel = topic.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())

  useEffect(() => {
    courseware.articles({ topic })
      .then((data) => setArticles(data.items || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [topic])

  return (
    <div className="flex min-h-[calc(100vh-3.5rem)]">
      <TopicNav />
      <div className="flex-1 space-y-6 p-6">
        <div className="flex items-center gap-4">
          <Button variant="ghost" size="sm" asChild>
            <Link href="/dashboard/courseware">
              <ArrowLeft className="h-4 w-4" />
            </Link>
          </Button>
          <div>
            <h1 className="text-2xl font-bold tracking-tight">{topicLabel}</h1>
            <p className="text-sm text-neutral-500">
              {articles.length} high-yield article{articles.length !== 1 ? "s" : ""}
            </p>
          </div>
        </div>

        {loading ? (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-40 animate-pulse rounded-lg bg-neutral-100" />
            ))}
          </div>
        ) : articles.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <Search className="mb-2 h-8 w-8 text-neutral-300" />
            <p className="text-sm text-neutral-400">No articles published yet in this topic.</p>
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {articles.map((a) => (
              <ArticleCard
                key={a.id}
                id={a.id}
                title={a.title}
                exam={a.exam}
                summary={a.summary}
                updatedAt={a.updated_at}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
