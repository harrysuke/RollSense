export const humanize = (value: string | null | undefined) =>
  (value || '').replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())

export const typeColor = (type: string) => {
  const map: Record<string, string> = {
    SUBMISSION: 'bg-rose-50 text-rose-700 border-rose-200',
    SWEEP: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    PASS: 'bg-sky-50 text-sky-700 border-sky-200',
    ESCAPE: 'bg-amber-50 text-amber-700 border-amber-200',
    TAKEDOWN: 'bg-violet-50 text-violet-700 border-violet-200',
    THROW: 'bg-violet-50 text-violet-700 border-violet-200',
    PIN: 'bg-indigo-50 text-indigo-700 border-indigo-200',
    CONTROL: 'bg-slate-100 text-slate-700 border-slate-200',
    TRANSITION: 'bg-teal-50 text-teal-700 border-teal-200',
    RECOVERY: 'bg-orange-50 text-orange-700 border-orange-200',
  }
  return map[type] || 'bg-ink-100 text-ink-700 border-ink-200'
}

export const beltColor = (belt?: string) => {
  const map: Record<string, string> = {
    WHITE: 'bg-ink-100 text-ink-700',
    BLUE: 'bg-blue-100 text-blue-800',
    PURPLE: 'bg-purple-100 text-purple-800',
    BROWN: 'bg-amber-100 text-amber-900',
    BLACK: 'bg-ink-800 text-white dark:bg-zinc-100 dark:text-ink-900',
    RED: 'bg-red-100 text-red-800',
  }
  return map[belt || ''] || 'bg-ink-100 text-ink-700'
}

export const formatDuration = (seconds?: number | null) => {
  if (!seconds) return ''
  const minutes = Math.floor(seconds / 60)
  const rest = seconds % 60
  return `${minutes}:${String(rest).padStart(2, '0')}`
}
