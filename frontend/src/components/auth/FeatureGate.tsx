"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { subscription } from "@/lib/api"
import { Lock } from "lucide-react"

interface FeatureGateProps {
  featureKey: string
  children: React.ReactNode
  fallback?: React.ReactNode
}

export default function FeatureGate({ featureKey, children, fallback }: FeatureGateProps) {
  const [hasAccess, setHasAccess] = useState<boolean | null>(null)

  useEffect(() => {
    subscription.checkFeature(featureKey)
      .then((data) => setHasAccess(data.has_access))
      .catch(() => setHasAccess(false))
  }, [featureKey])

  if (hasAccess === null) {
    return (
      <div className="flex items-center justify-center py-8">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-neutral-200 border-t-blue-500" />
      </div>
    )
  }

  if (hasAccess) return <>{children}</>

  if (fallback) return <>{fallback}</>

  return (
    <Card className="border-dashed border-neutral-300">
      <CardHeader>
        <div className="flex items-center gap-3">
          <div className="rounded-full bg-neutral-100 p-2">
            <Lock className="h-5 w-5 text-neutral-400" />
          </div>
          <div>
            <CardTitle className="text-base">Premium Feature</CardTitle>
            <CardDescription>
              Upgrade your plan to access this feature.
            </CardDescription>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <Button asChild>
          <Link href="/pricing">View Plans</Link>
        </Button>
      </CardContent>
    </Card>
  )
}
