import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, ArrowRight, Search } from 'lucide-react'
import { useRef, type FormEvent } from 'react'
import { useLocation, useSearchParams } from 'react-router'
import { ActiveFilters, CatalogFilters, CatalogSort } from '@/features/filters/CatalogFilters'
import {
  readCatalogParams,
  replaceCatalogParam,
  toApiQuery,
  type CatalogParam,
} from '@/features/filters/query'
import { catalogQuery, filterOptionsQuery } from '@/features/opportunities/api/queries'
import { OpportunityCard } from '@/features/opportunities/components/OpportunityCard'
import { SaveButton } from '@/features/saved/SaveButton'
import { useDocumentTitle } from '@/shared/hooks/useDocumentTitle'
import { Button } from '@/shared/ui/button'
import { StatusPanel } from '@/shared/ui/status-panel'

export function CatalogPage() {
  useDocumentTitle('Explore opportunities')
  const [searchParams, setParams] = useSearchParams()
  const location = useLocation()
  const resultsHeading = useRef<HTMLHeadingElement>(null)
  const params = readCatalogParams(searchParams)
  const opportunities = useQuery(catalogQuery(toApiQuery(params)))
  const filters = useQuery(filterOptionsQuery)
  const data = opportunities.data
  const change = (name: CatalogParam, value: string) => {
    setParams(replaceCatalogParam(params, name, value), { preventScrollReset: true })
  }
  const changePage = (value: string) => {
    change('page', value)
    resultsHeading.current?.focus({ preventScroll: true })
    resultsHeading.current?.scrollIntoView?.({ block: 'start' })
  }
  const clear = () => setParams({}, { preventScrollReset: true })
  const search = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    change('q', String(new FormData(event.currentTarget).get('q') ?? '').trim())
  }

  return (
    <>
      <section className="catalog-intro">
        <div className="shell intro-content">
          <h1>Explore opportunities</h1>
          <p>Find scholarships, internships and academic programs that fit your goals.</p>
          <form className="search-form" role="search" onSubmit={search}>
            <label className="sr-only" htmlFor="catalog-search">
              Search opportunities
            </label>
            <Search size={21} aria-hidden="true" />
            <input
              id="catalog-search"
              key={params.get('q') ?? ''}
              name="q"
              type="search"
              maxLength={200}
              defaultValue={params.get('q') ?? ''}
              placeholder="Search by opportunity, organization or keyword"
            />
            <Button type="submit">Search</Button>
          </form>
        </div>
      </section>
      <div className="shell catalog-layout">
        <div>
          <CatalogFilters
            params={params}
            options={filters.data}
            onChange={change}
            onClear={clear}
          />
          {filters.isError && (
            <p className="filter-error" role="status">
              Filter options are unavailable.{' '}
              <button type="button" onClick={() => void filters.refetch()}>
                Retry filters
              </button>
            </p>
          )}
        </div>
        <section className="results" aria-labelledby="results-title">
          <div className="results-header">
            <div>
              <h2 id="results-title" ref={resultsHeading} tabIndex={-1}>
                Opportunities
              </h2>
              <p aria-live="polite">
                {data
                  ? `${data.total} ${data.total === 1 ? 'result' : 'results'}`
                  : 'Browse by interest or deadline'}
              </p>
            </div>
            <CatalogSort params={params} onChange={change} />
          </div>
          <ActiveFilters params={params} options={filters.data} onChange={change} />
          {opportunities.isPending && (
            <StatusPanel heading="Loading opportunities">
              Retrieving the latest catalog entries.
            </StatusPanel>
          )}
          {opportunities.isError && (
            <StatusPanel
              kind="alert"
              heading="Could not load opportunities"
              action={() => void opportunities.refetch()}
            >
              {opportunities.error.message}
            </StatusPanel>
          )}
          {data && data.items.length === 0 && (
            <StatusPanel
              heading={data.total ? 'No results on this page' : 'No opportunities found'}
            >
              {data.total ? (
                <button className="text-action" type="button" onClick={() => changePage('')}>
                  Go to the first page
                </button>
              ) : params.size ? (
                <button className="text-action" type="button" onClick={clear}>
                  Clear filters to see more opportunities
                </button>
              ) : (
                'Check back when more opportunities have been published.'
              )}
            </StatusPanel>
          )}
          {data && data.items.length > 0 && (
            <ul className="opportunity-grid" aria-label="Opportunity results">
              {data.items.map((item) => (
                <li key={item.id}>
                  <OpportunityCard
                    item={item}
                    catalogUrl={location.pathname + location.search}
                    action={<SaveButton slug={item.slug} title={item.title} compact />}
                  />
                </li>
              ))}
            </ul>
          )}
          {data && data.total_pages > 1 && (
            <nav className="pagination" aria-label="Catalog pages">
              <Button
                type="button"
                variant="outline"
                disabled={data.page <= 1}
                onClick={() => changePage(data.page === 2 ? '' : String(data.page - 1))}
              >
                <ArrowLeft size={17} aria-hidden="true" />
                Previous
              </Button>
              <span>
                Page {data.page} of {data.total_pages}
              </span>
              <Button
                type="button"
                variant="outline"
                disabled={data.page >= data.total_pages}
                onClick={() => changePage(String(data.page + 1))}
              >
                Next
                <ArrowRight size={17} aria-hidden="true" />
              </Button>
            </nav>
          )}
        </section>
      </div>
    </>
  )
}
