import type { Category, DeadlineStatus, EducationLevel, FundingType } from '../types'

export const categoryLabels: Record<Category, string> = {
  scholarship: 'Scholarship',
  grant: 'Grant',
  internship: 'Internship',
  exchange: 'Exchange',
  fellowship: 'Fellowship',
  summer_school: 'Summer school',
}

export const educationLabels: Record<EducationLevel, string> = {
  undergraduate: 'Undergraduate',
  graduate: 'Graduate',
  doctoral: 'Doctoral',
  any: 'Any level',
}

export const fundingLabels: Record<FundingType, string> = {
  fully_funded: 'Fully funded',
  partially_funded: 'Partially funded',
  self_funded: 'Self-funded',
  unspecified: 'Funding unspecified',
}

export function formatDate(iso: string, withTime = false) {
  return new Intl.DateTimeFormat('en', {
    dateStyle: 'medium',
    ...(withTime ? { timeStyle: 'short' } : {}),
    timeZone: 'UTC',
  }).format(new Date(iso))
}

export function deadlineLabel(status: DeadlineStatus, deadline: string | null, withTime = false) {
  if (status === 'rolling') return 'Rolling applications'
  if (status === 'unknown' || !deadline) return 'Deadline not listed'
  const formatted = `${formatDate(deadline, withTime)}${withTime ? ' UTC' : ''}`
  return status === 'expired' ? `Closed ${formatted}` : `Due ${formatted}`
}

export function safeExternalUrl(value: string) {
  try {
    const url = new URL(value)
    if ((url.protocol === 'https:' || url.protocol === 'http:') && !url.username && !url.password) {
      return url
    }
  } catch {
    return null
  }
  return null
}
