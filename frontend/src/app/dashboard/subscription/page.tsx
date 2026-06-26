"use client"

import { useEffect, useState } from "react"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { subscription } from "@/lib/api"
import CurrentPlan from "@/components/subscription/CurrentPlan"
import PricingCards from "@/components/subscription/PricingCards"
import { CreditCard, Loader2 } from "lucide-react"

interface SubscriptionData {
  id: string
  tier: string
  is_active: boolean
  current_period_start: string | null
  current_period_end: string | null
  canceled_at: string | null
  created_at: string
}

interface Plan {
  tier: string
  label: string
  price_monthly: number
  price_yearly: number
  description: string
  features: string[]
  highlighted: boolean
}

export default function SubscriptionPage() {
  const [subData, setSubData] = useState<SubscriptionData | null>(null)
  const [plans, setPlans] = useState<Plan[]>([])
  const [loading, setLoading] = useState(true)
  const [changing, setChanging] = useState(false)

  useEffect(() => {
    Promise.all([
      subscription.my(),
      subscription.plans(),
    ])
      .then(([sub, p]) => {
        setSubData(sub as SubscriptionData)
        setPlans(p as Plan[])
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  async function handleSelectPlan(tier: string) {
    if (tier === "free" || tier === "institutional") return
    setChanging(true)
    try {
      const result = await subscription.create(tier)
      setSubData(result as SubscriptionData)
    } catch {
      // ignore
    } finally {
      setChanging(false)
    }
  }

  async function handleCancel() {
    setChanging(true)
    try {
      await subscription.cancel()
      setSubData((prev) => prev ? { ...prev, tier: "free", is_active: false, canceled_at: new Date().toISOString() } : null)
    } catch {
      // ignore
    } finally {
      setChanging(false)
    }
  }

  if (loading) {
    return (
      <div className="mx-auto flex max-w-7xl items-center justify-center py-24">
        <Loader2 className="h-6 w-6 animate-spin text-neutral-400" />
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-7xl space-y-8 p-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Subscription & Billing</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Manage your plan and payment details.
        </p>
      </div>

      <CurrentPlan
        subscription={subData}
        onCancel={handleCancel}
        onManage={() => {}}
      />

      <Card>
        <CardHeader>
          <CardTitle className="text-lg flex items-center gap-2">
            <CreditCard className="h-5 w-5 text-blue-500" />
            Available Plans
          </CardTitle>
          <CardDescription>
            Choose the plan that fits your study needs.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <PricingCards
            plans={plans.filter((p) => p.tier !== "free")}
            onSelect={changing ? undefined : handleSelectPlan}
            currentTier={subData?.tier}
          />
        </CardContent>
      </Card>

      {changing && (
        <div className="flex items-center justify-center gap-2 text-sm text-neutral-500">
          <Loader2 className="h-4 w-4 animate-spin" />
          Processing...
        </div>
      )}
    </div>
  )
}
