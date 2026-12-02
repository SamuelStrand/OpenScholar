import { ChevronDown, SlidersHorizontal, X } from 'lucide-react'
import { useState, type ReactNode } from 'react'
import { Button } from '@/shared/ui/button'
import type { FilterOptions } from '@/features/opportunities/types'
import { educationLabels, fundingLabels } from '@/features/opportunities/utils/presentation'
import { filterNames, sorts, type CatalogParam, type FilterName } from './query'

type FiltersProps = {
  params: URLSearchParams
  options?: FilterOptions
  onChange: (name: CatalogParam, value: string) => void
  onClear: () => void
}

function optionLabel(name: FilterName, value: string, options?: FilterOptions) {
  switch (name) {
    case 'category':
      return options?.categories.find((category) => category.value === value)?.label ?? value
    case 'education_level':
      return educationLabels[value as keyof typeof educationLabels] ?? value
    case 'funding_type':
      return fundingLabels[value as keyof typeof fundingLabels] ?? value
    case 'deadline_from':
      return `From ${value.slice(0, 10)}`
    case 'deadline_to':
      return `Through ${value.slice(0, 10)}`
    case 'include_expired':
      return 'Includes expired'
    default:
      return value
  }
}

export function ActiveFilters({ params, options, onChange }: Omit<FiltersProps, 'onClear'>) {
  const active = (['q', ...filterNames] as const).filter((name) => params.has(name))
  if (active.length === 0) return null
  return (
    <div className="active-filters" aria-label="Active filters">
      {active.map((name) => {
        const value = params.get(name)!
        const label = name === 'q' ? `Search: ${value}` : optionLabel(name, value, options)
        return (
          <button
            className="active-filter"
            key={name}
            type="button"
            onClick={() => onChange(name, '')}
            aria-label={`Remove ${label}`}
          >
            <span>{label}</span>
            <X size={14} aria-hidden="true" />
          </button>
        )
      })}
    </div>
  )
}

function SelectField({
  label,
  value,
  onChange,
  children,
}: {
  label: string
  value: string
  onChange: (value: string) => void
  children: ReactNode
}) {
  return (
    <label className="field">
      <span>{label}</span>
      <span className="select-wrap">
        <select value={value} onChange={(event) => onChange(event.target.value)}>
          {children}
        </select>
        <ChevronDown size={15} aria-hidden="true" />
      </span>
    </label>
  )
}

export function CatalogSort({ params, onChange }: Pick<FiltersProps, 'params' | 'onChange'>) {
  return (
    <div className="sort-field">
      <SelectField
        label="Sort by"
        value={params.get('sort') ?? 'newest'}
        onChange={(value) => onChange('sort', value === 'newest' ? '' : value)}
      >
        {Object.entries(sorts).map(([value, label]) => (
          <option key={value} value={value}>
            {label}
          </option>
        ))}
      </SelectField>
    </div>
  )
}

export function CatalogFilters({ params, options, onChange, onClear }: FiltersProps) {
  const [expanded, setExpanded] = useState(false)
  const active = filterNames.some((name) => params.has(name)) || params.has('q')
  const fields = [
    {
      name: 'category',
      label: 'Category',
      empty: 'All categories',
      values: options?.categories ?? [],
    },
    {
      name: 'country',
      label: 'Country',
      empty: 'All countries',
      values: (options?.countries ?? []).map((value) => ({ value, label: value })),
    },
    {
      name: 'education_level',
      label: 'Education level',
      empty: 'All education levels',
      values: (options?.education_levels ?? []).map((value) => ({
        value,
        label: educationLabels[value],
      })),
    },
    {
      name: 'funding_type',
      label: 'Funding',
      empty: 'All funding types',
      values: (options?.funding_types ?? []).map((value) => ({
        value,
        label: fundingLabels[value],
      })),
    },
  ] as const

  return (
    <aside className="filters-panel" aria-label="Catalog filters" data-expanded={expanded}>
      <div className="filters-heading">
        <h2>
          <SlidersHorizontal size={18} aria-hidden="true" />
          Filters
        </h2>
        <button
          type="button"
          className="toggle-filters"
          aria-expanded={expanded}
          aria-controls="catalog-filter-fields"
          onClick={() => setExpanded(!expanded)}
        >
          <SlidersHorizontal size={18} aria-hidden="true" />
          Filters
          <ChevronDown size={15} aria-hidden="true" />
        </button>
        {active && (
          <Button type="button" variant="ghost" onClick={onClear}>
            Clear filters
          </Button>
        )}
      </div>
      <div id="catalog-filter-fields">
        <div className="filters-fields">
          {fields.map(({ name, label, empty, values }) => {
            const raw = params.get(name) ?? ''
            const value =
              values.find((option) => option.value.toLowerCase() === raw.toLowerCase())?.value ??
              raw
            return (
              <SelectField
                key={name}
                label={label}
                value={value}
                onChange={(next) => onChange(name, next)}
              >
                <option value="">{empty}</option>
                {value && !values.some((option) => option.value === value) && (
                  <option value={value}>{optionLabel(name, value, options)}</option>
                )}
                {values.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </SelectField>
            )
          })}
        </div>
        <details
          className="deadline-filters"
          key={String(params.has('deadline_from') || params.has('deadline_to'))}
          open={params.has('deadline_from') || params.has('deadline_to') || undefined}
        >
          <summary>
            Deadline range <ChevronDown size={15} aria-hidden="true" />
          </summary>
          <div className="date-fields">
            {(['deadline_from', 'deadline_to'] as const).map((name) => (
              <label className="field" key={name}>
                <span>{name === 'deadline_from' ? 'From (UTC)' : 'Through (UTC)'}</span>
                <input
                  type="date"
                  value={params.get(name)?.slice(0, 10) ?? ''}
                  onChange={(event) => {
                    const date = event.target.value
                    onChange(
                      name,
                      date
                        ? `${date}T${name === 'deadline_from' ? '00:00:00' : '23:59:59.999999'}Z`
                        : '',
                    )
                  }}
                />
              </label>
            ))}
          </div>
        </details>
        <label className="checkbox-field">
          <input
            type="checkbox"
            checked={params.has('include_expired')}
            onChange={(event) => onChange('include_expired', event.target.checked ? 'true' : '')}
          />
          Include expired
        </label>
      </div>
    </aside>
  )
}
