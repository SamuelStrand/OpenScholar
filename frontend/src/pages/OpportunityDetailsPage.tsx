import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, ArrowUpRight, CalendarDays, GraduationCap, MapPin, Wallet } from 'lucide-react'
import { Link, useLocation, useParams } from 'react-router'
import { opportunityQuery } from '@/features/opportunities/api/queries'
import { OpportunityBadges } from '@/features/opportunities/components/OpportunityCard'
import {
  deadlineLabel,
  educationLabels,
  formatDate,
  fundingLabels,
  safeExternalUrl,
} from '@/features/opportunities/utils/presentation'
import { SaveButton } from '@/features/saved/SaveButton'
import { ApiError } from '@/shared/api/client'
import { useDocumentTitle } from '@/shared/hooks/useDocumentTitle'
import { Button } from '@/shared/ui/button'
import { StatusPanel } from '@/shared/ui/status-panel'
import { NotFoundPage } from './NotFoundPage'

export function OpportunityDetailsPage() {
  const { slug = '' } = useParams()
  const { state } = useLocation()
  const validSlug = /^[a-z0-9]+(-[a-z0-9]+)*$/.test(slug) && slug.length <= 160
  const query = useQuery({ ...opportunityQuery(slug), enabled: validSlug })
  const item = query.data
  const missing = !validSlug || (query.error instanceof ApiError && query.error.status === 404)
  useDocumentTitle(missing ? 'Opportunity not found' : (item?.title ?? 'Opportunity details'))
  if (missing) {
    return <NotFoundPage opportunity />
  }

  const previous =
    typeof state?.catalogUrl === 'string' && /^\/(?:opportunities|saved|deadlines)?(?:\?|$)/.test(state.catalogUrl)
      ? state.catalogUrl
      : '/'
  const back = (
    <Link className="back-link" to={previous}>
      <ArrowLeft size={17} aria-hidden="true" />
      Back to opportunities
    </Link>
  )
  if (!item)
    return (
      <div className="shell page-space">
        {back}
        {query.isPending ? (
          <StatusPanel heading="Loading opportunity">
            Retrieving the opportunity details.
          </StatusPanel>
        ) : (
          <StatusPanel
            kind="alert"
            heading="Could not load opportunity"
            action={() => void query.refetch()}
          >
            {query.error?.message}
          </StatusPanel>
        )}
      </div>
    )

  const application = safeExternalUrl(item.application_url)
  const source = safeExternalUrl(item.source_url)

  return (
    <>
      <section className="details-intro">
        <div className="shell intro-content">
          {back}
          <OpportunityBadges item={item} />
          <h1>{item.title}</h1>
          <p>{item.organization}</p>
          <div className="intro-actions">
            <SaveButton slug={item.slug} title={item.title} />
          </div>
        </div>
      </section>
      <div className="shell details-layout">
        <div className="reading-content">
          {item.is_demo && (
            <p className="demo-notice">
              This synthetic listing demonstrates the catalog. Its links open example pages.
            </p>
          )}
          <section>
            <h2>About the opportunity</h2>
            <p>{item.description}</p>
          </section>
          <section>
            <h2>Eligibility</h2>
            <p>{item.eligibility}</p>
          </section>
          <section>
            <h2>Funding</h2>
            <p>{item.funding_details}</p>
          </section>
        </div>
        <aside className="summary-panel" aria-label="Opportunity summary">
          <h2>At a glance</h2>
          <dl>
            <div>
              <dt>
                <MapPin size={17} aria-hidden="true" />
                Country
              </dt>
              <dd>{item.country}</dd>
            </div>
            <div>
              <dt>
                <GraduationCap size={17} aria-hidden="true" />
                Education level
              </dt>
              <dd>{educationLabels[item.education_level]}</dd>
            </div>
            <div>
              <dt>
                <Wallet size={17} aria-hidden="true" />
                Funding type
              </dt>
              <dd>{fundingLabels[item.funding_type]}</dd>
            </div>
            <div>
              <dt>
                <CalendarDays size={17} aria-hidden="true" />
                Application deadline
              </dt>
              <dd>{deadlineLabel(item.deadline_status, item.deadline, true)}</dd>
            </div>
          </dl>
          {application && (
            <Button asChild>
              <a href={application.href} target="_blank" rel="noopener noreferrer">
                {item.is_demo ? 'View example application' : 'Official application'}
                <ArrowUpRight size={17} aria-hidden="true" />
              </a>
            </Button>
          )}
          <div className="source-details">
            <h3>{item.is_demo ? 'Example source' : 'Official source'}</h3>
            {source && (
              <a href={source.href} target="_blank" rel="noopener noreferrer">
                {source.hostname}
                <ArrowUpRight size={15} aria-hidden="true" />
              </a>
            )}
            <p>
              {item.last_verified_at
                ? `Last verified ${formatDate(item.last_verified_at)} (UTC)`
                : 'Source verification pending.'}
            </p>
          </div>
        </aside>
      </div>
    </>
  )
}
