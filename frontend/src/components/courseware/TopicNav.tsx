"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import { usePathname } from "next/navigation"
import { cn } from "@/lib/utils"
import { courseware } from "@/lib/api"
import { ScrollText } from "lucide-react"

export default function TopicNav() {
  const pathname = usePathname()
  const [topics, setTopics] = useState<Array<{ topic: string; label: string; article_count: number }>>([])

  useEffect(() => {
    courseware.topics().then(setTopics).catch(() => {})
  }, [])

  if (!topics.length) return null

  const currentTopic = pathname.split("/").pop()

  return (
    <nav className="w-64 shrink-0 border-r border-neutral-200 bg-white p-4">
      <div className="mb-4 flex items-center gap-2 text-sm font-medium text-neutral-900">
        <ScrollText className="h-4 w-4" />
        Topics
      </div>
      <ul className="space-y-1">
        {topics.map((t) => (
          <li key={t.topic}>
            <Link
              href={`/dashboard/courseware/${t.topic}`}
              className={cn(
                "flex items-center justify-between rounded-md px-3 py-2 text-sm transition-colors",
                currentTopic === t.topic
                  ? "bg-blue-50 text-blue-700 font-medium"
                  : "text-neutral-600 hover:bg-neutral-50 hover:text-neutral-900",
              )}
            >
              <span>{t.label}</span>
              <span className="text-xs text-neutral-400">{t.article_count}</span>
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  )
}
