"use client"

import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"
import { Check } from "lucide-react"

interface Plan {
  tier: string
  label: string
  price_monthly: number
  price_yearly: number
  description: string
  features: string[]
  highlighted: boolean
}

interface PricingCardsProps {
  plans: Plan[]
  onSelect?: (tier: string) => void
  currentTier?: string
}

export default function PricingCards({ plans, onSelect, currentTier }: PricingCardsProps) {
  return (
    <div className="grid gap-6 lg:grid-cols-3 xl:grid-cols-5">
      {plans.map((plan) => {
        const isCurrent = currentTier === plan.tier
        const monthlyDollars = (plan.price_monthly / 100).toFixed(0)
        const yearlyDollars = (plan.price_yearly / 100).toFixed(0)

        return (
          <Card
            key={plan.tier}
            className={cn(
              "relative flex flex-col transition-all",
              plan.highlighted && !isCurrent && "ring-2 ring-blue-500 shadow-md scale-105",
              isCurrent && "ring-2 ring-green-500",
            )}
          >
            {plan.highlighted && !isCurrent && (
              <div className="absolute -top-3 left-1/2 -translate-x-1/2 rounded-full bg-blue-600 px-3 py-1 text-xs font-medium text-white">
                Most Popular
              </div>
            )}
            {isCurrent && (
              <div className="absolute -top-3 left-1/2 -translate-x-1/2 rounded-full bg-green-600 px-3 py-1 text-xs font-medium text-white">
                Current Plan
              </div>
            )}
            <CardHeader>
              <CardTitle className="text-lg">{plan.label}</CardTitle>
              <CardDescription className="text-sm">{plan.description}</CardDescription>
              <div className="mt-2">
                {plan.price_monthly === 0 ? (
                  <span className="text-3xl font-bold">Free</span>
                ) : (
                  <div>
                    <span className="text-3xl font-bold">${monthlyDollars}</span>
                    <span className="ml-1 text-sm text-neutral-500">/mo</span>
                    <div className="mt-1 text-xs text-neutral-400">
                      ${yearlyDollars}/year (save ~{Math.round((1 - plan.price_yearly / (plan.price_monthly * 12)) * 100)}%)
                    </div>
                  </div>
                )}
              </div>
            </CardHeader>
            <CardContent className="flex-1">
              <ul className="space-y-2">
                {plan.features.map((f, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-neutral-600">
                    <Check className="mt-0.5 h-4 w-4 shrink-0 text-green-500" />
                    <span>{f}</span>
                  </li>
                ))}
              </ul>
            </CardContent>
            <CardFooter>
              <Button
                className="w-full"
                variant={isCurrent ? "outline" : plan.highlighted ? "default" : "secondary"}
                disabled={isCurrent}
                onClick={() => onSelect?.(plan.tier)}
              >
                {isCurrent ? "Current Plan" : plan.price_monthly === 0 ? "Get Started" : "Subscribe"}
              </Button>
            </CardFooter>
          </Card>
        )
      })}
    </div>
  )
}
