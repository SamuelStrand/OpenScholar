import { useQuery } from '@tanstack/react-query'
import { Download, FileJson, FileSpreadsheet } from 'lucide-react'
import { statsQuery } from '@/features/opportunities/api/queries'
import { useDocumentTitle } from '@/shared/hooks/useDocumentTitle'
import { Button } from '@/shared/ui/button'

const REPOSITORY = 'https://github.com/SamuelStrand/OpenScholar'

const fields: [string, string][] = [
  ['id, slug', 'Stable UUID and URL identifier'],
  ['title, organization, description', 'Original short summary written by contributors'],
  ['category, country, education_level, funding_type', 'Catalog facets as fixed values'],
  ['funding_details, eligibility', 'Paraphrased conditions. Always confirm on the source'],
  ['application_url, source_url', 'Official pages that the listing is based on'],
  ['deadline, is_rolling, deadline_status', 'UTC deadline, rolling flag and upcoming/expired/rolling/unknown'],
  ['verification_status, last_verified_at', 'Whether and when a maintainer checked the source'],
  ['is_demo', 'True for synthetic example listings'],
]

export function OpenDataPage() {
  useDocumentTitle('Open data')
  const stats = useQuery(statsQuery)
  return (
    <>
      <section className="details-intro">
        <div className="shell intro-content">
          <h1>Open data</h1>
          <p>
            Download the full public catalog to analyse it, translate it or build your own tools.
            No account or API key is needed.
          </p>
        </div>
      </section>
      <article className="shell page-space reading-content open-data">
        <section aria-labelledby="downloads-title">
          <h2 id="downloads-title">Downloads</h2>
          <p>
            Each file contains every published listing, including expired ones, with the export
            date.
            {stats.data &&
              ` The catalog currently has ${stats.data.published} published listings: ${stats.data.verified} verified, ${stats.data.demo} demo.`}
          </p>
          <div className="download-row">
            <Button asChild>
              <a href="/api/v1/export/csv" download>
                <FileSpreadsheet size={18} aria-hidden="true" />
                Download CSV
                <Download size={16} aria-hidden="true" />
              </a>
            </Button>
            <Button asChild variant="outline">
              <a href="/api/v1/export/json" download>
                <FileJson size={18} aria-hidden="true" />
                Download JSON
                <Download size={16} aria-hidden="true" />
              </a>
            </Button>
          </div>
        </section>
        <section>
          <h2>License and attribution</h2>
          <p>
            Original OpenScholar metadata is dedicated to the public domain under CC0 1.0. You can
            reuse it for any purpose without asking. We appreciate a credit to “OpenScholar
            contributors” and a link back. Official pages linked from each record belong to their
            organizers and keep their own terms. The application code is MIT licensed.
          </p>
          <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0 Universal</a>
        </section>
        <section>
          <h2>What the files contain</h2>
          <div className="table-scroll">
            <table className="schema-table">
              <thead>
                <tr>
                  <th scope="col">Fields</th>
                  <th scope="col">Meaning</th>
                </tr>
              </thead>
              <tbody>
                {fields.map(([name, meaning]) => (
                  <tr key={name}>
                    <td>
                      <code>{name}</code>
                    </td>
                    <td>{meaning}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p>
            The JSON file adds a <code>metadata</code> block with the export date, record count,
            license and attribution. The CSV file is UTF-8 and sends the same details in its{' '}
            <code>Link</code> and <code>X-Export-Date</code> headers. Cells that start with{' '}
            <code>=</code>, <code>+</code>, <code>-</code> or <code>@</code> are prefixed with an
            apostrophe so spreadsheets do not run them as formulas.
          </p>
        </section>
        <section>
          <h2>Privacy</h2>
          <p>
            Exports never include suggestion emails, moderation notes, pending suggestions or
            unpublished listings.
          </p>
        </section>
        <section>
          <h2>API</h2>
          <p>
            The same data is available page by page from the public REST API under{' '}
            <code>/api/v1</code>. The OpenAPI description is published in the repository.
          </p>
          <a href={`${REPOSITORY}/blob/main/docs/API.md`}>API reference</a>
        </section>
      </article>
    </>
  )
}
