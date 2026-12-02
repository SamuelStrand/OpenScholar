import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { expect, test, vi } from 'vitest'
import { CatalogPage } from '@/pages/CatalogPage'
import type { CatalogPageData, FilterOptions, Opportunity } from '@/features/opportunities/types'

const item: Opportunity = {
  id: '10ba9b2a-0e47-43dc-93de-5407f52fc2a0',
  slug: 'steppe-research-grant',
  title: 'Steppe Research Grant',
  organization: 'Steppe Studies Foundation',
  category: 'grant',
  country: 'Kazakhstan',
  education_level: 'graduate',
  funding_type: 'partially_funded',
  deadline: '2027-03-12T23:59:59Z',
  is_rolling: false,
  deadline_status: 'upcoming',
  verification_status: 'unverified',
  is_demo: true,
}

const filters: FilterOptions = {
  categories: [{ value: 'grant', label: 'Grants' }],
  countries: ['Kazakhstan'],
  education_levels: ['graduate'],
  funding_types: ['partially_funded'],
}

function mockCatalog(result: (params: URLSearchParams) => CatalogPageData | Promise<Response>) {
  return vi.fn(async (url: string) => {
    const parsed = new URL(url, 'http://localhost')
    if (parsed.pathname.endsWith('/filters')) return Response.json(filters)
    const response = await result(parsed.searchParams)
    return response instanceof Response ? response : Response.json(response)
  })
}

function resultPage(
  params = new URLSearchParams(),
  items = [item],
  total = items.length,
): CatalogPageData {
  const size = Number(params.get('page_size') ?? 8)
  return {
    items,
    total,
    page: Number(params.get('page') ?? 1),
    page_size: size,
    total_pages: Math.ceil(total / size),
  }
}

function openCatalog(fetch: ReturnType<typeof mockCatalog>, path = '/') {
  vi.stubGlobal('fetch', fetch)
  const client = new QueryClient({ defaultOptions: { queries: { retry: false, gcTime: 0 } } })
  const router = createMemoryRouter([{ path: '/', element: <CatalogPage /> }], {
    initialEntries: [path],
  })
  render(
    <QueryClientProvider client={client}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return router
}

test('shows loading feedback and renders catalog cards from the API', async () => {
  let resolve!: (response: Response) => void
  openCatalog(
    mockCatalog(
      () =>
        new Promise<Response>((done) => {
          resolve = done
        }),
    ),
  )
  expect(screen.getByRole('heading', { name: 'Loading opportunities' })).toBeInTheDocument()
  resolve(Response.json(resultPage()))
  const card = await screen.findByRole('article')
  expect(within(card).getByRole('link', { name: item.title })).toHaveAttribute(
    'href',
    '/opportunities/steppe-research-grant',
  )
  expect(within(card).getByText('Demo')).toBeInTheDocument()
  expect(within(card).getByText('Kazakhstan')).toBeInTheDocument()
  expect(within(card).getByText('Partially funded')).toBeInTheDocument()
})

test('sends search to the server and restores URL history', async () => {
  const fetch = mockCatalog((params) => resultPage(params))
  const router = openCatalog(fetch, '/?page=2')
  const user = userEvent.setup()
  await screen.findByRole('article')
  await user.type(screen.getByRole('searchbox'), 'field research')
  await user.click(screen.getByRole('button', { name: 'Search' }))
  expect(new URLSearchParams(router.state.location.search).get('q')).toBe('field research')
  expect(new URLSearchParams(router.state.location.search).has('page')).toBe(false)
  expect(fetch).toHaveBeenCalledWith(
    expect.stringContaining('q=field+research'),
    expect.objectContaining({ signal: expect.any(AbortSignal) }),
  )
  await act(() => router.navigate(-1))
  expect(await screen.findByRole('searchbox')).toHaveValue('')
  expect(router.state.location.search).toBe('?page=2')
})

test('combines category, country, funding, education and expiration filters', async () => {
  const fetch = mockCatalog((params) => resultPage(params))
  const router = openCatalog(fetch)
  const user = userEvent.setup()
  await screen.findByRole('option', { name: 'Grants' })
  await user.selectOptions(screen.getByLabelText('Category'), 'grant')
  await user.selectOptions(screen.getByLabelText('Country'), 'Kazakhstan')
  await user.selectOptions(screen.getByLabelText('Education level'), 'graduate')
  await user.selectOptions(screen.getByLabelText('Funding'), 'partially_funded')
  await user.click(screen.getByLabelText('Include expired'))
  const params = new URLSearchParams(router.state.location.search)
  expect(Object.fromEntries(params)).toEqual({
    category: 'grant',
    country: 'Kazakhstan',
    education_level: 'graduate',
    funding_type: 'partially_funded',
    include_expired: 'true',
  })
  await user.click(screen.getByRole('button', { name: 'Remove Kazakhstan' }))
  expect(new URLSearchParams(router.state.location.search).has('country')).toBe(false)
  await user.click(screen.getByRole('button', { name: 'Clear filters' }))
  expect(router.state.location.search).toBe('')
})

test('sends sort and pagination and resets the page when sorting changes', async () => {
  const router = openCatalog(mockCatalog((params) => resultPage(params, [item], 10)))
  const user = userEvent.setup()
  await user.click(await screen.findByRole('button', { name: 'Next' }))
  expect(await screen.findByText('Page 2 of 2')).toBeInTheDocument()
  expect(router.state.location.search).toBe('?page=2')
  await user.selectOptions(screen.getByLabelText('Sort by'), 'deadline_asc')
  expect(router.state.location.search).toBe('?sort=deadline_asc')
  expect(await screen.findByText('Page 1 of 2')).toBeInTheDocument()
})

test('offers a recovery action when a search returns zero results', async () => {
  const user = userEvent.setup()
  openCatalog(
    mockCatalog((params) => resultPage(params, params.has('q') ? [] : [item])),
    '/?q=unmatched',
  )
  expect(await screen.findByRole('heading', { name: 'No opportunities found' })).toBeInTheDocument()
  await user.click(screen.getByRole('button', { name: 'Clear filters to see more opportunities' }))
  expect(await screen.findByRole('link', { name: item.title })).toBeInTheDocument()
})

test('shows an API error and can retry the listing', async () => {
  let requests = 0
  openCatalog(
    mockCatalog(async (params) =>
      ++requests === 1
        ? Response.json(
            { error: { code: 'unavailable', message: 'Catalog is unavailable.' } },
            { status: 503 },
          )
        : Response.json(resultPage(params)),
    ),
  )
  const alert = await screen.findByRole('alert')
  expect(alert).toHaveTextContent('Catalog is unavailable.')
  await userEvent.setup().click(within(alert).getByRole('button', { name: 'Try again' }))
  expect(await screen.findByRole('link', { name: item.title })).toBeInTheDocument()
})
