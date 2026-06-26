"use client"

import { useState } from "react"
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { RotateCw, CheckCircle2, XCircle, MinusCircle, Star } from "lucide-react"

interface ReviewCardProps {
  front: string
  back: string
  onRate: (rating: 1 | 2 | 3 | 4) => void
  cardNumber: number
  totalCards: number
}

export function ReviewCard({ front, back, onRate, cardNumber, totalCards }: ReviewCardProps) {
  const [flipped, setFlipped] = useState(false)

  return (
    <div className="flex flex-col items-center gap-6">
      <div className="text-sm text-neutral-500">
        Card {cardNumber} of {totalCards}
      </div>

      <div
        className={cn(
          "relative w-full max-w-2xl min-h-[300px] cursor-pointer perspective-1000",
        )}
        onClick={() => !flipped && setFlipped(true)}
      >
        <div
          className={cn(
            "relative w-full min-h-[300px] transition-transform duration-500 preserve-3d",
            flipped && "rotate-y-180",
          )}
        >
          <div className="absolute inset-0 flex flex-col items-center justify-center rounded-xl border-2 border-neutral-200 bg-white p-8 backface-hidden">
            <p className="text-center text-lg leading-relaxed text-neutral-900">{front}</p>
            {!flipped && (
              <div className="mt-6 flex items-center gap-2 text-sm text-neutral-400">
                <RotateCw className="h-4 w-4" />
                Click to reveal answer
              </div>
            )}
          </div>

          <div className="absolute inset-0 flex flex-col items-center justify-center rounded-xl border-2 border-blue-200 bg-blue-50 p-8 backface-hidden rotate-y-180">
            <p className="text-center text-lg leading-relaxed text-neutral-900">{back}</p>
          </div>
        </div>
      </div>

      {flipped && (
        <div className="flex flex-wrap items-center justify-center gap-3">
          <Button
            variant="outline"
            size="lg"
            className="border-red-200 text-red-600 hover:bg-red-50 hover:text-red-700"
            onClick={() => onRate(1)}
          >
            <XCircle className="mr-1 h-4 w-4" />
            Again
          </Button>
          <Button
            variant="outline"
            size="lg"
            className="border-orange-200 text-orange-600 hover:bg-orange-50 hover:text-orange-700"
            onClick={() => onRate(2)}
          >
            <MinusCircle className="mr-1 h-4 w-4" />
            Hard
          </Button>
          <Button
            variant="outline"
            size="lg"
            className="border-green-200 text-green-600 hover:bg-green-50 hover:text-green-700"
            onClick={() => onRate(3)}
          >
            <CheckCircle2 className="mr-1 h-4 w-4" />
            Good
          </Button>
          <Button
            variant="outline"
            size="lg"
            className="border-blue-200 text-blue-600 hover:bg-blue-50 hover:text-blue-700"
            onClick={() => onRate(4)}
          >
            <Star className="mr-1 h-4 w-4" />
            Easy
          </Button>
        </div>
      )}
    </div>
  )
}
