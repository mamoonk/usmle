"use client"

import { useState } from "react"
import { ImageOff } from "lucide-react"
import ContrastAdjustment from "./ContrastAdjustment"

interface ImageWithContrastProps {
  src: string
  alt: string
  className?: string
}

export default function ImageWithContrast({ src, alt, className = "" }: ImageWithContrastProps) {
  const [brightness, setBrightness] = useState(100)
  const [contrast, setContrast] = useState(100)
  const [showControls, setShowControls] = useState(false)
  const [error, setError] = useState(false)

  return (
    <div className={`relative ${className}`}>
      <div className="group relative overflow-hidden rounded-lg border border-neutral-200">
        {error ? (
          <div className="flex h-48 items-center justify-center bg-neutral-100 text-neutral-400">
            <ImageOff className="h-8 w-8" />
          </div>
        ) : (
          <img
            src={src}
            alt={alt}
            style={{
              filter: `brightness(${brightness}%) contrast(${contrast}%)`,
            }}
            className="w-full object-contain transition-all"
            onError={() => setError(true)}
          />
        )}
        <button
          onClick={() => setShowControls(!showControls)}
          className="absolute bottom-2 right-2 rounded-md bg-white/90 px-2 py-1 text-xs font-medium text-neutral-700 opacity-0 shadow-sm ring-1 ring-neutral-200 transition-opacity hover:bg-white group-hover:opacity-100"
        >
          Adjust Image
        </button>
      </div>
      {showControls && (
        <div className="mt-2 rounded-lg border border-neutral-200 bg-white p-3 shadow-sm">
          <ContrastAdjustment
            brightness={brightness}
            contrast={contrast}
            onBrightnessChange={setBrightness}
            onContrastChange={setContrast}
          />
          <button
            onClick={() => {
              setBrightness(100)
              setContrast(100)
            }}
            className="mt-2 w-full rounded-md bg-neutral-100 py-1 text-xs text-neutral-500 hover:bg-neutral-200"
          >
            Reset
          </button>
        </div>
      )}
    </div>
  )
}
