"use client"

import { Suspense } from "react"
import { useRouter, useSearchParams } from "next/navigation"
import Link from "next/link"
import { ArrowLeft } from "lucide-react"
import { Button } from "@/components/ui/button"
import MnemonicEditor from "@/components/mnemonics/MnemonicEditor"
import PathwaySketchCanvas from "@/components/mnemonics/PathwaySketchCanvas"
import { study } from "@/lib/api"

function NewMnemonicForm() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const isSketch = searchParams.get("sketch") === "true"

  const handleSave = async (data: {
    title: string
    content: string
    system: string
    drawing_data: Record<string, unknown> | null
  }) => {
    try {
      const result = await study.mnemonics.create(data)
      router.push(`/dashboard/study/mnemonics/${result.id}`)
    } catch {
      alert("Failed to save mnemonic")
    }
  }

  return (
    <>
      {isSketch ? (
        <div className="space-y-4">
          <h2 className="text-lg font-semibold">Pathway Sketch</h2>
          <PathwaySketchCanvas />
          <Button variant="outline" onClick={() => router.push("/dashboard/study/mnemonics/new")}>
            Add details & save
          </Button>
        </div>
      ) : (
        <MnemonicEditor onSave={handleSave} />
      )}
    </>
  )
}

export default function NewMnemonicPage() {
  return (
    <div className="mx-auto max-w-2xl space-y-6 p-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" size="icon" asChild>
          <Link href="/dashboard/study/mnemonics">
            <ArrowLeft className="h-5 w-5" />
          </Link>
        </Button>
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Create Mnemonic</h1>
          <p className="text-sm text-neutral-500">Save a visual memory aid</p>
        </div>
      </div>

      <Suspense fallback={<p className="text-sm text-neutral-400">Loading...</p>}>
        <NewMnemonicForm />
      </Suspense>
    </div>
  )
}
