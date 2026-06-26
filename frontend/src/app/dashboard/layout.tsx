"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Avatar, AvatarFallback } from "@/components/ui/avatar"
import { auth, clearTokens, loadTokens, subscription as subscriptionApi } from "@/lib/api"
import {
  LayoutDashboard, BookOpen, Brain, TrendingUp, Palette,
  Stethoscope, ScrollText, CreditCard, ChevronDown,
} from "lucide-react"
import PwaInstallPrompt from "@/components/pwa/PwaInstallPrompt"

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter()
  const [user, setUser] = useState<{ name: string; email: string } | null>(null)
  const [tier, setTier] = useState<string>("free")
  const [settingsOpen, setSettingsOpen] = useState(false)

  useEffect(() => {
    loadTokens()
    auth.me()
      .then((u) => {
        setUser(u)
        subscriptionApi.getTier().then((t) => setTier(t.tier)).catch(() => {})
        // Redirect new users to onboarding if they haven't set their exam yet
        if (!u.target_exam) {
          router.push("/onboarding")
        }
      })
      .catch(() => {
        clearTokens()
        router.push("/login")
      })
  }, [router])

  async function handleLogout() {
    clearTokens()
    router.push("/login")
  }

  const hasCcsAccess = tier === "ultimate" || tier === "institutional"
  const hasCoursewareAccess = tier !== "free"

  return (
    <div className="flex min-h-screen flex-col">
      <header className="sticky top-0 z-10 border-b border-neutral-200 bg-white">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-4">
          <div className="flex items-center gap-6">
            <Link href="/dashboard" className="text-lg font-bold text-blue-600">
              USMLE Prep
            </Link>
            <nav className="hidden items-center gap-4 sm:flex">
              <Link href="/dashboard" className="flex items-center gap-1 text-sm text-neutral-500 hover:text-neutral-900">
                <LayoutDashboard className="h-3.5 w-3.5" />
                Dashboard
              </Link>
              <Link href="/dashboard/questions" className="text-sm text-neutral-500 hover:text-neutral-900">
                Q-Bank
              </Link>
              <Link href="/dashboard/progress" className="text-sm text-neutral-500 hover:text-neutral-900">
                Progress
              </Link>
              <Link href="/dashboard/study" className="flex items-center gap-1 text-sm text-neutral-500 hover:text-neutral-900">
                <Palette className="h-3.5 w-3.5" />
                Study Tools
              </Link>
              {hasCcsAccess && (
                <Link href="/dashboard/ccs" className="flex items-center gap-1 text-sm text-neutral-500 hover:text-neutral-900">
                  <Stethoscope className="h-3.5 w-3.5" />
                  CCS
                </Link>
              )}
              {hasCoursewareAccess && (
                <Link href="/dashboard/courseware" className="flex items-center gap-1 text-sm text-neutral-500 hover:text-neutral-900">
                  <ScrollText className="h-3.5 w-3.5" />
                  Courseware
                </Link>
              )}
            </nav>
          </div>
          <div className="flex items-center gap-4">
            {user && (
              <div className="relative">
                <button
                  onClick={() => setSettingsOpen(!settingsOpen)}
                  className="flex items-center gap-2 rounded-md px-2 py-1 text-sm text-neutral-600 hover:bg-neutral-50"
                >
                  <span className="hidden sm:inline">{user.name}</span>
                  <Avatar className="h-7 w-7">
                    <AvatarFallback className="text-xs">
                      {user.name.split(" ").map(n => n[0]).join("").toUpperCase().slice(0, 2)}
                    </AvatarFallback>
                  </Avatar>
                  <ChevronDown className="h-3.5 w-3.5" />
                </button>
                {settingsOpen && (
                  <>
                    <div className="fixed inset-0 z-10" onClick={() => setSettingsOpen(false)} />
                    <div className="absolute right-0 top-full z-20 mt-1 w-48 rounded-lg border border-neutral-200 bg-white py-1 shadow-lg">
                      <Link
                        href="/dashboard/subscription"
                        onClick={() => setSettingsOpen(false)}
                        className="flex items-center gap-2 px-3 py-2 text-sm text-neutral-700 hover:bg-neutral-50"
                      >
                        <CreditCard className="h-4 w-4" />
                        Subscription
                      </Link>
                      <button
                        onClick={() => { setSettingsOpen(false); handleLogout() }}
                        className="flex w-full items-center gap-2 px-3 py-2 text-sm text-red-500 hover:bg-neutral-50"
                      >
                        Log out
                      </button>
                    </div>
                  </>
                )}
              </div>
            )}
            {!user && (
              <Button variant="ghost" size="sm" onClick={() => router.push("/login")}>
                Sign In
              </Button>
            )}
          </div>
        </div>
      </header>
      <main className="flex-1">{children}</main>
      <PwaInstallPrompt />
    </div>
  )
}
