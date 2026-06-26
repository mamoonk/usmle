import type { Metadata } from "next"
import { Geist, Geist_Mono } from "next/font/google"
import "./globals.css"
import CookieConsent from "@/components/legal/CookieConsent"

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
})

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
})

export const metadata: Metadata = {
  title: "USMLE Prep Platform",
  description: "Adaptive USMLE preparation platform",
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  return (
    <html lang="en" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col bg-white text-neutral-900">
        {children}
        <footer className="border-t border-neutral-200 bg-neutral-50">
          <div className="mx-auto max-w-6xl px-4 py-8">
            <div className="grid gap-8 sm:grid-cols-3">
              <div>
                <p className="text-sm font-semibold text-neutral-900">USMLE Prep</p>
                <p className="mt-1 text-xs text-neutral-400">
                  Adaptive USMLE preparation powered by AI.
                </p>
              </div>
              <div>
                <p className="text-sm font-semibold text-neutral-900">Legal</p>
                <ul className="mt-2 space-y-1">
                  <li><a href="/legal/terms" className="text-xs text-neutral-500 hover:text-neutral-900">Terms of Service</a></li>
                  <li><a href="/legal/privacy" className="text-xs text-neutral-500 hover:text-neutral-900">Privacy Policy</a></li>
                  <li><a href="/legal/accessibility" className="text-xs text-neutral-500 hover:text-neutral-900">Accessibility</a></li>
                </ul>
              </div>
              <div>
                <p className="text-sm font-semibold text-neutral-900">Company</p>
                <ul className="mt-2 space-y-1">
                  <li><a href="/about" className="text-xs text-neutral-500 hover:text-neutral-900">About Us</a></li>
                  <li><a href="/ambassador" className="text-xs text-neutral-500 hover:text-neutral-900">Ambassador Program</a></li>
                  <li><a href="/institutional" className="text-xs text-neutral-500 hover:text-neutral-900">For Institutions</a></li>
                </ul>
              </div>
            </div>
            <div className="mt-6 border-t border-neutral-200 pt-4 text-center text-xs text-neutral-400">
              <p>
                USMLE&reg; is a registered trademark of the National Board of Medical Examiners (NBME) and the
                Federation of State Medical Boards (FSMB). USMLE Prep is not affiliated with or endorsed by the
                NBME or FSMB. This platform is a study aid only and does not provide medical advice.
              </p>
            </div>
          </div>
        </footer>
        <CookieConsent />
      </body>
    </html>
  )
}
