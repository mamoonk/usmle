"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import { Button } from "@/components/ui/button"
import { subscription as subscriptionApi } from "@/lib/api"
import PricingCards from "@/components/subscription/PricingCards"
import { useRouter } from "next/navigation"

interface Plan {
  tier: string
  label: string
  price_monthly: number
  price_yearly: number
  description: string
  features: string[]
  highlighted: boolean
}

export default function PricingPage() {
  const router = useRouter()
  const [plans, setPlans] = useState<Plan[]>([])

  useEffect(() => {
    subscriptionApi.plans().then(setPlans).catch(() => {})
  }, [])

  function handleSelect(tier: string) {
    if (tier === "free") {
      router.push("/register")
    } else {
      router.push("/login?redirect=/dashboard/subscription")
    }
  }

  return (
    <div className="min-h-screen bg-white">
      <header className="border-b border-neutral-200">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-4">
          <Link href="/" className="text-lg font-bold text-blue-600">
            USMLE Prep
          </Link>
          <div className="flex items-center gap-4">
            <Button variant="ghost" size="sm" asChild>
              <Link href="/login">Sign In</Link>
            </Button>
            <Button size="sm" asChild>
              <Link href="/register">Get Started Free</Link>
            </Button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-12 px-4 py-16">
        <div className="text-center">
          <h1 className="text-4xl font-bold tracking-tight">
            Choose Your Plan
          </h1>
          <p className="mt-3 text-lg text-neutral-500">
            Everything you need to ace the USMLE. Start free, upgrade when you&apos;re ready.
          </p>
        </div>

        <PricingCards plans={plans} onSelect={handleSelect} />

        <div className="rounded-xl border border-neutral-200 bg-neutral-50 p-8 text-center">
          <h2 className="text-xl font-semibold">Need Institutional Access?</h2>
          <p className="mt-2 text-sm text-neutral-500">
            We offer special pricing for medical schools, residency programs, and institutions.
          </p>
          <Button className="mt-4" variant="outline" asChild>
            <Link href="/contact">Contact Sales</Link>
          </Button>
        </div>

        <div className="text-center text-sm text-neutral-400">
          <p>All plans include a 7-day free trial. Cancel anytime.</p>
          <p className="mt-1">Secure payments powered by Stripe.</p>
        </div>
      </main>
    </div>
  )
}
