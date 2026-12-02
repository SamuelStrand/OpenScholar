import { useMutation } from '@tanstack/react-query'
import { CheckCircle2, Send } from 'lucide-react'
import { useId, useRef, useState, type FormEvent, type ReactNode } from 'react'
import { Link } from 'react-router'
import { submitOpportunity, toSubmission, type DeadlineKind } from '@/features/submissions/api'
import {
  categoryLabels,
  educationLabels,
  fundingLabels,
} from '@/features/opportunities/utils/presentation'
import { ApiError } from '@/shared/api/client'
import { useDocumentTitle } from '@/shared/hooks/useDocumentTitle'
import { Button } from '@/shared/ui/button'
import { StatusPanel } from '@/shared/ui/status-panel'

type Errors = Record<string, string>

function Field({
  name,
  label,
  hint,
  errors,
  children,
}: {
  name: string
  label: string
  hint?: string
  errors: Errors
  children: (props: { id: string; 'aria-describedby'?: string; 'aria-invalid'?: true }) => ReactNode
}) {
  const id = `submit-${name}`
  const described = [hint && `${id}-hint`, errors[name] && `${id}-error`].filter(Boolean).join(' ')
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      {hint && (
        <span className="field-hint" id={`${id}-hint`}>
          {hint}
        </span>
      )}
      {children({
        id,
        'aria-describedby': described || undefined,
        'aria-invalid': errors[name] ? true : undefined,
      })}
      {errors[name] && (
        <span className="field-error" id={`${id}-error`}>
          {errors[name]}
        </span>
      )}
    </div>
  )
}

function fieldErrors(error: unknown): Errors {
  if (!(error instanceof ApiError)) return {}
  const errors: Errors = {}
  for (const field of error.fields) {
    const name = String(field.location.at(-1) ?? '')
    const key = field.location.length > 1 && name !== 'body' ? name : 'form'
    errors[key === 'deadline' || key === 'is_rolling' ? 'deadline_date' : key] ??= field.message
  }
  return errors
}

export function SubmitPage() {
  useDocumentTitle('Suggest an opportunity')
  const form = useRef<HTMLFormElement>(null)
  const status = useId()
  const [kind, setKind] = useState<DeadlineKind>('fixed')
  const mutation = useMutation({ mutationFn: submitOpportunity })
  const errors = fieldErrors(mutation.error)

  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    mutation.mutate(toSubmission(new FormData(event.currentTarget)), {
      onSuccess: () => form.current?.reset(),
    })
  }

  if (mutation.isSuccess)
    return (
      <div className="shell page-space submit-done">
        <StatusPanel heading="Thank you — suggestion received">
          A maintainer will compare it with the official source before anything is published.
          Reference: {mutation.data.id}
        </StatusPanel>
        <div className="card-actions">
          <Button type="button" variant="outline" onClick={() => mutation.reset()}>
            Suggest another
          </Button>
          <Button asChild variant="ghost">
            <Link to="/">Back to the catalog</Link>
          </Button>
        </div>
      </div>
    )

  const today = new Date().toISOString().slice(0, 10)
  const general =
    mutation.error instanceof ApiError && mutation.error.status === 429
      ? 'You have sent several suggestions recently. Please try again later.'
      : mutation.isError && !Object.keys(errors).some((key) => key !== 'form')
        ? (errors.form ?? mutation.error.message)
        : null

  return (
    <>
      <section className="details-intro">
        <div className="shell intro-content">
          <h1>Suggest an opportunity</h1>
          <p>
            Know a scholarship, grant or program that belongs here? No account is needed. Every
            suggestion is reviewed privately before it can appear in the catalog.
          </p>
        </div>
      </section>
      <div className="shell page-space submit-layout">
        <form
          ref={form}
          className="submit-form"
          onSubmit={submit}
          aria-describedby={general ? status : undefined}
        >
          {general && (
            <p className="form-alert" role="alert" id={status}>
              {general}
            </p>
          )}
          {mutation.isError && Object.keys(errors).some((key) => key !== 'form') && (
            <p className="form-alert" role="alert">
              Some fields need attention. Check the highlighted fields below.
            </p>
          )}
          <fieldset>
            <legend>About the opportunity</legend>
            <Field name="title" label="Title" errors={errors}>
              {(props) => <input {...props} name="title" required minLength={3} maxLength={200} />}
            </Field>
            <Field name="organization" label="Organization" errors={errors}>
              {(props) => (
                <input {...props} name="organization" required minLength={2} maxLength={180} />
              )}
            </Field>
            <Field
              name="description"
              label="Short summary"
              hint="Describe it in your own words. Please do not paste text from the website."
              errors={errors}
            >
              {(props) => (
                <textarea
                  {...props}
                  name="description"
                  rows={4}
                  required
                  minLength={20}
                  maxLength={4000}
                />
              )}
            </Field>
            <div className="field-row">
              <Field name="category" label="Type" errors={errors}>
                {(props) => (
                  <select {...props} name="category" required defaultValue="scholarship">
                    {Object.entries(categoryLabels).map(([value, label]) => (
                      <option key={value} value={value}>
                        {label}
                      </option>
                    ))}
                  </select>
                )}
              </Field>
              <Field name="country" label="Country of study" errors={errors}>
                {(props) => (
                  <input {...props} name="country" required minLength={2} maxLength={100} />
                )}
              </Field>
            </div>
            <div className="field-row">
              <Field name="education_level" label="Education level" errors={errors}>
                {(props) => (
                  <select {...props} name="education_level" defaultValue="any">
                    {Object.entries(educationLabels).map(([value, label]) => (
                      <option key={value} value={value}>
                        {label}
                      </option>
                    ))}
                  </select>
                )}
              </Field>
              <Field name="funding_type" label="Funding" errors={errors}>
                {(props) => (
                  <select {...props} name="funding_type" defaultValue="unspecified">
                    {Object.entries(fundingLabels).map(([value, label]) => (
                      <option key={value} value={value}>
                        {label}
                      </option>
                    ))}
                  </select>
                )}
              </Field>
            </div>
            <Field name="funding_details" label="What the funding covers" errors={errors}>
              {(props) => (
                <textarea
                  {...props}
                  name="funding_details"
                  rows={2}
                  required
                  minLength={3}
                  maxLength={2000}
                />
              )}
            </Field>
            <Field name="eligibility" label="Who can apply" errors={errors}>
              {(props) => (
                <textarea
                  {...props}
                  name="eligibility"
                  rows={2}
                  required
                  minLength={3}
                  maxLength={2000}
                />
              )}
            </Field>
          </fieldset>

          <fieldset>
            <legend>Deadline</legend>
            <div className="radio-row">
              {(
                [
                  ['fixed', 'Fixed date'],
                  ['rolling', 'Rolling applications'],
                  ['unknown', 'Not listed'],
                ] as const
              ).map(([value, label]) => (
                <label key={value} className="radio-field">
                  <input
                    type="radio"
                    name="deadline_kind"
                    value={value}
                    checked={kind === value}
                    onChange={() => setKind(value)}
                  />
                  {label}
                </label>
              ))}
            </div>
            {kind === 'fixed' && (
              <Field
                name="deadline_date"
                label="Deadline date"
                hint="Stored as the end of that day in UTC."
                errors={errors}
              >
                {(props) => (
                  <input {...props} type="date" name="deadline_date" required min={today} />
                )}
              </Field>
            )}
          </fieldset>

          <fieldset>
            <legend>Official links</legend>
            <Field
              name="source_url"
              label="Official information page"
              hint="The organizer's own website, starting with https://"
              errors={errors}
            >
              {(props) => (
                <input {...props} type="url" name="source_url" required maxLength={2083} />
              )}
            </Field>
            <Field name="application_url" label="Application page" errors={errors}>
              {(props) => (
                <input {...props} type="url" name="application_url" required maxLength={2083} />
              )}
            </Field>
          </fieldset>

          <fieldset>
            <legend>Contact (optional)</legend>
            <Field
              name="submitter_email"
              label="Email"
              hint="Only maintainers see it, and only to ask about this suggestion. It is never published or exported."
              errors={errors}
            >
              {(props) => (
                <input
                  {...props}
                  type="email"
                  name="submitter_email"
                  maxLength={254}
                  autoComplete="email"
                />
              )}
            </Field>
            <div className="honeypot" aria-hidden="true">
              <label htmlFor="submit-website">Leave this field empty</label>
              <input id="submit-website" name="website" tabIndex={-1} autoComplete="off" />
            </div>
          </fieldset>

          <p className="hint">
            By submitting you agree that your summary can be published under CC0 as described in
            the <Link to="/open-data">open data terms</Link>.
          </p>
          <Button type="submit" disabled={mutation.isPending}>
            <Send size={17} aria-hidden="true" />
            {mutation.isPending ? 'Sending…' : 'Send for review'}
          </Button>
        </form>
        <aside className="summary-panel" aria-label="How review works">
          <h2>How review works</h2>
          <ol className="steps">
            <li>
              <CheckCircle2 size={17} aria-hidden="true" />
              Your suggestion joins a private queue.
            </li>
            <li>
              <CheckCircle2 size={17} aria-hidden="true" />A maintainer checks it against the
              official source.
            </li>
            <li>
              <CheckCircle2 size={17} aria-hidden="true" />
              Approved listings are published. A verified badge appears only after a separate
              source check.
            </li>
          </ol>
        </aside>
      </div>
    </>
  )
}
