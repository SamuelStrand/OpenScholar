import { cleanup, render, screen, within } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { expect, test } from 'vitest'
import { AppLayout } from '@/shared/layouts/AppLayout'

test('offers keyboard access to the main content and catalog navigation', () => {
  const router = createMemoryRouter([
    {
      element: <AppLayout />,
      children: [{ index: true, element: <h1>Explore opportunities</h1> }],
    },
  ])
  render(<RouterProvider router={router} />)
  expect(screen.getByRole('link', { name: 'Skip to content' })).toHaveAttribute('href', '#main')
  expect(screen.getByRole('main')).toContainElement(screen.getByRole('heading', { level: 1 }))
  expect(screen.getByRole('link', { name: 'Explore' })).toHaveAttribute('aria-current', 'page')
  const nav = screen.getByRole('navigation', { name: 'Main navigation' })
  for (const name of ['Deadlines', 'Saved', 'Suggest', 'Open data']) {
    expect(within(nav).getByRole('link', { name })).toBeInTheDocument()
  }
  cleanup()
})
