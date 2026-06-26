"use client"

import { useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import { X } from "lucide-react"

const CONSENT_KEY = "cookie-consent"

type ConsentLevel = "accepted" | "essential" | null

export default function CookieConsent() {
  const [consent, setConsent] = useState<ConsentLevel>(null)
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    const stored = localStorage.getItem(CONSENT_KEY) as ConsentLevel | null
    if (!stored) {
      setVisible(true)
    } else {
      setConsent(stored)
    }
  }, [])

  function handleAccept() {
    localStorage.setItem(CONSENT_KEY, "accepted")
    setConsent("accepted")
    setVisible(false)
  }

  function handleEssential() {
    localStorage.setItem(CONSENT_KEY, "essential")
    setConsent("essential")
    setVisible(false)
  }

  if (!visible) return null

  return (
    <div className="fixed bottom-0 left-0 right-0 z-50 border-t border-neutral-200 bg-white p-4 shadow-lg">
      <div className="mx-auto flex max-w-5xl flex-col items-start gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex-1 text-sm text-neutral-700">
          <p className="font-medium text-neutral-900">Cookie Consent</p>
          <p className="mt-1">
            We use essential cookies for authentication and security. Analytics cookies help us improve the
            platform. You can choose which cookies to accept.
          </p>
        </div>
        <div className="flex shrink-0 gap-2">
          <Button variant="outline" size="sm" onClick={handleEssential}>
            Essential Only
          </Button>
          <Button size="sm" onClick={handleAccept}>
            Accept All
          </Button>
          <button
            onClick={() => setVisible(false)}
            className="rounded-md p-2 text-neutral-400 hover:bg-neutral-100 hover:text-neutral-600"
            aria-label="Close"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      </div>
    </div>
  )
}
