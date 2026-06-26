"use client"

import { useState, useRef, useEffect, useCallback } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Save, Palette, Undo2 } from "lucide-react"

interface Stroke {
  type: "stroke"
  points: { x: number; y: number }[]
  color: string
  width: number
}

interface MnemonicEditorProps {
  initialTitle?: string
  initialContent?: string
  initialSystem?: string
  initialDrawing?: Record<string, unknown> | null
  onSave: (data: {
    title: string
    content: string
    system: string
    drawing_data: Record<string, unknown> | null
  }) => void
}

const SYSTEMS = [
  "cardiology",
  "pulmonology",
  "gastroenterology",
  "nephrology",
  "endocrinology",
  "neurology",
  "psychiatry",
  "musculoskeletal",
  "reproductive",
  "hematology_oncology",
  "infectious_disease",
  "dermatology",
  "immunology_allergy",
  "multisystem",
]

const COLORS = ["#000000", "#2563eb", "#16a34a", "#dc2626", "#d97706", "#9333ea", "#ec4899"]

export default function MnemonicEditor({
  initialTitle = "",
  initialContent = "",
  initialSystem = "cardiology",
  initialDrawing = null,
  onSave,
}: MnemonicEditorProps) {
  const [title, setTitle] = useState(initialTitle)
  const [content, setContent] = useState(initialContent)
  const [system, setSystem] = useState(initialSystem)
  const [color, setColor] = useState(COLORS[0])
  const [isDrawing, setIsDrawing] = useState(false)
  const [strokes, setStrokes] = useState<Stroke[]>([])
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const currentStroke = useRef<Stroke | null>(null)

  const redraw = useCallback(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext("2d")
    if (!ctx) return
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    for (const stroke of strokes) {
      if (stroke.points.length < 2) continue
      ctx.beginPath()
      ctx.strokeStyle = stroke.color
      ctx.lineWidth = stroke.width
      ctx.lineCap = "round"
      ctx.lineJoin = "round"
      ctx.moveTo(stroke.points[0].x, stroke.points[0].y)
      for (let i = 1; i < stroke.points.length; i++) {
        ctx.lineTo(stroke.points[i].x, stroke.points[i].y)
      }
      ctx.stroke()
    }
  }, [strokes])

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const rect = canvas.getBoundingClientRect()
    canvas.width = rect.width
    canvas.height = rect.height
    redraw()
  }, [redraw])

  useEffect(() => {
    if (initialDrawing?.paths) {
      setStrokes(initialDrawing.paths as Stroke[])
    }
  }, [initialDrawing])

  const getPos = (e: React.MouseEvent | React.TouchEvent) => {
    const canvas = canvasRef.current!
    const rect = canvas.getBoundingClientRect()
    if ("touches" in e) {
      const t = e.touches[0]
      return { x: t.clientX - rect.left, y: t.clientY - rect.top }
    }
    return { x: e.clientX - rect.left, y: e.clientY - rect.top }
  }

  const handlePointerDown = (e: React.MouseEvent | React.TouchEvent) => {
    e.preventDefault()
    const pos = getPos(e)
    const stroke: Stroke = { type: "stroke", points: [pos], color, width: 3 }
    currentStroke.current = stroke
    setIsDrawing(true)
  }

  const handlePointerMove = (e: React.MouseEvent | React.TouchEvent) => {
    if (!isDrawing || !currentStroke.current) return
    e.preventDefault()
    const pos = getPos(e)
    currentStroke.current.points.push(pos)
    const canvas = canvasRef.current!
    const ctx = canvas.getContext("2d")!
    const s = currentStroke.current
    const prev = s.points[s.points.length - 2]
    ctx.beginPath()
    ctx.strokeStyle = s.color
    ctx.lineWidth = s.width
    ctx.lineCap = "round"
    ctx.lineJoin = "round"
    ctx.moveTo(prev.x, prev.y)
    ctx.lineTo(pos.x, pos.y)
    ctx.stroke()
  }

  const handlePointerUp = () => {
    if (currentStroke.current) {
      setStrokes((prev) => [...prev, currentStroke.current!])
      currentStroke.current = null
    }
    setIsDrawing(false)
  }

  const handleUndo = () => {
    setStrokes((prev) => {
      const next = prev.slice(0, -1)
      return next
    })
    setTimeout(redraw, 0)
  }

  const handleClear = () => {
    setStrokes([])
    const canvas = canvasRef.current
    if (canvas) {
      const ctx = canvas.getContext("2d")
      if (ctx) ctx.clearRect(0, 0, canvas.width, canvas.height)
    }
  }

  const handleSave = () => {
    onSave({
      title,
      content,
      system,
      drawing_data: strokes.length > 0 ? { paths: strokes } : null,
    })
  }

  return (
    <div className="space-y-4">
      <div className="space-y-1">
        <label className="text-sm font-medium text-neutral-700">Title</label>
        <Input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Mnemonic title" />
      </div>

      <div className="space-y-1">
        <label className="text-sm font-medium text-neutral-700">System</label>
        <select
          value={system}
          onChange={(e) => setSystem(e.target.value)}
          className="flex h-10 w-full rounded-md border border-neutral-200 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          {SYSTEMS.map((s) => (
            <option key={s} value={s}>
              {s.replace(/_/g, " ")}
            </option>
          ))}
        </select>
      </div>

      <div className="space-y-1">
        <label className="text-sm font-medium text-neutral-700">Content</label>
        <textarea
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Write your mnemonic..."
          className="flex min-h-[100px] w-full rounded-md border border-neutral-200 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
      </div>

      <div className="space-y-1">
        <label className="text-sm font-medium text-neutral-700">Sketch (optional)</label>
        <div className="flex items-center gap-2">
          <Palette className="h-4 w-4 text-neutral-400" />
          {COLORS.map((c) => (
            <button
              key={c}
              onClick={() => setColor(c)}
              className={`h-6 w-6 rounded-full border-2 ${color === c ? "border-neutral-900" : "border-transparent"}`}
              style={{ backgroundColor: c }}
            />
          ))}
          <Button variant="ghost" size="sm" onClick={handleUndo}>
            <Undo2 className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="sm" onClick={handleClear}>
            Clear
          </Button>
        </div>
        <canvas
          ref={canvasRef}
          className="w-full rounded-md border border-neutral-200 bg-white"
          style={{ height: 200, touchAction: "none" }}
          onMouseDown={handlePointerDown}
          onMouseMove={handlePointerMove}
          onMouseUp={handlePointerUp}
          onMouseLeave={handlePointerUp}
          onTouchStart={handlePointerDown}
          onTouchMove={handlePointerMove}
          onTouchEnd={handlePointerUp}
        />
      </div>

      <Button onClick={handleSave} className="w-full gap-2">
        <Save className="h-4 w-4" /> Save Mnemonic
      </Button>
    </div>
  )
}
