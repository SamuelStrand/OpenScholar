import { useQueries } from '@tanstack/react-query'
import { Trash2 } from 'lucide-react'
import { Link } from 'react-router'
import { opportunityQuery } from '@/features/opportunities/api/queries'
import { OpportunityCard } from '@/features/opportunities/components/OpportunityCard'
import { SaveButton } from '@/features/saved/SaveButton'
import { clearSaved, removeSaved } from '@/features/saved/storage'
import { useSavedSlugs } from '@/features/saved/useSaved'
import { ApiError } from '@/shared/api/client'
import { useDocumentTitle } from '@/shared/hooks/useDocumentTitle'
import { Button } from '@/shared/ui/button'
import { StatusPanel } from '@/shared/ui/status-panel'

export function SavedPage() {
  useDocumentTitle('Saved opportunities')
  const slugs = useSavedSlugs()
  const results = useQueries({ queries: slugs.map((slug) => opportunityQuery(slug)) })

  return (
    <>
      <section className="details-intro">
        <div className="shell intro-content">
          <h1>Saved opportunities</h1>
          <p>
            Saves stay in this browser only. Nothing is sent to OpenScholar, and clearing site data
            removes them.
          </p>
        </div>
      </section>
      <div className="shell page-space saved-page">
        {slugs.length === 0 ? (
          <StatusPanel heading="Nothing saved yet">
            Use the bookmark button on any listing to keep it here.{' '}
            <Link className="text-action" to="/">
              Browse opportunities
            </Link>
          </StatusPanel>
        ) : (
          <>
            <div className="results-header">
              <div>
                <h2>
                  {slugs.length} saved {slugs.length === 1 ? 'listing' : 'listings'}
                </h2>
                <p>Details refresh from the catalog each time you open this page.</p>
              </div>
              <Button type="button" variant="outline" onClick={clearSaved}>
                <Trash2 size={17} aria-hidden="true" />
                Clear all
              </Button>
            </div>
            <ul className="opportunity-grid" aria-label="Saved opportunities">
              {slugs.map((slug, index) => {
                const result = results[index]
                const missing = result.error instanceof ApiError && result.error.status === 404
                return (
                  <li key={slug}>
                    {result.data ? (
                      <OpportunityCard
                        item={result.data}
                        catalogUrl="/saved"
                        action={<SaveButton slug={slug} title={result.data.title} compact />}
                      />
                    ) : (
                      <div className="opportunity-card unavailable-card" role="status">
                        <h3>{missing ? 'Listing no longer available' : slug}</h3>
                        <p className="organization">
                          {missing
                            ? 'It was withdrawn or unpublished by the maintainers.'
                            : result.isPending
                              ? 'Loading saved listing…'
                              : 'Could not load this listing right now.'}
                        </p>
                        <div className="card-actions">
                          {result.isError && !missing && (
                            <Button
                              type="button"
                              variant="outline"
                              onClick={() => void result.refetch()}
                            >
                              Try again
                            </Button>
                          )}
                          {!result.isPending && (
                            <Button type="button" variant="ghost" onClick={() => removeSaved(slug)}>
                              Remove
                            </Button>
                          )}
                        </div>
                      </div>
                    )}
                  </li>
                )
              })}
            </ul>
          </>
        )}
      </div>
    </>
  )
}
