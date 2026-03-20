import { format, parseISO } from 'date-fns'

export function formatCurrency(value) {
  if (value === null || value === undefined) return '$0.000000'
  if (value < 0.01) return `$${value.toFixed(6)}`
  return `$${value.toFixed(4)}`
}

export function formatDate(date) {
  try {
    const d = typeof date === 'string' ? parseISO(date) : date
    return format(d, 'MMM d, yyyy')
  } catch {
    return date
  }
}

export function formatLatency(ms) {
  if (ms === null || ms === undefined) return '0ms'
  return `${ms.toLocaleString()}ms`
}
