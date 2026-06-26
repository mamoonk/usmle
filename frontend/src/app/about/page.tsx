import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Target, Heart, Lightbulb, Users } from "lucide-react"

const values = [
  { icon: Target, title: "Excellence", desc: "We hold every question, explanation, and feature to the highest standard." },
  { icon: Heart, title: "Student First", desc: "Every decision starts with what's best for the student." },
  { icon: Lightbulb, title: "Innovation", desc: "We leverage AI and learning science to build smarter study tools." },
  { icon: Users, title: "Accessibility", desc: "Quality USMLE prep should be affordable and accessible to all." },
]

const team = [
  { name: "Dr. Alex Rivera", role: "CEO & Co-Founder", bio: "Former resident physician and edtech entrepreneur." },
  { name: "Lisa Chen", role: "CTO & Co-Founder", bio: "AI/ML engineer with a background in adaptive learning systems." },
  { name: "Dr. James Park", role: "Medical Director", bio: "Board-certified physician ensuring clinical accuracy." },
  { name: "Sarah Ahmed", role: "Head of Product", bio: "Former Kaplan product lead focused on student experience." },
]

export default function AboutPage() {
  return (
    <div className="min-h-screen bg-white">
      <header className="border-b border-neutral-200">
        <div className="mx-auto flex h-14 max-w-6xl items-center justify-between px-4">
          <Link href="/" className="text-lg font-bold text-blue-600">USMLE Prep</Link>
          <div className="flex items-center gap-4">
            <Button variant="ghost" size="sm" asChild><Link href="/login">Sign In</Link></Button>
            <Button size="sm" asChild><Link href="/register">Get Started</Link></Button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 py-16">
        <div className="text-center">
          <h1 className="text-4xl font-bold tracking-tight">About USMLE Prep</h1>
          <p className="mt-4 text-lg text-neutral-500">
            We&apos;re building the smartest USMLE preparation platform &mdash; powered by AI, backed by learning science.
          </p>
        </div>

        <div className="mt-16">
          <h2 className="text-2xl font-bold">Our Mission</h2>
          <p className="mt-4 text-neutral-600 leading-relaxed">
            Every medical student deserves access to adaptive, data-driven study tools that maximize their
            performance. We combine AI, spaced repetition, and detailed analytics to create a personalized
            study experience that evolves with you.
          </p>
        </div>

        <div className="mt-16">
          <h2 className="text-2xl font-bold">Our Values</h2>
          <div className="mt-6 grid gap-6 sm:grid-cols-2">
            {values.map((v) => (
              <Card key={v.title}>
                <CardHeader className="flex flex-row items-start gap-4">
                  <div className="rounded-lg bg-blue-50 p-2">
                    <v.icon className="h-5 w-5 text-blue-600" />
                  </div>
                  <div>
                    <CardTitle className="text-base">{v.title}</CardTitle>
                    <CardDescription>{v.desc}</CardDescription>
                  </div>
                </CardHeader>
              </Card>
            ))}
          </div>
        </div>

        <div className="mt-16">
          <h2 className="text-2xl font-bold">Our Team</h2>
          <div className="mt-6 grid gap-6 sm:grid-cols-2">
            {team.map((m) => (
              <Card key={m.name}>
                <CardContent className="p-6">
                  <div className="flex items-center gap-4">
                    <div className="flex h-12 w-12 items-center justify-center rounded-full bg-blue-100 text-sm font-bold text-blue-600">
                      {m.name.split(" ").map(n => n[0]).join("")}
                    </div>
                    <div>
                      <p className="font-semibold">{m.name}</p>
                      <p className="text-sm text-neutral-500">{m.role}</p>
                    </div>
                  </div>
                  <p className="mt-3 text-sm text-neutral-600">{m.bio}</p>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </main>
    </div>
  )
}
