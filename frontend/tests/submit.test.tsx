import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test } from 'vitest'
import { SubmitPage } from '@/pages/SubmitPage'
import { renderRoute } from './helpers'

async function fillRequired(user: ReturnType<typeof userEvent.setup>) {
  await user.type(screen.getByLabelText('Title'), 'Steppe Data School')
  await user.type(screen.getByLabelText('Organization'), 'Almaty Open Data Lab')
  await user.type(
    screen.getByLabelText('Short summary', { exact: false }),
    'Two-week school on open data methods.',
  )
  await user.selectOptions(screen.getByLabelText('Type'), 'summer_school')
  await user.type(screen.getByLabelText('Country of study'), 'Kazakhstan')
  await user.type(screen.getByLabelText('What the funding covers'), 'Tuition waiver')
  await user.type(screen.getByLabelText('Who can apply'), 'Second-year students')
  await user.click(screen.getByLabelText('Rolling applications'))
  await user.type(screen.getByLabelText(/Official information page/), 'https://example.org/school')
  await user.type(screen.getByLabelText('Application page'), 'https://example.org/apply')
}

test('sends a validated suggestion and shows the receipt', async () => {
  const user = userEvent.setup()
  let sent: Record<string, unknown> = {}
  renderRoute(<SubmitPage />, '/submit', async (url, init) => {
    expect(url.pathname).toBe('/api/v1/submissions')
    expect(init?.method).toBe('POST')
    sent = JSON.parse(String(init?.body))
    return Response.json(
      { id: '7f1c2d4e-0000-4000-8000-000000000001', status: 'pending', message: 'Thanks' },
      { status: 202 },
    )
  })
  await fillRequired(user)
  await user.click(screen.getByRole('button', { name: 'Send for review' }))

  expect(await screen.findByRole('heading', { name: /suggestion received/ })).toBeInTheDocument()
  expect(screen.getByText(/7f1c2d4e/)).toBeInTheDocument()
  expect(sent).toMatchObject({
    title: 'Steppe Data School',
    category: 'summer_school',
    is_rolling: true,
    deadline: null,
    submitter_email: null,
    website: '',
  })
})

test('fixed deadlines close at the end of the UTC day and server errors reach their fields', async () => {
  const user = userEvent.setup()
  let sent: Record<string, unknown> = {}
  renderRoute(<SubmitPage />, '/submit', async (_url, init) => {
    sent = JSON.parse(String(init?.body))
    return Response.json(
      {
        error: {
          code: 'validation_error',
          message: 'Check the request parameters.',
          fields: [
            { location: ['body', 'source_url'], message: 'URL scheme should be http or https', type: 'url_scheme' },
          ],
        },
      },
      { status: 422 },
    )
  })
  await fillRequired(user)
  await user.click(screen.getByLabelText('Fixed date'))
  const date = screen.getByLabelText('Deadline date', { exact: false })
  await user.clear(date)
  await user.type(date, '2099-05-01')
  await user.click(screen.getByRole('button', { name: 'Send for review' }))

  expect(await screen.findByText('URL scheme should be http or https')).toBeInTheDocument()
  expect(screen.getByLabelText(/Official information page/)).toHaveAttribute('aria-invalid', 'true')
  expect(sent).toMatchObject({ deadline: '2099-05-01T23:59:59Z', is_rolling: false })
})

test('explains rate limiting', async () => {
  const user = userEvent.setup()
  renderRoute(<SubmitPage />, '/submit', () =>
    Response.json({ error: { code: 'rate_limited', message: 'Too many' } }, { status: 429 }),
  )
  await fillRequired(user)
  await user.click(screen.getByRole('button', { name: 'Send for review' }))
  expect(await screen.findByRole('alert')).toHaveTextContent('several suggestions recently')
})
