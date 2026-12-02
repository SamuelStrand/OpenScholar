import { queryOptions } from '@tanstack/react-query'
import { getJson } from '@/shared/api/client'
import type {
  CatalogPageData,
  CatalogStats,
  DeadlineCalendar,
  FilterOptions,
  OpportunityDetails,
} from '../types'

export const catalogQuery = (search: string) =>
  queryOptions({
    queryKey: ['opportunities', 'catalog', search],
    queryFn: ({ signal }) => getJson<CatalogPageData>(`/api/v1/opportunities?${search}`, signal),
  })

export const filterOptionsQuery = queryOptions({
  queryKey: ['opportunities', 'filters'],
  queryFn: ({ signal }) => getJson<FilterOptions>('/api/v1/filters', signal),
})

export const opportunityQuery = (slug: string) =>
  queryOptions({
    queryKey: ['opportunities', 'details', slug],
    queryFn: ({ signal }) =>
      getJson<OpportunityDetails>(`/api/v1/opportunities/${encodeURIComponent(slug)}`, signal),
  })

export const deadlinesQuery = (start: string, end: string) =>
  queryOptions({
    queryKey: ['opportunities', 'deadlines', start, end],
    queryFn: ({ signal }) =>
      getJson<DeadlineCalendar>(
        `/api/v1/deadlines?${new URLSearchParams({ start, end }).toString()}`,
        signal,
      ),
  })

export const statsQuery = queryOptions({
  queryKey: ['opportunities', 'stats'],
  queryFn: ({ signal }) => getJson<CatalogStats>('/api/v1/stats', signal),
})
