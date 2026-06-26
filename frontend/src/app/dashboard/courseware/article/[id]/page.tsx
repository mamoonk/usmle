"use client"

import { useEffect, useState } from "react"
import { useParams, useRouter } from "next/navigation"
import Link from "next/link"
import ArticleViewer from "@/components/courseware/ArticleViewer"
import { Button } from "@/components/ui/button"
import { courseware } from "@/lib/api"
import { ArrowLeft, FileText } from "lucide-react"

interface ArticleData {
  id: string
  title: string
  topic: string
  exam: string | null
  content: string
  summary: string
  version: number
  updated_at: string
  created_at: string
  sections: Array<{ id: string; title: string; content: string; order: number }>
  images: Array<{ id: string; url: string; caption: string | null; alt_text: string | null; order: number }>
}

export default function ArticleReaderPage() {
  const params = useParams()
  const router = useRouter()
  const id = params.id as string
  const [article, setArticle] = useState<ArticleData | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!id) return
    courseware.getArticle(id)
      .then(setArticle)
      .catch(() => router.push("/dashboard/courseware"))
      .finally(() => setLoading(false))
  }, [id, router])

  if (loading) {
    return (
      <div className="mx-auto max-w-4xl space-y-6 p-6">
        <div className="h-8 w-48 animate-pulse rounded bg-neutral-100" />
        <div className="h-64 animate-pulse rounded-lg bg-neutral-100" />
      </div>
    )
  }

  if (!article) {
    return (
      <div className="flex flex-col items-center justify-center py-24 text-center">
        <FileText className="mb-2 h-8 w-8 text-neutral-300" />
        <p className="text-sm text-neutral-400">Article not found.</p>
        <Button variant="outline" className="mt-4" asChild>
          <Link href="/dashboard/courseware">Back to Courseware</Link>
        </Button>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6 p-6">
      <Button variant="ghost" size="sm" asChild>
        <Link href={`/dashboard/courseware/${article.topic}`}>
          <ArrowLeft className="mr-1 h-4 w-4" />
          Back to {article.topic.replace(/_/g, " ")}
        </Link>
      </Button>

      <ArticleViewer article={article} />
    </div>
  )
}
