"use client"

import { useEffect, useState } from "react"
import { useParams, useRouter } from "next/navigation"
import Link from "next/link"
import { ArrowLeft } from "lucide-react"
import { Button } from "@/components/ui/button"
import MnemonicEditor from "@/components/mnemonics/MnemonicEditor"
import { study } from "@/lib/api"

interface Mnemonic {
  id: string
  title: string
  content: string
  system: string
  drawing_data: Record<string, unknown> | null
}

export default function EditMnemonicPage() {
  const params = useParams()
  const router = useRouter()
  const [mnemonic, setMnemonic] = useState<Mnemonic | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const id = params.id as string
    study.mnemonics.list().then((all) => {
      const found = all.find((m: any) => m.id === id)
      if (found) setMnemonic(found)
      setLoading(false)
    }).catch(() => setLoading(false))
  }, [params.id])

  const handleSave = async (data: {
    title: string
    content: string
    system: string
    drawing_data: Record<string, unknown> | null
  }) => {
    try {
      await study.mnemonics.update(params.id as string, data)
      router.push("/dashboard/study/mnemonics")
    } catch {
      alert("Failed to update mnemonic")
    }
  }

  if (loading) {
    return (
      <div className="mx-auto max-w-2xl p-6">
        <p className="text-neutral-400">Loading...</p>
      </div>
    )
  }

  if (!mnemonic) {
    return (
      <div className="mx-auto max-w-2xl space-y-6 p-6">
        <Button variant="ghost" size="icon" asChild>
          <Link href="/dashboard/study/mnemonics">
            <ArrowLeft className="h-5 w-5" />
          </Link>
        </Button>
        <p className="text-neutral-400">Mnemonic not found.</p>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6 p-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="icon" asChild>
          <Link href="/dashboard/study/mnemonics">
            <ArrowLeft className="h-5 w-5" />
          </Link>
        </Button>
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Edit Mnemonic</h1>
          <p className="text-sm text-neutral-500">{mnemonic.title}</p>
        </div>
      </div>

      <MnemonicEditor
        initialTitle={mnemonic.title}
        initialContent={mnemonic.content}
        initialSystem={mnemonic.system}
        initialDrawing={mnemonic.drawing_data}
        onSave={handleSave}
      />
    </div>
  )
}
