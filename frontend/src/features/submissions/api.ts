import { postJson } from '@/shared/api/client'
import type { components } from '@/shared/api/generated'

export type SubmissionInput = components['schemas']['SubmissionInput']
export type SubmissionReceipt = components['schemas']['SubmissionReceipt']

export const submitOpportunity = (data: SubmissionInput) =>
  postJson<SubmissionReceipt>('/api/v1/submissions', data)

export type DeadlineKind = 'fixed' | 'rolling' | 'unknown'

/** Turn form values into the API payload. A fixed date closes at 23:59:59 UTC that day. */
export function toSubmission(form: FormData): SubmissionInput {
  const text = (name: string) => String(form.get(name) ?? '').trim()
  const kind = text('deadline_kind') as DeadlineKind
  const date = text('deadline_date')
  return {
    title: text('title'),
    organization: text('organization'),
    description: text('description'),
    category: text('category') as SubmissionInput['category'],
    country: text('country'),
    education_level: text('education_level') as SubmissionInput['education_level'],
    funding_type: text('funding_type') as SubmissionInput['funding_type'],
    funding_details: text('funding_details'),
    eligibility: text('eligibility'),
    application_url: text('application_url'),
    source_url: text('source_url'),
    deadline: kind === 'fixed' && date ? `${date}T23:59:59Z` : null,
    is_rolling: kind === 'rolling',
    submitter_email: text('submitter_email') || null,
    website: text('website'),
  }
}
