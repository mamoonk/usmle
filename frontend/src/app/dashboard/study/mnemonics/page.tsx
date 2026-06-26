"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import { useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Plus, ArrowLeft } from "lucide-react"
import { study } from "@/lib/api"
import MnemonicCard from "@/components/mnemonics/MnemonicCard"

interface Mnemonic {
  id: string
  title: string
  content: string
  system: string
  drawing_data: Record<string, unknown> | null
  created_at: string
  updated_at: string
}

export default function MnemonicsPage() {
  const router = useRouter()
  const [mnemonics, setMnemonics] = useState<Mnemonic[]>([])

  useEffect(() => {
    study.mnemonics.list().then(setMnemonics).catch(() => {})
  }, [])

  const handleDelete = async (id: string) => {
    try {
      await study.mnemonics.delete(id)
      setMnemonics((prev) => prev.filter((m) => m.id !== id))
    } catch {}
  }

  return (
    <div className="mx-auto max-w-4xl space-y-8 p-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Button variant="ghost" size="icon" asChild>
            <Link href="/dashboard/study">
              <ArrowLeft className="h-5 w-5" />
            </Link>
          </Button>
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Mnemonics Library</h1>
            <p className="text-sm text-neutral-500">{mnemonics.length} saved mnemonics</p>
          </div>
        </div>
        <Button asChild>
          <Link href="/dashboard/study/mnemonics/new">
            <Plus className="mr-2 h-4 w-4" /> New Mnemonic
          </Link>
        </Button>
      </div>

      {mnemonics.length === 0 ? (
        <div className="rounded-lg border border-dashed border-neutral-200 p-12 text-center">
          <p className="text-neutral-400">No mnemonics yet. Create your first one!</p>
          <Button className="mt-4" asChild>
            <Link href="/dashboard/study/mnemonics/new">Create Mnemonic</Link>
          </Button>
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2">
          {mnemonics.map((m) => (
            <MnemonicCard
              key={m.id}
              id={m.id}
              title={m.title}
              content={m.content}
              system={m.system}
              drawing_data={m.drawing_data}
              onEdit={(id) => router.push(`/dashboard/study/mnemonics/${id}`)}
              onDelete={handleDelete}
            />
          ))}
        </div>
      )}
    </div>
  )
}
