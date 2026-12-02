import React from 'react'
import { useNavigate } from 'react-router-dom'
import { Download, ExternalLink, Trash2 } from 'lucide-react'
import { Button } from '../../components/common/Button'
import { resolveDocumentFileUrl } from '../../services/document.api'
import { MEDIUM_LABELS, PAPER_TYPE_LABELS, normalizeResourceType } from './constants'

export function DocumentCard({
  item,
  type = 'paper',
  layout = 'grid',
  onDelete = null,
  showPublicActions = false,
}) {
  const navigate = useNavigate()
  const routeType = normalizeResourceType(type)
  const detailPath = `/resources/${routeType}/${item.id}`

  const downloadUrl = resolveDocumentFileUrl(item, 'download')
  const previewUrl = resolveDocumentFileUrl(item, 'preview')

  const openUrl = (e, url) => {
    e.stopPropagation()
    if (url) {
      window.open(url, '_blank', 'noopener,noreferrer')
    }
  }

  return (
    <div
      onClick={() => navigate(detailPath)}
      className={`bg-card border border-border rounded-lg p-4 hover:shadow-lg hover:border-amber-500 transition-all cursor-pointer ${
        layout === 'list' ? 'flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4' : ''
      }`}
    >
      <div className={layout === 'list' ? 'flex-1 space-y-2' : 'space-y-4'}>
        <div className={layout === 'list' ? '' : 'border p-4 rounded-lg'}>
          <div className={layout === 'list' ? 'mb-2' : 'mb-4'}>
            <h3 className="text-lg font-semibold text-foreground line-clamp-2">{item.title}</h3>
            {item.description && (
              <p className="text-sm text-muted-foreground line-clamp-2 mt-1">
                {item.description}
              </p>
            )}
          </div>

          <div className="flex flex-wrap gap-2 items-center">
            {item.grade_name && (
              <span className="px-2.5 py-0.5 bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 rounded-full text-xs font-medium">
                {item.grade_name}
              </span>
            )}
            {item.subject_name && (
              <span className="px-2.5 py-0.5 bg-indigo-100 dark:bg-indigo-900/30 text-indigo-800 dark:text-indigo-200 rounded-full text-xs font-medium">
                {item.subject_name}
              </span>
            )}
            {item.paper_type && (
              <span className="px-2.5 py-0.5 bg-amber-100 dark:bg-amber-900/30 text-amber-800 dark:text-amber-200 rounded-full text-xs font-medium">
                {PAPER_TYPE_LABELS[item.paper_type] || item.paper_type}
              </span>
            )}
            {item.medium && (
              <span className="px-2.5 py-0.5 bg-emerald-100 dark:bg-emerald-900/30 text-emerald-800 dark:text-emerald-200 rounded-full text-xs font-medium">
                {MEDIUM_LABELS[item.medium] || item.medium}
              </span>
            )}
            {item.exam_year && (
              <span className="px-2.5 py-0.5 bg-blue-100 dark:bg-blue-900/30 text-blue-800 dark:text-blue-200 rounded-full text-xs font-medium">
                {item.exam_year}
              </span>
            )}
            {item.part && (
              <span className="px-2.5 py-0.5 bg-purple-100 dark:bg-purple-900/30 text-purple-800 dark:text-purple-200 rounded-full text-xs font-medium">
                {item.part}
              </span>
            )}
            {item.lesson && (
              <span className="px-2.5 py-0.5 bg-green-100 dark:bg-green-900/30 text-green-800 dark:text-green-200 rounded-full text-xs font-medium">
                {item.lesson}
              </span>
            )}
          </div>
        </div>
      </div>

      <div
        className={
          layout === 'list'
            ? 'flex items-center gap-3 sm:pl-4'
            : 'flex items-center justify-between pt-4 mt-4 border-t border-border'
        }
      >
        <div className="text-xs text-muted-foreground">
          {new Date(item.created_at).toLocaleDateString()}
        </div>

        <div className="flex gap-2">
          {showPublicActions && (
            <>
              <Button
                variant="outline"
                size="sm"
                onClick={(e) => openUrl(e, downloadUrl)}
                aria-label={`Download ${item.title}`}
                className="text-sm border text-muted-foreground rounded-lg"
              >
                <Download className="w-4 h-4" />
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={(e) => openUrl(e, previewUrl)}
                aria-label={`Preview ${item.title}`}
                className="text-sm border text-muted-foreground rounded-lg"
              >
                <ExternalLink className="w-4 h-4" />
              </Button>
            </>
          )}

          {onDelete && (
            <>
              <Button
                variant="outline"
                size="sm"
                onClick={(e) => {
                  e.stopPropagation()
                  navigate(detailPath)
                }}
                className="text-sm border text-muted-foreground rounded-lg hover:text-foreground"
              >
                View
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={(e) => {
                  e.stopPropagation()
                  onDelete(item.id)
                }}
                aria-label={`Delete ${item.title}`}
                className="text-sm border text-red-600 dark:text-red-400 rounded-lg hover:bg-red-50 dark:hover:bg-red-900/20"
              >
                <Trash2 className="w-4 h-4" />
              </Button>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
