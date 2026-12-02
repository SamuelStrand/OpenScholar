import { queryOptions } from '@tanstack/react-query'
import { getJson } from '@/shared/api/client'
import type { CatalogPageData, FilterOptions, OpportunityDetails } from '../types'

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
