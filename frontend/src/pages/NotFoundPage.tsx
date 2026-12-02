import { ArrowLeft } from 'lucide-react'
import { Link } from 'react-router'
import { useDocumentTitle } from '@/shared/hooks/useDocumentTitle'
import { Button } from '@/shared/ui/button'

export function NotFoundPage({ opportunity = false }: { opportunity?: boolean }) {
  const title = opportunity ? 'Opportunity not found' : 'Page not found'
  useDocumentTitle(title)
  return (
    <section className="shell page-space missing-page">
      <h1>{title}</h1>
      <p>
        {opportunity
          ? 'This listing may have moved or is no longer published.'
          : 'Check the address or return to the catalog to keep exploring.'}
      </p>
      <Button asChild variant="outline">
        <Link to="/">
          <ArrowLeft size={17} aria-hidden="true" />
          Browse opportunities
        </Link>
      </Button>
    </section>
  )
}
