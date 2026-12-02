import { useQuery } from '@tanstack/react-query'
import { ArrowLeft, ArrowRight, CalendarClock } from 'lucide-react'
import { Link, useSearchParams } from 'react-router'
import {
  dayKey,
  dayLabel,
  formatMonthParam,
  monthGrid,
  monthLabel,
  monthWindow,
  parseMonth,
  shiftMonth,
} from '@/features/deadlines/calendar'
import { deadlinesQuery } from '@/features/opportunities/api/queries'
import { OpportunityBadges } from '@/features/opportunities/components/OpportunityCard'
import type { Opportunity } from '@/features/opportunities/types'
import { SaveButton } from '@/features/saved/SaveButton'
import { useDocumentTitle } from '@/shared/hooks/useDocumentTitle'
import { Button } from '@/shared/ui/button'
import { StatusPanel } from '@/shared/ui/status-panel'

const weekdays = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
const time = new Intl.DateTimeFormat('en', { timeStyle: 'short', timeZone: 'UTC' })

function DeadlineRow({ item, backUrl }: { item: Opportunity; backUrl: string }) {
  return (
    <li className="deadline-row">
      <div>
        <Link to={`/opportunities/${item.slug}`} state={{ catalogUrl: backUrl }}>
          {item.title}
        </Link>
        <p className="organization">
          {item.organization} · {item.country}
          {item.deadline && ` · ${time.format(new Date(item.deadline))} UTC`}
        </p>
        <OpportunityBadges item={item} />
      </div>
      <SaveButton slug={item.slug} title={item.title} compact />
    </li>
  )
}

export function DeadlinesPage() {
  useDocumentTitle('Deadline calendar')
  const [params, setParams] = useSearchParams()
  const month = parseMonth(params.get('month'))
  const { start, end } = monthWindow(month)
  const query = useQuery(deadlinesQuery(start, end))
  const go = (delta: number) =>
    setParams({ month: formatMonthParam(shiftMonth(month, delta)) }, { preventScrollReset: true })

  const byDay = new Map<string, Opportunity[]>()
  for (const item of query.data?.fixed ?? []) {
    const key = dayKey(item.deadline!)
    byDay.set(key, [...(byDay.get(key) ?? []), item])
  }
  const today = new Date().toISOString().slice(0, 10)
  const label = monthLabel(month)
  const backUrl = `/deadlines?month=${formatMonthParam(month)}`

  return (
    <>
      <section className="details-intro">
        <div className="shell intro-content">
          <h1>Deadline calendar</h1>
          <p>
            Upcoming fixed deadlines by month, shown in UTC. Rolling programs are listed separately
            because they accept applications at any time.
          </p>
        </div>
      </section>
      <div className="shell page-space deadlines-layout">
        <section aria-labelledby="month-title">
          <div className="month-nav">
            <Button type="button" variant="outline" onClick={() => go(-1)}>
              <ArrowLeft size={17} aria-hidden="true" />
              <span className="sr-only">Previous month</span>
            </Button>
            <h2 id="month-title" aria-live="polite">
              {label}
            </h2>
            <Button type="button" variant="outline" onClick={() => go(1)}>
              <span className="sr-only">Next month</span>
              <ArrowRight size={17} aria-hidden="true" />
            </Button>
          </div>
          <table className="month-grid">
            <caption className="sr-only">Deadlines in {label}, UTC</caption>
            <thead>
              <tr>
                {weekdays.map((day) => (
                  <th key={day} scope="col">
                    {day}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {monthGrid(month).map((week, index) => (
                <tr key={index}>
                  {week.map((key, column) =>
                    key ? (
                      <td key={key} className={key === today ? 'is-today' : undefined}>
                        {byDay.has(key) ? (
                          <a
                            href={`#day-${key}`}
                            aria-label={`${dayLabel(key)}: ${byDay.get(key)!.length} ${byDay.get(key)!.length === 1 ? 'deadline' : 'deadlines'}`}
                          >
                            <span>{Number(key.slice(8))}</span>
                            <span className="deadline-dot">{byDay.get(key)!.length}</span>
                          </a>
                        ) : (
                          <span>{Number(key.slice(8))}</span>
                        )}
                      </td>
                    ) : (
                      <td key={`empty-${column}`} aria-hidden="true" />
                    ),
                  )}
                </tr>
              ))}
            </tbody>
          </table>

          {query.isPending && <StatusPanel heading="Loading deadlines" />}
          {query.isError && (
            <StatusPanel
              kind="alert"
              heading="Could not load deadlines"
              action={() => void query.refetch()}
            >
              {query.error.message}
            </StatusPanel>
          )}
          {query.data && byDay.size === 0 && (
            <StatusPanel heading={`No upcoming deadlines in ${label}`}>
              Try the next month or browse rolling programs.
            </StatusPanel>
          )}
          {byDay.size > 0 && (
            <ol className="agenda" aria-label={`Deadlines in ${label}`}>
              {[...byDay].map(([key, items]) => (
                <li key={key} id={`day-${key}`} tabIndex={-1}>
                  <h3>{dayLabel(key)}</h3>
                  <ul>
                    {items.map((item) => (
                      <DeadlineRow key={item.id} item={item} backUrl={backUrl} />
                    ))}
                  </ul>
                </li>
              ))}
            </ol>
          )}
          {query.data?.truncated && (
            <p className="hint">Showing the first 500 entries. Narrow the catalog filters.</p>
          )}
        </section>
        <aside className="summary-panel rolling-panel" aria-labelledby="rolling-title">
          <h2 id="rolling-title">
            <CalendarClock size={19} aria-hidden="true" />
            Rolling applications
          </h2>
          {query.data && query.data.rolling.length === 0 && (
            <p className="hint">No rolling programs are published right now.</p>
          )}
          <ul>
            {query.data?.rolling.map((item) => (
              <DeadlineRow key={item.id} item={item} backUrl={backUrl} />
            ))}
          </ul>
        </aside>
      </div>
    </>
  )
}
