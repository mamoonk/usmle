"use client"

import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Calendar, Hash, FileText } from "lucide-react"

interface Section {
  id: string
  title: string
  content: string
  order: number
}

interface Image {
  id: string
  url: string
  caption: string | null
  alt_text: string | null
  order: number
}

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
  sections: Section[]
  images: Image[]
}

interface ArticleViewerProps {
  article: ArticleData
}

export default function ArticleViewer({ article }: ArticleViewerProps) {
  const examLabel =
    article.exam === "step_1" ? "Step 1"
    : article.exam === "step_2_ck" ? "Step 2 CK"
    : article.exam === "step_3" ? "Step 3"
    : article.exam === "all" ? "All Exams"
    : article.exam || null

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <div className="flex items-start justify-between gap-4">
            <div className="space-y-1">
              <CardTitle className="text-2xl">{article.title}</CardTitle>
              <CardDescription className="flex items-center gap-3 text-sm">
                <span className="capitalize">{article.topic.replace(/_/g, " ")}</span>
                {examLabel && (
                  <>
                    <span className="text-neutral-300">&middot;</span>
                    <span className="rounded-md bg-neutral-100 px-2 py-0.5 text-xs font-medium text-neutral-600">
                      {examLabel}
                    </span>
                  </>
                )}
              </CardDescription>
            </div>
            <div className="flex items-center gap-3 text-xs text-neutral-400">
              <span className="flex items-center gap-1">
                <Hash className="h-3 w-3" />
                v{article.version}
              </span>
              <span className="flex items-center gap-1">
                <Calendar className="h-3 w-3" />
                {new Date(article.updated_at).toLocaleDateString()}
              </span>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="prose prose-neutral max-w-none text-sm leading-relaxed whitespace-pre-wrap">
            {article.content}
          </div>
        </CardContent>
      </Card>

      {article.sections.length > 0 && (
        <div className="space-y-4">
          {article.sections
            .sort((a, b) => a.order - b.order)
            .map((section) => (
              <Card key={section.id}>
                <CardHeader>
                  <CardTitle className="text-lg flex items-center gap-2">
                    <FileText className="h-4 w-4 text-blue-500" />
                    {section.title}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="prose prose-neutral max-w-none text-sm leading-relaxed whitespace-pre-wrap">
                    {section.content}
                  </div>
                </CardContent>
              </Card>
            ))}
        </div>
      )}

      {article.images.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Figures</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid gap-4 sm:grid-cols-2">
              {article.images
                .sort((a, b) => a.order - b.order)
                .map((img) => (
                  <figure key={img.id} className="overflow-hidden rounded-lg border border-neutral-200">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={img.url}
                      alt={img.alt_text || img.caption || ""}
                      className="w-full object-cover"
                    />
                    {img.caption && (
                      <figcaption className="border-t border-neutral-100 bg-neutral-50 px-3 py-2 text-xs text-neutral-500">
                        {img.caption}
                      </figcaption>
                    )}
                  </figure>
                ))}
            </div>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">High-Yield Summary</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="prose prose-neutral max-w-none text-sm leading-relaxed whitespace-pre-wrap">
            {article.summary}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
