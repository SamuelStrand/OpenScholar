export type Month = { year: number; month: number } // month is 1-12, always in UTC

const MONTH = /^(\d{4})-(0[1-9]|1[0-2])$/

export function parseMonth(value: string | null, now = new Date()): Month {
  const match = value ? MONTH.exec(value) : null
  if (match) {
    const year = Number(match[1])
    if (year >= 2000 && year <= 2100) return { year, month: Number(match[2]) }
  }
  return { year: now.getUTCFullYear(), month: now.getUTCMonth() + 1 }
}

export const formatMonthParam = ({ year, month }: Month) =>
  `${year}-${String(month).padStart(2, '0')}`

export function shiftMonth({ year, month }: Month, delta: number): Month {
  const date = new Date(Date.UTC(year, month - 1 + delta, 1))
  return { year: date.getUTCFullYear(), month: date.getUTCMonth() + 1 }
}

export function monthWindow({ year, month }: Month) {
  return {
    start: new Date(Date.UTC(year, month - 1, 1)).toISOString(),
    end: new Date(Date.UTC(year, month, 1)).toISOString(),
  }
}

export const dayKey = (iso: string) => iso.slice(0, 10)

/** Weeks of ISO day keys (Monday first), with null padding outside the month. */
export function monthGrid({ year, month }: Month): (string | null)[][] {
  const first = new Date(Date.UTC(year, month - 1, 1))
  const days = new Date(Date.UTC(year, month, 0)).getUTCDate()
  const offset = (first.getUTCDay() + 6) % 7
  const cells: (string | null)[] = Array.from({ length: offset }, () => null)
  for (let day = 1; day <= days; day += 1) {
    cells.push(new Date(Date.UTC(year, month - 1, day)).toISOString().slice(0, 10))
  }
  while (cells.length % 7) cells.push(null)
  return Array.from({ length: cells.length / 7 }, (_, week) => cells.slice(week * 7, week * 7 + 7))
}

export const monthLabel = ({ year, month }: Month) =>
  new Intl.DateTimeFormat('en', { month: 'long', year: 'numeric', timeZone: 'UTC' }).format(
    new Date(Date.UTC(year, month - 1, 1)),
  )

export const dayLabel = (key: string) =>
  new Intl.DateTimeFormat('en', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    timeZone: 'UTC',
  }).format(new Date(`${key}T00:00:00Z`))
