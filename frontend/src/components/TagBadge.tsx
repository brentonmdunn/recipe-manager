import type { Tag } from '../api/types'

interface Props {
  tag: Tag
  onRemove?: () => void
}

export function TagBadge({ tag, onRemove }: Props) {
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-violet-100 text-violet-800 dark:bg-violet-900/40 dark:text-violet-300">
      {tag.name}
      {onRemove && (
        <button onClick={onRemove} className="ml-0.5 hover:text-violet-600 leading-none">&times;</button>
      )}
    </span>
  )
}
