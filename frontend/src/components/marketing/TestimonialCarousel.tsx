"use client"

import { useState } from "react"
import { ChevronLeft, ChevronRight, Star } from "lucide-react"

const testimonials = [
  {
    name: "Sarah K.",
    school: "Johns Hopkins SOM",
    text: "The adaptive engine is incredible. It pinpointed my weaknesses in renal physiology within the first week and served me targeted questions until I mastered it.",
    rating: 5,
  },
  {
    name: "Michael T.",
    school: "UCSF School of Medicine",
    text: "I tried UWorld and Amboss, but the integrated SRS here is a game-changer. My Anki cards are now directly tied to the questions I miss. Scored 260+ on Step 1.",
    rating: 5,
  },
  {
    name: "Priya R.",
    school: "Harvard Medical School",
    text: "The AI tutor saved me hours of Googling. It explains exactly why I got something wrong and gives me mnemonics I actually remember. Highly recommend.",
    rating: 5,
  },
  {
    name: "David L.",
    school: "Stanford Medicine",
    text: "Best predictor tool on the market. The confidence interval tracking kept me sane during dedicated prep. Matched my actual score within 3 points.",
    rating: 5,
  },
  {
    name: "Aisha M.",
    school: "Columbia Vagelos College",
    text: "The CCS simulations are unreal. After practicing 30 cases, I felt completely ready for the real thing. Passed Step 3 with flying colors.",
    rating: 5,
  },
]

export default function TestimonialCarousel() {
  const [current, setCurrent] = useState(0)

  function prev() {
    setCurrent((c) => (c === 0 ? testimonials.length - 1 : c - 1))
  }

  function next() {
    setCurrent((c) => (c === testimonials.length - 1 ? 0 : c + 1))
  }

  const t = testimonials[current]

  return (
    <div className="relative mx-auto max-w-2xl px-10">
      <div className="text-center">
        <div className="flex justify-center gap-1">
          {Array.from({ length: t.rating }).map((_, i) => (
            <Star key={i} className="h-5 w-5 fill-yellow-400 text-yellow-400" />
          ))}
        </div>
        <blockquote className="mt-6 text-lg leading-relaxed text-neutral-700">
          &ldquo;{t.text}&rdquo;
        </blockquote>
        <div className="mt-6">
          <p className="font-semibold text-neutral-900">{t.name}</p>
          <p className="text-sm text-neutral-400">{t.school}</p>
        </div>
      </div>

      <button
        onClick={prev}
        className="absolute left-0 top-1/2 -translate-y-1/2 rounded-full p-2 text-neutral-400 hover:bg-neutral-100 hover:text-neutral-600"
        aria-label="Previous testimonial"
      >
        <ChevronLeft className="h-6 w-6" />
      </button>
      <button
        onClick={next}
        className="absolute right-0 top-1/2 -translate-y-1/2 rounded-full p-2 text-neutral-400 hover:bg-neutral-100 hover:text-neutral-600"
        aria-label="Next testimonial"
      >
        <ChevronRight className="h-6 w-6" />
      </button>

      <div className="mt-6 flex justify-center gap-2">
        {testimonials.map((_, i) => (
          <button
            key={i}
            onClick={() => setCurrent(i)}
            className={`h-2 w-2 rounded-full transition-colors ${i === current ? "bg-blue-600" : "bg-neutral-300"}`}
            aria-label={`Go to testimonial ${i + 1}`}
          />
        ))}
      </div>
    </div>
  )
}
