import { act, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, test } from 'vitest'
import { SaveButton } from '@/features/saved/SaveButton'
import { parseSaved, readSaved, SAVED_KEY, toggleSaved } from '@/features/saved/storage'
import { SavedPage } from '@/pages/SavedPage'
import { renderRoute, sample } from './helpers'

afterEach(() => localStorage.clear())

test('stored saves are versioned, validated and de-duplicated', () => {
  expect(parseSaved(null)).toEqual([])
  expect(parseSaved('not json')).toEqual([])
  expect(parseSaved(JSON.stringify({ version: 2, slugs: ['a'] }))).toEqual([])
  expect(
    parseSaved(JSON.stringify({ version: 1, slugs: ['a-b', 'a-b', 'Bad Slug', 7, '../x'] })),
  ).toEqual(['a-b'])

  expect(toggleSaved('first')).toBe(true)
  expect(toggleSaved('second')).toBe(true)
  expect(JSON.parse(localStorage.getItem(SAVED_KEY)!)).toEqual({
    version: 1,
    slugs: ['second', 'first'],
  })
  expect(toggleSaved('first')).toBe(false)
  expect(readSaved()).toEqual(['second'])
})

test('save button toggles state and stays in sync', async () => {
  renderRoute(<SaveButton slug={sample.slug} title={sample.title} />, '/', () =>
    Response.json({}),
  )
  const button = screen.getByRole('button', { name: 'Save' })
  expect(button).toHaveAttribute('aria-pressed', 'false')
  await userEvent.click(button)
  expect(screen.getByRole('button', { name: 'Saved' })).toHaveAttribute('aria-pressed', 'true')
  expect(readSaved()).toEqual([sample.slug])
  act(() => void toggleSaved(sample.slug))
  expect(screen.getByRole('button', { name: 'Save' })).toBeInTheDocument()
})

test('saved page resolves listings and handles withdrawn ones', async () => {
  localStorage.setItem(
    SAVED_KEY,
    JSON.stringify({ version: 1, slugs: [sample.slug, 'withdrawn-grant'] }),
  )
  renderRoute(<SavedPage />, '/saved', (url) =>
    url.pathname.endsWith(sample.slug)
      ? Response.json(sample)
      : Response.json({ error: { code: 'opportunity_not_found', message: 'Missing' } }, { status: 404 }),
  )
  expect(await screen.findByRole('link', { name: /Steppe Research Grant/ })).toHaveAttribute(
    'href',
    `/opportunities/${sample.slug}`,
  )
  const missing = await screen.findByText('Listing no longer available')
  const card = missing.closest('div')!
  await userEvent.click(within(card).getByRole('button', { name: 'Remove' }))
  expect(readSaved()).toEqual([sample.slug])
  expect(screen.getByRole('heading', { name: '1 saved listing' })).toBeInTheDocument()

  await userEvent.click(screen.getByRole('button', { name: 'Clear all' }))
  expect(await screen.findByRole('heading', { name: 'Nothing saved yet' })).toBeInTheDocument()
})
