import type { ReactNode } from 'react'
import { Button } from './button'

export function StatusPanel({
  heading,
  children,
  kind = 'status',
  action,
}: {
  heading: string
  children?: ReactNode
  kind?: 'status' | 'alert'
  action?: () => void
}) {
  return (
    <div className="status-panel" role={kind}>
      <h2>{heading}</h2>
      {children && <p>{children}</p>}
      {action && (
        <Button type="button" variant="outline" onClick={action}>
          Try again
        </Button>
      )}
    </div>
  )
}
