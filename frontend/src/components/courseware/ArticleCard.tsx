"use client"

import Link from "next/link"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { FileText, Clock } from "lucide-react"

interface ArticleCardProps {
  id: string
  title: string
  exam: string | null
  summary: string
  updatedAt: string
}

export default function ArticleCard({ id, title, exam, summary, updatedAt }: ArticleCardProps) {
  const examLabel =
    exam === "step_1" ? "Step 1"
    : exam === "step_2_ck" ? "Step 2 CK"
    : exam === "step_3" ? "Step 3"
    : exam === "all" ? "All Exams"
    : null

  return (
    <Link href={`/dashboard/courseware/article/${id}`}>
      <Card className="h-full transition-all hover:shadow-md hover:border-blue-200 cursor-pointer">
        <CardHeader className="pb-2">
          <div className="flex items-start justify-between gap-2">
            <CardTitle className="text-base leading-snug">{title}</CardTitle>
            <FileText className="mt-0.5 h-4 w-4 shrink-0 text-neutral-400" />
          </div>
        </CardHeader>
        <CardContent className="space-y-2">
          <p className="line-clamp-2 text-sm text-neutral-500 leading-relaxed">
            {summary}
          </p>
          <div className="flex items-center gap-3 text-xs text-neutral-400">
            {examLabel && (
              <span className="rounded-md bg-neutral-100 px-2 py-0.5 font-medium text-neutral-600">
                {examLabel}
              </span>
            )}
            <span className="flex items-center gap-1">
              <Clock className="h-3 w-3" />
              {new Date(updatedAt).toLocaleDateString()}
            </span>
          </div>
        </CardContent>
      </Card>
    </Link>
  )
}
