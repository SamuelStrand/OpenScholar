import { Bookmark, BookmarkCheck } from 'lucide-react'
import { cn } from '@/shared/utils/cn'
import { MAX_SAVED, toggleSaved } from './storage'
import { useSavedSlugs } from './useSaved'

export function SaveButton({
  slug,
  title,
  compact = false,
}: {
  slug: string
  title: string
  compact?: boolean
}) {
  const slugs = useSavedSlugs()
  const saved = slugs.includes(slug)
  const full = slugs.length >= MAX_SAVED
  const label = saved ? `Remove ${title} from saved` : `Save ${title}`
  return (
    <button
      type="button"
      className={cn('save-button', compact && 'save-button-compact')}
      aria-pressed={saved}
      aria-label={compact ? label : undefined}
      title={!saved && full ? `You can save up to ${MAX_SAVED} listings` : label}
      disabled={!saved && full}
      onClick={() => toggleSaved(slug)}
    >
      {saved ? (
        <BookmarkCheck size={18} aria-hidden="true" />
      ) : (
        <Bookmark size={18} aria-hidden="true" />
      )}
      {!compact && <span>{saved ? 'Saved' : 'Save'}</span>}
    </button>
  )
}
