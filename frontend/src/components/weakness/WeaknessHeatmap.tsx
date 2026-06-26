"use client"

import { useState } from "react"
import { cn } from "@/lib/utils"

interface HeatmapCell {
  system: string
  discipline: string
  accuracy: number | null
  questions_attempted: number
  color: string
}

interface WeaknessHeatmapProps {
  systems: string[]
  disciplines: string[]
  cells: HeatmapCell[]
}

export function WeaknessHeatmap({ systems, disciplines, cells }: WeaknessHeatmapProps) {
  const [selectedCell, setSelectedCell] = useState<HeatmapCell | null>(null)

  const getCell = (system: string, discipline: string) =>
    cells.find((c) => c.system === system && c.discipline === discipline)

  const formatLabel = (s: string) =>
    s.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase())

  return (
    <div className="space-y-3">
      <div className="overflow-x-auto">
        <table className="w-full text-xs">
          <thead>
            <tr>
              <th className="sticky left-0 bg-white px-2 py-1 text-left text-neutral-500">System \ Discipline</th>
              {disciplines.map((d) => (
                <th key={d} className="px-2 py-1 text-right text-neutral-500">
                  {formatLabel(d)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {systems.map((system) => (
              <tr key={system}>
                <td className="sticky left-0 bg-white px-2 py-1 text-sm font-medium text-neutral-700">
                  {formatLabel(system)}
                </td>
                {disciplines.map((discipline) => {
                  const cell = getCell(system, discipline)
                  return (
                    <td
                      key={discipline}
                      className="px-1 py-1"
                    >
                      <button
                        className={cn(
                          "h-8 w-full rounded border text-[10px] font-medium transition-opacity hover:opacity-80",
                          cell?.questions_attempted ? "border-transparent text-white" : "border-neutral-200 text-neutral-400",
                        )}
                        style={{
                          backgroundColor: cell?.color || "#e5e5e5",
                          color: cell?.questions_attempted ? "#fff" : "#a3a3a3",
                        }}
                        onClick={() => setSelectedCell(cell || null)}
                        title={`${formatLabel(system)} / ${formatLabel(discipline)}${cell?.accuracy != null ? `: ${cell.accuracy}%` : ": no data"}`}
                      >
                        {cell?.accuracy != null ? `${cell.accuracy}%` : "—"}
                      </button>
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {selectedCell && selectedCell.questions_attempted > 0 && (
        <div className="rounded-lg border border-neutral-200 bg-neutral-50 p-4 text-sm">
          <p className="font-medium text-neutral-900">
            {formatLabel(selectedCell.system)} — {formatLabel(selectedCell.discipline)}
          </p>
          <p className="mt-1 text-neutral-600">
            Accuracy: <strong>{selectedCell.accuracy}%</strong> ({selectedCell.questions_attempted} questions)
          </p>
        </div>
      )}

      <div className="flex items-center gap-4 text-xs text-neutral-500">
        <span className="flex items-center gap-1">
          <span className="inline-block h-3 w-3 rounded bg-red-500" /> Weak (&lt;40%)
        </span>
        <span className="flex items-center gap-1">
          <span className="inline-block h-3 w-3 rounded bg-orange-500" /> Developing (40-59%)
        </span>
        <span className="flex items-center gap-1">
          <span className="inline-block h-3 w-3 rounded bg-yellow-500" /> Moderate (60-79%)
        </span>
        <span className="flex items-center gap-1">
          <span className="inline-block h-3 w-3 rounded bg-green-500" /> Strong (&ge;80%)
        </span>
        <span className="flex items-center gap-1">
          <span className="inline-block h-3 w-3 rounded border border-neutral-300 bg-neutral-100" /> No data
        </span>
      </div>
    </div>
  )
}
