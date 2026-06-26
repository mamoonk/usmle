"use client"

import { AiTutorPanel } from "@/components/ai/AiTutorPanel"

export default function AiTutorPage() {
  return (
    <div className="mx-auto flex h-[calc(100vh-3.5rem)] max-w-7xl flex-col p-4">
      <div className="mb-4">
        <h1 className="text-2xl font-bold tracking-tight">AI Tutor</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Ask questions, get explanations, and generate summaries powered by your question bank.
        </p>
      </div>
      <div className="flex-1">
        <AiTutorPanel />
      </div>
    </div>
  )
}
