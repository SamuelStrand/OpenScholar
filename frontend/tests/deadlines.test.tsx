import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test } from 'vitest'
import { monthGrid, monthWindow, parseMonth, shiftMonth } from '@/features/deadlines/calendar'
import type { DeadlineCalendar } from '@/features/opportunities/types'
import { DeadlinesPage } from '@/pages/DeadlinesPage'
import { renderRoute, sample } from './helpers'

test('month helpers use UTC windows and Monday-first weeks', () => {
  expect(parseMonth('2027-03')).toEqual({ year: 2027, month: 3 })
  expect(parseMonth('2027-13', new Date('2026-12-02T00:00:00Z'))).toEqual({
    year: 2026,
    month: 12,
  })
  expect(shiftMonth({ year: 2026, month: 12 }, 1)).toEqual({ year: 2027, month: 1 })
  expect(monthWindow({ year: 2027, month: 3 })).toEqual({
    start: '2027-03-01T00:00:00.000Z',
    end: '2027-04-01T00:00:00.000Z',
  })
  const weeks = monthGrid({ year: 2027, month: 3 })
  expect(weeks[0][0]).toBe('2027-03-01') // March 1, 2027 is a Monday
  expect(weeks.flat().filter(Boolean)).toHaveLength(31)
})

test('calendar lists fixed deadlines by day and rolling programs separately', async () => {
  const rolling = { ...sample, id: 'r', slug: 'rolling-fellowship', title: 'Rolling Fellowship', deadline: null, is_rolling: true, deadline_status: 'rolling' as const }
  const requested: string[] = []
  const { router } = renderRoute(<DeadlinesPage />, '/deadlines?month=2027-03', (url) => {
    requested.push(url.search)
    const body: DeadlineCalendar = {
      start: url.searchParams.get('start')!,
      end: url.searchParams.get('end')!,
      fixed: url.searchParams.get('start')!.startsWith('2027-03') ? [sample] : [],
      rolling: [rolling],
      truncated: false,
    }
    return Response.json(body)
  })

  expect(await screen.findByRole('heading', { name: 'March 2027' })).toBeInTheDocument()
  expect(requested[0]).toContain('start=2027-03-01T00%3A00%3A00.000Z')
  expect(requested[0]).toContain('end=2027-04-01T00%3A00%3A00.000Z')
  expect(await screen.findByRole('link', { name: 'Friday, March 12: 1 deadline' })).toHaveAttribute(
    'href',
    '#day-2027-03-12',
  )
  const agenda = screen.getByRole('list', { name: 'Deadlines in March 2027' })
  expect(within(agenda).getByRole('link', { name: sample.title })).toBeInTheDocument()
  const rollingPanel = screen.getByRole('complementary', { name: 'Rolling applications' })
  expect(within(rollingPanel).getByRole('link', { name: 'Rolling Fellowship' })).toBeInTheDocument()

  await userEvent.click(screen.getByRole('button', { name: 'Next month' }))
  expect(await screen.findByRole('heading', { name: 'April 2027' })).toBeInTheDocument()
  expect(router.state.location.search).toBe('?month=2027-04')
  expect(await screen.findByRole('heading', { name: 'No upcoming deadlines in April 2027' })).toBeInTheDocument()
})
