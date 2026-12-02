import { createBrowserRouter } from 'react-router'
import { AppLayout } from '@/shared/layouts/AppLayout'

export const router = createBrowserRouter([
  { element: <AppLayout />, children: [
    { index: true, element: <div className="shell"><h1>Explore opportunities</h1></div> },
    { path: 'about', element: <div className="shell"><h1>About OpenScholar</h1></div> },
  ] },
])
