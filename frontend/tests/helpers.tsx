import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render } from '@testing-library/react'
import type { ReactElement } from 'react'
import { createMemoryRouter, RouterProvider, type RouteObject } from 'react-router'
import { vi } from 'vitest'
import type { Opportunity } from '@/features/opportunities/types'

export const sample: Opportunity = {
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

export type Handler = (url: URL, init?: RequestInit) => Response | Promise<Response>

export function renderRoute(element: ReactElement, path: string, handler: Handler, routes: RouteObject[] = []) {
  const fetch = vi.fn(async (input: string, init?: RequestInit) =>
    handler(new URL(input, 'http://localhost'), init),
  )
  vi.stubGlobal('fetch', fetch)
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false, gcTime: 0 }, mutations: { retry: false } },
  })
  const router = createMemoryRouter(
    [{ path: path.split('?')[0], element }, ...routes],
    { initialEntries: [path] },
  )
  render(
    <QueryClientProvider client={client}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { fetch, router }
}
