"use client"

import { useState, useRef, useEffect, useCallback } from "react"
import { Button } from "@/components/ui/button"
import { Pencil, Eraser, Type, Square, Circle, Minus, ArrowRight, Trash2, Undo2, Redo2, ImageDown } from "lucide-react"

type Tool = "pen" | "eraser" | "text" | "rect" | "circle" | "line" | "arrow"

interface Point {
  x: number
  y: number
}

interface DrawAction {
  type: "stroke"
  tool: Tool
  points: Point[]
  color: string
  width: number
}

interface TextAction {
  type: "text"
  text: string
  position: Point
  color: string
  fontSize: number
}

type CanvasAction = DrawAction | TextAction

const COLORS = ["#000000", "#2563eb", "#16a34a", "#dc2626", "#d97706", "#9333ea", "#ec4899", "#0891b2"]
const LINE_WIDTHS = [1, 2, 4, 6, 8]

export default function PathwaySketchCanvas() {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const [tool, setTool] = useState<Tool>("pen")
  const [color, setColor] = useState(COLORS[0])
  const [lineWidth, setLineWidth] = useState(2)
  const [actions, setActions] = useState<CanvasAction[]>([])
  const [redoStack, setRedoStack] = useState<CanvasAction[]>([])
  const [isDrawing, setIsDrawing] = useState(false)
  const currentAction = useRef<DrawAction | null>(null)
  const isProcessing = useRef(false)

  const redraw = useCallback(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext("2d")
    if (!ctx) return
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    for (const action of actions) {
      if (action.type === "stroke") {
        if (action.points.length < 2) continue
        ctx.beginPath()
        ctx.strokeStyle = action.tool === "eraser" ? "#ffffff" : action.color
        ctx.lineWidth = action.width
        ctx.lineCap = "round"
        ctx.lineJoin = "round"
        ctx.moveTo(action.points[0].x, action.points[0].y)
        for (let i = 1; i < action.points.length; i++) {
          ctx.lineTo(action.points[i].x, action.points[i].y)
        }
        ctx.stroke()
      } else if (action.type === "text") {
        ctx.font = `${action.fontSize}px sans-serif`
        ctx.fillStyle = action.color
        ctx.fillText(action.text, action.position.x, action.position.y)
      }
    }
  }, [actions])

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const resize = () => {
      canvas.width = canvas.clientWidth
      canvas.height = canvas.clientHeight
      redraw()
    }
    resize()
    window.addEventListener("resize", resize)
    return () => window.removeEventListener("resize", resize)
  }, [redraw])

  useEffect(() => { redraw() }, [redraw])

  const getPos = (e: React.MouseEvent | React.TouchEvent): Point => {
    const canvas = canvasRef.current!
    const rect = canvas.getBoundingClientRect()
    if ("touches" in e) {
      return { x: e.touches[0].clientX - rect.left, y: e.touches[0].clientY - rect.top }
    }
    return { x: e.clientX - rect.left, y: e.clientY - rect.top }
  }

  const handlePointerDown = (e: React.MouseEvent | React.TouchEvent) => {
    e.preventDefault()
    if (isProcessing.current) return
    isProcessing.current = true
    const pos = getPos(e)
    setRedoStack([])

    if (tool === "text") {
      const text = prompt("Enter text:") || ""
      if (text) {
        setActions((prev) => [
          ...prev,
          { type: "text", text, position: pos, color, fontSize: 16 + lineWidth * 2 },
        ])
      }
      isProcessing.current = false
      return
    }

    const action: DrawAction = {
      type: "stroke",
      tool,
      points: [pos],
      color: tool === "eraser" ? "#ffffff" : color,
      width: tool === "eraser" ? lineWidth * 4 : lineWidth,
    }
    currentAction.current = action
    setIsDrawing(true)
    isProcessing.current = false
  }

  const handlePointerMove = (e: React.MouseEvent | React.TouchEvent) => {
    if (!isDrawing || !currentAction.current) return
    e.preventDefault()
    const pos = getPos(e)
    currentAction.current.points.push(pos)
    const canvas = canvasRef.current!
    const ctx = canvas.getContext("2d")!
    const a = currentAction.current
    const prev = a.points[a.points.length - 2]
    ctx.beginPath()
    ctx.strokeStyle = a.color
    ctx.lineWidth = a.width
    ctx.lineCap = "round"
    ctx.lineJoin = "round"
    ctx.moveTo(prev.x, prev.y)
    ctx.lineTo(pos.x, pos.y)
    ctx.stroke()
  }

  const handlePointerUp = () => {
    if (currentAction.current) {
      setActions((prev) => [...prev, currentAction.current!])
      currentAction.current = null
    }
    setIsDrawing(false)
  }

  const handleUndo = () => {
    if (actions.length === 0) return
    const last = actions[actions.length - 1]
    setActions((prev) => prev.slice(0, -1))
    setRedoStack((prev) => [...prev, last])
  }

  const handleRedo = () => {
    if (redoStack.length === 0) return
    const last = redoStack[redoStack.length - 1]
    setRedoStack((prev) => prev.slice(0, -1))
    setActions((prev) => [...prev, last])
  }

  const handleClear = () => {
    setActions([])
    setRedoStack([])
    const canvas = canvasRef.current
    if (canvas) {
      const ctx = canvas.getContext("2d")
      if (ctx) ctx.clearRect(0, 0, canvas.width, canvas.height)
    }
  }

  const handleSaveImage = () => {
    const canvas = canvasRef.current
    if (!canvas) return
    const link = document.createElement("a")
    link.download = "pathway-sketch.png"
    link.href = canvas.toDataURL("image/png")
    link.click()
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap items-center gap-2 rounded-lg border border-neutral-200 bg-white p-2">
        <ToolButton active={tool === "pen"} onClick={() => setTool("pen")} title="Pen">
          <Pencil className="h-4 w-4" />
        </ToolButton>
        <ToolButton active={tool === "eraser"} onClick={() => setTool("eraser")} title="Eraser">
          <Eraser className="h-4 w-4" />
        </ToolButton>
        <ToolButton active={tool === "text"} onClick={() => setTool("text")} title="Text">
          <Type className="h-4 w-4" />
        </ToolButton>
        <ToolButton active={tool === "rect"} onClick={() => setTool("rect")} title="Rectangle (use Pen)">
          <Square className="h-4 w-4" />
        </ToolButton>
        <ToolButton active={tool === "circle"} onClick={() => setTool("circle")} title="Circle (use Pen)">
          <Circle className="h-4 w-4" />
        </ToolButton>
        <ToolButton active={tool === "line"} onClick={() => setTool("line")} title="Line (use Pen)">
          <Minus className="h-4 w-4" />
        </ToolButton>
        <ToolButton active={tool === "arrow"} onClick={() => setTool("arrow")} title="Arrow (use Pen)">
          <ArrowRight className="h-4 w-4" />
        </ToolButton>

        <div className="mx-2 h-6 w-px bg-neutral-200" />

        {COLORS.map((c) => (
          <button
            key={c}
            onClick={() => setColor(c)}
            className={`h-5 w-5 rounded-full border-2 ${color === c ? "border-neutral-900" : "border-transparent"}`}
            style={{ backgroundColor: c }}
            title={c}
          />
        ))}

        <div className="mx-2 h-6 w-px bg-neutral-200" />

        {LINE_WIDTHS.map((w) => (
          <button
            key={w}
            onClick={() => setLineWidth(w)}
            className={`flex items-center justify-center rounded px-2 py-1 text-xs ${lineWidth === w ? "bg-neutral-100 font-medium" : "text-neutral-500"}`}
          >
            <span className="inline-block rounded-full bg-neutral-700" style={{ width: w + 4, height: w + 4 }} />
          </button>
        ))}

        <div className="ml-auto flex items-center gap-1">
          <Button variant="ghost" size="sm" onClick={handleUndo} disabled={actions.length === 0}>
            <Undo2 className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="sm" onClick={handleRedo} disabled={redoStack.length === 0}>
            <Redo2 className="h-4 w-4" />
          </Button>
          <Button variant="ghost" size="sm" onClick={handleClear} className="text-red-600">
            <Trash2 className="h-4 w-4" />
          </Button>
          <Button variant="outline" size="sm" onClick={handleSaveImage} className="gap-1">
            <ImageDown className="h-4 w-4" /> Save PNG
          </Button>
        </div>
      </div>

      <canvas
        ref={canvasRef}
        className="w-full rounded-lg border border-neutral-200 bg-white"
        style={{ height: "60vh", minHeight: 400, touchAction: "none" }}
        onMouseDown={handlePointerDown}
        onMouseMove={handlePointerMove}
        onMouseUp={handlePointerUp}
        onMouseLeave={handlePointerUp}
        onTouchStart={handlePointerDown}
        onTouchMove={handlePointerMove}
        onTouchEnd={handlePointerUp}
      />
    </div>
  )
}

function ToolButton({
  active,
  onClick,
  title,
  children,
}: {
  active: boolean
  onClick: () => void
  title: string
  children: React.ReactNode
}) {
  return (
    <button
      onClick={onClick}
      title={title}
      className={`rounded-md p-1.5 ${active ? "bg-blue-100 text-blue-700" : "text-neutral-600 hover:bg-neutral-100"}`}
    >
      {children}
    </button>
  )
}
