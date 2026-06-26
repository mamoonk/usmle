import Link from "next/link"
import { Button } from "@/components/ui/button"

export default function Home() {
  return (
    <div className="flex flex-col min-h-screen">
      <header className="border-b border-neutral-200">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4">
          <span className="text-xl font-bold text-blue-600">USMLE Prep</span>
          <div className="flex items-center gap-4">
            <Link href="/login">
              <Button variant="ghost">Sign in</Button>
            </Link>
            <Link href="/register">
              <Button>Get started</Button>
            </Link>
          </div>
        </div>
      </header>
      <main className="flex flex-1 flex-col items-center justify-center px-4 text-center">
        <h1 className="max-w-2xl text-4xl font-bold tracking-tight sm:text-5xl">
          Adaptive USMLE preparation that works as hard as you do
        </h1>
        <p className="mt-6 max-w-xl text-lg text-neutral-500">
          Practice with high-yield questions, track your weaknesses, and get a
          personalized study plan — all built for the 2026 NBME exam format.
        </p>
        <div className="mt-10 flex gap-4">
          <Link href="/register">
            <Button size="lg" className="text-base">Start free trial</Button>
          </Link>
          <Link href="/login">
            <Button variant="outline" size="lg" className="text-base">Sign in</Button>
          </Link>
        </div>
      </main>
    </div>
  )
}
