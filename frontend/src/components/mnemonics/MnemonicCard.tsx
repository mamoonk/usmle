"use client"

import { useEffect, useRef } from "react"
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Pencil, Trash2 } from "lucide-react"

interface MnemonicCardProps {
  id: string
  title: string
  content: string
  system: string
  drawing_data: Record<string, unknown> | null
  onEdit: (id: string) => void
  onDelete: (id: string) => void
}

export default function MnemonicCard({
  id,
  title,
  content,
  system,
  drawing_data,
  onEdit,
  onDelete,
}: MnemonicCardProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    if (drawing_data?.paths && canvasRef.current) {
      const canvas = canvasRef.current
      const ctx = canvas.getContext("2d")
      if (!ctx) return
      ctx.clearRect(0, 0, canvas.width, canvas.height)
      const paths = drawing_data.paths as Record<string, unknown>[]
      for (const path of paths) {
        if (path.type === "stroke" && Array.isArray(path.points) && path.points.length > 1) {
          ctx.beginPath()
          ctx.strokeStyle = (path.color as string) || "#000"
          ctx.lineWidth = (path.width as number) || 2
          ctx.lineCap = "round"
          ctx.lineJoin = "round"
          const pts = path.points as { x: number; y: number }[]
          ctx.moveTo(pts[0].x, pts[0].y)
          for (let i = 1; i < pts.length; i++) {
            ctx.lineTo(pts[i].x, pts[i].y)
          }
          ctx.stroke()
        }
      }
    }
  }, [drawing_data])

  return (
    <Card className="overflow-hidden">
      <CardHeader className="pb-3">
        <div className="flex items-start justify-between">
          <div className="space-y-1">
            <CardTitle className="text-base">{title}</CardTitle>
            <CardDescription>
              <span className="inline-block rounded-full bg-blue-50 px-2 py-0.5 text-xs font-medium text-blue-700">
                {system}
              </span>
            </CardDescription>
          </div>
        </div>
      </CardHeader>
      <CardContent className="pb-3">
        <p className="whitespace-pre-wrap text-sm text-neutral-700">{content}</p>
        {Boolean(drawing_data?.paths) && (
          <div className="mt-3 rounded-md border border-neutral-100 bg-neutral-50 p-2">
            <canvas ref={canvasRef} width={200} height={100} className="h-24 w-full rounded" />
          </div>
        )}
      </CardContent>
      <CardFooter className="gap-2 border-t border-neutral-100 pt-3">
        <Button variant="ghost" size="sm" onClick={() => onEdit(id)}>
          <Pencil className="mr-1 h-4 w-4" /> Edit
        </Button>
        <Button variant="ghost" size="sm" className="text-red-600 hover:text-red-700" onClick={() => onDelete(id)}>
          <Trash2 className="mr-1 h-4 w-4" /> Delete
        </Button>
      </CardFooter>
    </Card>
  )
}
