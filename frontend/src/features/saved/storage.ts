/**
 * Saved listings live only in this browser. The stored value is versioned so the format can
 * change later without breaking older saves. Slugs are the stable public identifiers.
 */
export const SAVED_KEY = 'openscholar:saved'
export const MAX_SAVED = 100
const SLUG = /^[a-z0-9]+(-[a-z0-9]+)*$/

type SavedState = { version: 1; slugs: string[] }
type Listener = () => void

const listeners = new Set<Listener>()
let cache: { raw: string | null; slugs: string[] } | null = null

function storage(): Storage | null {
  try {
    return window.localStorage
  } catch {
    return null
  }
}

export function parseSaved(raw: string | null): string[] {
  if (!raw) return []
  try {
    const value = JSON.parse(raw) as Partial<SavedState>
    if (value?.version !== 1 || !Array.isArray(value.slugs)) return []
    const valid = value.slugs.filter(
      (slug): slug is string => typeof slug === 'string' && slug.length <= 160 && SLUG.test(slug),
    )
    return [...new Set(valid)].slice(0, MAX_SAVED)
  } catch {
    return []
  }
}

export function readSaved(): string[] {
  const raw = storage()?.getItem(SAVED_KEY) ?? null
  if (cache?.raw !== raw) cache = { raw, slugs: parseSaved(raw) }
  return cache.slugs
}

function writeSaved(slugs: string[]) {
  const state: SavedState = { version: 1, slugs: slugs.slice(0, MAX_SAVED) }
  try {
    storage()?.setItem(SAVED_KEY, JSON.stringify(state))
  } catch {
    // Storage can be full or disabled. Saving is a convenience, so the page keeps working.
  }
  listeners.forEach((listener) => listener())
}

export function toggleSaved(slug: string): boolean {
  const current = readSaved()
  const saved = current.includes(slug)
  if (saved) writeSaved(current.filter((item) => item !== slug))
  else if (current.length < MAX_SAVED) writeSaved([slug, ...current])
  else return false
  return !saved
}

export function removeSaved(slug: string) {
  writeSaved(readSaved().filter((item) => item !== slug))
}

export function clearSaved() {
  writeSaved([])
}

export function subscribeSaved(listener: Listener) {
  listeners.add(listener)
  const onStorage = (event: StorageEvent) => {
    if (event.key === null || event.key === SAVED_KEY) listener()
  }
  window.addEventListener('storage', onStorage)
  return () => {
    listeners.delete(listener)
    window.removeEventListener('storage', onStorage)
  }
}
