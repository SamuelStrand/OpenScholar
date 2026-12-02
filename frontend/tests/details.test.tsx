import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { expect, test, vi } from 'vitest'
import { OpportunityDetailsPage } from '@/pages/OpportunityDetailsPage'
import type { OpportunityDetails } from '@/features/opportunities/types'

const record: OpportunityDetails = {
  id: 'b52f5ba8-d0cf-4e67-8f59-d7ca323bf31b',
  slug: 'field-research-grant',
  title: 'Field Research Grant',
  organization: 'Field Studies Foundation',
  category: 'grant',
  country: 'Kazakhstan',
  education_level: 'graduate',
  funding_type: 'partially_funded',
  deadline: null,
  is_rolling: true,
  deadline_status: 'rolling',
  verification_status: 'verified',
  is_demo: false,
  description: 'Support for field research.',
  eligibility: 'Graduate students with a supervisor.',
  funding_details: 'Research travel expenses.',
  application_url: 'https://example.org/apply',
  source_url: 'https://example.org/source',
  last_verified_at: '2026-11-24T10:00:00Z',
}

function openDetails(response: Response) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async () => response),
  )
  const client = new QueryClient({ defaultOptions: { queries: { retry: false, gcTime: 0 } } })
  const router = createMemoryRouter(
    [{ path: '/opportunities/:slug', element: <OpportunityDetailsPage /> }],
    {
      initialEntries: [
        {
          pathname: '/opportunities/field-research-grant',
          state: { catalogUrl: '/?category=grant' },
        },
      ],
    },
  )
  render(
    <QueryClientProvider client={client}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
}

test('renders opportunity details, source and safe application links', async () => {
  openDetails(Response.json(record))
  expect(await screen.findByRole('heading', { name: record.title })).toBeInTheDocument()
  expect(screen.getByText(record.eligibility)).toBeInTheDocument()
  expect(screen.getByText(record.funding_details)).toBeInTheDocument()
  expect(screen.getByText('Rolling applications')).toBeInTheDocument()
  expect(screen.getByText(/Last verified.*2026/)).toBeInTheDocument()
  expect(screen.getByRole('link', { name: 'Back to opportunities' })).toHaveAttribute(
    'href',
    '/?category=grant',
  )
  const application = screen.getByRole('link', { name: 'Official application' })
  expect(application).toHaveAttribute('href', record.application_url)
  expect(application).toHaveAttribute('target', '_blank')
  expect(application).toHaveAttribute('rel', 'noopener noreferrer')
  expect(screen.getByRole('link', { name: 'example.org' })).toHaveAttribute(
    'href',
    record.source_url,
  )
})

test('omits unsafe links and renders the demo disclosure', async () => {
  openDetails(
    Response.json({
      ...record,
      is_demo: true,
      application_url: 'javascript:alert(1)',
      source_url: 'https://user:secret@example.org',
      verification_status: 'unverified',
      last_verified_at: null,
    }),
  )
  expect(await screen.findByText(/synthetic listing/)).toBeInTheDocument()
  expect(screen.queryByRole('link', { name: 'View example application' })).not.toBeInTheDocument()
  expect(screen.queryByRole('link', { name: 'example.org' })).not.toBeInTheDocument()
})

test('renders a helpful not found state for unpublished or absent opportunities', async () => {
  openDetails(
    Response.json(
      { error: { code: 'opportunity_not_found', message: 'Missing' } },
      { status: 404 },
    ),
  )
  expect(await screen.findByRole('heading', { name: 'Opportunity not found' })).toBeInTheDocument()
  expect(screen.getByRole('link', { name: 'Browse opportunities' })).toHaveAttribute('href', '/')
})
