import { screen } from '@testing-library/react'
import { expect, test } from 'vitest'
import { OpenDataPage } from '@/pages/OpenDataPage'
import { renderRoute } from './helpers'

test('offers CSV and JSON downloads with licensing information', async () => {
  renderRoute(<OpenDataPage />, '/open-data', () =>
    Response.json({ published: 32, available: 30, verified: 2, demo: 24, countries: 9 }),
  )
  expect(screen.getByRole('link', { name: /Download CSV/ })).toHaveAttribute(
    'href',
    '/api/v1/export/csv',
  )
  expect(screen.getByRole('link', { name: /Download JSON/ })).toHaveAttribute(
    'href',
    '/api/v1/export/json',
  )
  expect(screen.getByRole('link', { name: 'CC0 1.0 Universal' })).toBeInTheDocument()
  expect(await screen.findByText(/32 published listings: 2 verified, 24 demo/)).toBeInTheDocument()
})
