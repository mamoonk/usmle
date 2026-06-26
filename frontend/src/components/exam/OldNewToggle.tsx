"use client"

interface OldNewToggleProps {
  value: "old" | "new"
  onChange: (v: "old" | "new") => void
}

export default function OldNewToggle({ value, onChange }: OldNewToggleProps) {
  return (
    <div className="flex items-center gap-1.5 rounded-lg border border-neutral-200 bg-neutral-100 p-0.5 text-xs font-medium">
      <button
        onClick={() => onChange("old")}
        className={`rounded-md px-2.5 py-1 transition-colors ${
          value === "old"
            ? "bg-white text-neutral-900 shadow-sm"
            : "text-neutral-500 hover:text-neutral-700"
        }`}
      >
        Old
      </button>
      <button
        onClick={() => onChange("new")}
        className={`rounded-md px-2.5 py-1 transition-colors ${
          value === "new"
            ? "bg-white text-neutral-900 shadow-sm"
            : "text-neutral-500 hover:text-neutral-700"
        }`}
      >
        2026
      </button>
    </div>
  )
}
