export const sorts = {
  newest: 'Newest first',
  deadline_asc: 'Deadline, soonest first',
  deadline_desc: 'Deadline, latest first',
  title_asc: 'Title, A to Z',
} as const

export const filterNames = [
  'category',
  'country',
  'education_level',
  'funding_type',
  'deadline_from',
  'deadline_to',
  'include_expired',
] as const
export type FilterName = (typeof filterNames)[number]
export type CatalogParam = FilterName | 'q' | 'sort' | 'page' | 'page_size'

const checkboxValues = new Set(['1', 'true', 'on', 'yes', 'y', 't'])

export function readCatalogParams(params: URLSearchParams) {
  const clean = new URLSearchParams()
  for (const name of ['q', ...filterNames, 'sort', 'page', 'page_size'] as const) {
    const value = params.get(name)?.trim()
    if (!value) continue
    if (name === 'q') clean.set(name, value.slice(0, 200))
    else if (name === 'sort' && !Object.hasOwn(sorts, value)) continue
    else if (name === 'page' || name === 'page_size') {
      const number = Number(value)
      const limit = name === 'page' ? 1_000_000 : 100
      if (Number.isSafeInteger(number) && number > 0 && number <= limit)
        clean.set(name, String(number))
    } else if (name === 'include_expired') {
      if (checkboxValues.has(value.toLowerCase())) clean.set(name, 'true')
    } else clean.set(name, value)
  }
  return clean
}

export function replaceCatalogParam(params: URLSearchParams, name: CatalogParam, value: string) {
  const next = new URLSearchParams(params)
  if (name !== 'page') next.delete('page')
  if (value) next.set(name, value)
  else next.delete(name)
  return next
}

export function toApiQuery(params: URLSearchParams) {
  const apiParams = new URLSearchParams(params)
  if (!apiParams.has('page_size')) apiParams.set('page_size', '8')
  return apiParams.toString()
}
