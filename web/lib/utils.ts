import { type ClassValue, clsx } from 'clsx'

export function cn(...inputs: ClassValue[]) {
  return clsx(inputs)
}

export function getRiskColor(risk: string, wiliPred?: number): string {
  // If wiliPred provided, use gradient within risk category
  if (wiliPred !== undefined) {
    if (risk === 'Low') {
      // Low: 0-2.076% -> shades of green/teal
      const intensity = Math.min(wiliPred / 2.076, 1)
      if (intensity < 0.33) return '#34d399' // emerald-400 (very low)
      if (intensity < 0.66) return '#10b981' // emerald-500 (low)
      return '#059669' // emerald-600 (moderate low)
    } else if (risk === 'Med') {
      // Med: 2.076-4.015% -> shades of amber/orange
      const intensity = Math.min((wiliPred - 2.076) / (4.015 - 2.076), 1)
      if (intensity < 0.5) return '#fbbf24' // amber-400
      return '#f59e0b' // amber-500
    } else if (risk === 'High') {
      // High: >4.015% -> shades of red
      const intensity = Math.min((wiliPred - 4.015) / 5, 1)
      if (intensity < 0.5) return '#f87171' // red-400
      return '#dc2626' // red-600
    }
  }
  
  // Fallback to simple colors
  switch (risk) {
    case 'Low':
      return '#10b981' // emerald-500
    case 'Med':
      return '#f59e0b' // amber-500
    case 'High':
      return '#ef4444' // red-500
    default:
      return '#64748b' // slate-500
  }
}

export function getRiskGradient(riskScorePct: number): string {
  if (riskScorePct < 33) return 'from-emerald-500 to-emerald-600'
  if (riskScorePct < 66) return 'from-amber-500 to-amber-600'
  return 'from-red-500 to-red-600'
}

export function formatDistance(km: number): string {
  if (km < 1) return `${Math.round(km * 1000)}m`
  return `${km.toFixed(1)}km`
}

export function formatPhone(phone?: string): string {
  if (!phone) return ''
  // Simple US phone formatting
  const cleaned = phone.replace(/\D/g, '')
  if (cleaned.length === 10) {
    return `(${cleaned.slice(0, 3)}) ${cleaned.slice(3, 6)}-${cleaned.slice(6)}`
  }
  return phone
}

export function epiweekToDate(epiweek: number): string {
  const year = Math.floor(epiweek / 100)
  const week = epiweek % 100
  // Approximate: first day of the year + (week * 7) days
  const date = new Date(year, 0, 1 + (week - 1) * 7)
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}
