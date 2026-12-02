import { createBrowserRouter, Link } from 'react-router'
import { AboutPage } from '@/pages/AboutPage'
import { CatalogPage } from '@/pages/CatalogPage'
import { DeadlinesPage } from '@/pages/DeadlinesPage'
import { NotFoundPage } from '@/pages/NotFoundPage'
import { OpenDataPage } from '@/pages/OpenDataPage'
import { OpportunityDetailsPage } from '@/pages/OpportunityDetailsPage'
import { SavedPage } from '@/pages/SavedPage'
import { SubmitPage } from '@/pages/SubmitPage'
import { useDocumentTitle } from '@/shared/hooks/useDocumentTitle'
import { AppLayout } from '@/shared/layouts/AppLayout'
import { Button } from '@/shared/ui/button'
import '../styles/catalog.css'
import '../styles/details.css'
import '../styles/community.css'

function RouteError() {
  useDocumentTitle('Page unavailable')
  return (
    <section className="shell page-space missing-page" role="alert">
      <h1>Page unavailable</h1>
      <p>Something interrupted this page. Try returning to the catalog.</p>
      <Button asChild variant="outline"><Link to="/">Browse opportunities</Link></Button>
    </section>
  )
}

export const router = createBrowserRouter([
  {
    element: <AppLayout />,
    children: [
      {
        errorElement: <RouteError />,
        children: [
          { index: true, element: <CatalogPage /> },
          { path: 'opportunities', element: <CatalogPage /> },
          { path: 'opportunities/:slug', element: <OpportunityDetailsPage /> },
          { path: 'deadlines', element: <DeadlinesPage /> },
          { path: 'saved', element: <SavedPage /> },
          { path: 'submit', element: <SubmitPage /> },
          { path: 'open-data', element: <OpenDataPage /> },
          { path: 'about', element: <AboutPage /> },
          { path: '*', element: <NotFoundPage /> },
        ],
      },
    ],
  },
])
