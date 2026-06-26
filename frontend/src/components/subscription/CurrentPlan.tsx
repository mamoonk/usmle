"use client"

import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { BadgeCheck, CreditCard, Calendar, Ban } from "lucide-react"

interface SubscriptionData {
  id: string
  tier: string
  is_active: boolean
  current_period_start: string | null
  current_period_end: string | null
  canceled_at: string | null
}

interface CurrentPlanProps {
  subscription: SubscriptionData | null
  onCancel?: () => void
  onManage?: () => void
}

const tierLabels: Record<string, string> = {
  free: "Free",
  step_1: "Step 1 Pass",
  step_2_ck: "Step 2 CK Pass",
  ultimate: "Ultimate",
  institutional: "Institutional",
}

const tierColors: Record<string, string> = {
  free: "bg-neutral-100 text-neutral-700",
  step_1: "bg-blue-100 text-blue-700",
  step_2_ck: "bg-purple-100 text-purple-700",
  ultimate: "bg-amber-100 text-amber-700",
  institutional: "bg-green-100 text-green-700",
}

export default function CurrentPlan({ subscription, onCancel, onManage }: CurrentPlanProps) {
  if (!subscription) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">No Subscription</CardTitle>
          <CardDescription>You don&apos;t have an active subscription.</CardDescription>
        </CardHeader>
      </Card>
    )
  }

  const tier = subscription.tier || "free"
  const label = tierLabels[tier] || tier
  const colorClass = tierColors[tier] || tierColors.free

  return (
    <Card>
      <CardHeader>
        <div className="flex items-start justify-between">
          <div>
            <CardTitle className="text-lg">Current Plan</CardTitle>
            <CardDescription>Your subscription details</CardDescription>
          </div>
          <span className={`rounded-full px-3 py-1 text-xs font-medium ${colorClass}`}>
            {label}
          </span>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="flex items-center gap-3 rounded-lg border border-neutral-100 p-3">
            <BadgeCheck className="h-5 w-5 text-green-500" />
            <div>
              <p className="text-xs text-neutral-500">Status</p>
              <p className="text-sm font-medium">
                {subscription.is_active ? "Active" : "Inactive"}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3 rounded-lg border border-neutral-100 p-3">
            <Calendar className="h-5 w-5 text-blue-500" />
            <div>
              <p className="text-xs text-neutral-500">{subscription.canceled_at ? "Canceled" : "Renewal"}</p>
              <p className="text-sm font-medium">
                {subscription.canceled_at
                  ? new Date(subscription.canceled_at).toLocaleDateString()
                  : subscription.current_period_end
                    ? new Date(subscription.current_period_end).toLocaleDateString()
                    : "N/A"}
              </p>
            </div>
          </div>
        </div>

        {tier !== "free" && (
          <div className="flex gap-3">
            {onManage && (
              <Button variant="outline" size="sm" onClick={onManage}>
                <CreditCard className="mr-1 h-4 w-4" />
                Manage Billing
              </Button>
            )}
            {onCancel && subscription.is_active && tier !== "institutional" && (
              <Button variant="ghost" size="sm" className="text-red-500" onClick={onCancel}>
                <Ban className="mr-1 h-4 w-4" />
                Cancel Subscription
              </Button>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  )
}
