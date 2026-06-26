"use client"

import { Sun, Moon } from "lucide-react"

interface ContrastAdjustmentProps {
  brightness: number
  contrast: number
  onBrightnessChange: (v: number) => void
  onContrastChange: (v: number) => void
}

export default function ContrastAdjustment({
  brightness,
  contrast,
  onBrightnessChange,
  onContrastChange,
}: ContrastAdjustmentProps) {
  return (
    <div className="space-y-3">
      <div className="space-y-1">
        <div className="flex items-center justify-between text-xs text-neutral-500">
          <span className="flex items-center gap-1">
            <Sun className="h-3 w-3" /> Brightness
          </span>
          <span>{brightness}%</span>
        </div>
        <input
          type="range"
          min="0"
          max="200"
          step="1"
          value={brightness}
          onChange={(e) => onBrightnessChange(Number(e.target.value))}
          className="h-1.5 w-full cursor-pointer appearance-none rounded-full bg-neutral-200 accent-blue-600 [&::-webkit-slider-thumb]:h-4 [&::-webkit-slider-thumb]:w-4 [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-blue-600"
        />
      </div>
      <div className="space-y-1">
        <div className="flex items-center justify-between text-xs text-neutral-500">
          <span className="flex items-center gap-1">
            <Moon className="h-3 w-3" /> Contrast
          </span>
          <span>{contrast}%</span>
        </div>
        <input
          type="range"
          min="0"
          max="200"
          step="1"
          value={contrast}
          onChange={(e) => onContrastChange(Number(e.target.value))}
          className="h-1.5 w-full cursor-pointer appearance-none rounded-full bg-neutral-200 accent-blue-600 [&::-webkit-slider-thumb]:h-4 [&::-webkit-slider-thumb]:w-4 [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-blue-600"
        />
      </div>
    </div>
  )
}
