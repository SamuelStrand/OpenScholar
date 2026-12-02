import { useSyncExternalStore } from 'react'
import { readSaved, subscribeSaved } from './storage'

const serverSnapshot: string[] = []

export function useSavedSlugs(): string[] {
  return useSyncExternalStore(subscribeSaved, readSaved, () => serverSnapshot)
}
