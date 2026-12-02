import { createBrowserRouter } from 'react-router'
import { CatalogPage } from '@/pages/CatalogPage'
import { AppLayout } from '@/shared/layouts/AppLayout'
import '../styles/catalog.css'

export const router = createBrowserRouter([
  { element: <AppLayout />, children: [
    { index: true, element: <CatalogPage /> },
    { path: 'opportunities', element: <CatalogPage /> },
    { path: 'about', element: <div className="shell"><h1>About OpenScholar</h1></div> },
  ] },
])
