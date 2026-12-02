import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  Download,
  ExternalLink,
  ArrowLeft,
  Calendar,
  FileText,
  Tag,
  Share2,
  BookOpen,
  Clock,
} from 'lucide-react'
import { Button } from '../components/common/Button'
import {
  getDocumentByTypeAndId,
  paperAPI,
  resolveDocumentFileUrl,
  studyNoteAPI,
  textbookAPI,
} from '../services/document.api'
import {
  extractGoogleDriveId,
  MEDIUM_LABELS,
  PAPER_TYPE_LABELS,
  normalizeResourceType,
} from '../features/papers/constants'

export const Paper = () => {
  const { id, type } = useParams()
  const resourceType = normalizeResourceType(type || 'papers')
  const navigate = useNavigate()

  const [documentItem, setDocumentItem] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [relatedItems, setRelatedItems] = useState([])
  const [recentItems, setRecentItems] = useState([])

  useEffect(() => {
    loadDocument()
  }, [id, resourceType])

  useEffect(() => {
    if (documentItem) {
      loadRelatedAndRecent()
    }
  }, [documentItem])

  const loadDocument = async () => {
    setLoading(true)
    try {
      const response = await getDocumentByTypeAndId(resourceType, id)
      setDocumentItem(response)
      setError(null)
    } catch (err) {
      setError(err.message || 'Failed to load document details')
    } finally {
      setLoading(false)
    }
  }

  const loadRelatedAndRecent = async () => {
    try {
      const fetcher =
        resourceType === 'textbooks'
          ? textbookAPI
          : resourceType === 'notes'
          ? studyNoteAPI
          : paperAPI

      if (documentItem.subject_id && documentItem.grade_id) {
        const related = await fetcher.getAll(documentItem.grade_id, documentItem.subject_id)
        setRelatedItems(related?.filter((item) => item.id !== documentItem.id).slice(0, 5) || [])
      }
      const recent = await fetcher.getAll(null, null, null, 0, 5)
      setRecentItems(recent?.filter((item) => item.id !== documentItem.id) || [])
    } catch {
      // Non-critical sidebar data
    }
  }

  const handleDownload = () => {
    const url = resolveDocumentFileUrl(documentItem, 'download')
    if (url) {
      window.open(url, '_blank', 'noopener,noreferrer')
    }
  }

  const handleShare = () => {
    if (navigator.share) {
      navigator.share({
        title: documentItem?.title,
        text: `Check out this resource: ${documentItem?.title}`,
        url: window.location.href,
      })
    } else if (navigator.clipboard) {
      navigator.clipboard.writeText(window.location.href)
    }
  }

  const driveFileId =
    documentItem?.google_drive_id || extractGoogleDriveId(documentItem?.google_drive_url)

  const RelatedCard = ({ item }) => (
    <div
      onClick={() => navigate(`/resources/${resourceType}/${item.id}`)}
      className="bg-card border border-border rounded-lg p-3 hover:shadow-lg hover:border-amber-500 transition-all cursor-pointer"
    >
      <h4 className="font-semibold text-sm line-clamp-2 mb-2">{item.title}</h4>
      <div className="flex flex-wrap gap-1">
        {item.exam_year && (
          <span className="px-2 py-0.5 bg-blue-100 dark:bg-blue-900/30 text-blue-800 dark:text-blue-200 rounded text-xs">
            {item.exam_year}
          </span>
        )}
        {item.paper_type && (
          <span className="px-2 py-0.5 bg-amber-100 dark:bg-amber-900/30 text-amber-800 dark:text-amber-200 rounded text-xs">
            {PAPER_TYPE_LABELS[item.paper_type] || item.paper_type}
          </span>
        )}
        {item.medium && (
          <span className="px-2 py-0.5 bg-green-100 dark:bg-green-900/30 text-green-800 dark:text-green-200 rounded text-xs">
            {MEDIUM_LABELS[item.medium] || item.medium}
          </span>
        )}
      </div>
    </div>
  )

  if (loading) {
    return (
      <div className="min-h-screen bg-background text-foreground py-12">
        <div className="container mx-auto px-4 text-center py-12">
          <div className="w-12 h-12 rounded-full border-4 border-amber-600 border-t-transparent animate-spin mx-auto mb-4"></div>
          <p className="text-muted-foreground">Loading document...</p>
        </div>
      </div>
    )
  }

  if (error || !documentItem) {
    return (
      <div className="min-h-screen bg-background text-foreground py-12">
        <div className="container mx-auto px-4">
          <Button onClick={() => navigate(-1)} variant="outline" className="mb-6">
            <ArrowLeft className="w-4 h-4 mr-2" />
            Go Back
          </Button>
          <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-8 text-center">
            <p className="text-lg font-medium mb-2 text-red-700 dark:text-red-300">
              {error || 'Document not found'}
            </p>
            <p className="text-red-600 dark:text-red-400">
              The material you are looking for does not exist or you do not have permission to view it.
            </p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-background text-foreground py-12">
      <div className="container mx-auto px-4">
        <Button onClick={() => navigate(-1)} variant="outline" className="mb-6">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Resources
        </Button>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-12">
          <div className="lg:col-span-2">
            <div className="bg-card border border-border rounded-lg overflow-hidden">
              <div className="bg-gray-900 dark:bg-gray-950 aspect-video flex items-center justify-center relative">
                {driveFileId ? (
                  <iframe
                    src={`https://drive.google.com/file/d/${driveFileId}/preview`}
                    className="w-full h-full border-0"
                    allowFullScreen
                    title={documentItem.title}
                  />
                ) : (
                  <div className="text-center text-gray-400">
                    <FileText className="w-12 h-12 mx-auto mb-4 opacity-50" />
                    <p>PDF preview not available</p>
                  </div>
                )}
              </div>

              {documentItem.description && (
                <div className="p-6 border-t border-border">
                  <h3 className="font-semibold mb-2">Description</h3>
                  <p className="text-muted-foreground">{documentItem.description}</p>
                </div>
              )}
            </div>
          </div>

          <div className="lg:col-span-1">
            <div className="bg-card border border-border rounded-lg p-6 sticky top-20">
              <h1 className="text-2xl font-bold mb-4">{documentItem.title}</h1>

              <div className="flex flex-wrap gap-2 mb-6">
                {documentItem.paper_type && (
                  <span className="px-3 py-1 bg-amber-100 dark:bg-amber-900/30 text-amber-800 dark:text-amber-200 rounded-full text-xs font-medium">
                    {PAPER_TYPE_LABELS[documentItem.paper_type] || documentItem.paper_type}
                  </span>
                )}
                {documentItem.medium && (
                  <span className="px-3 py-1 bg-green-100 dark:bg-green-900/30 text-green-800 dark:text-green-200 rounded-full text-xs font-medium">
                    {MEDIUM_LABELS[documentItem.medium] || documentItem.medium}
                  </span>
                )}
                {documentItem.exam_year && (
                  <span className="px-3 py-1 bg-blue-100 dark:bg-blue-900/30 text-blue-800 dark:text-blue-200 rounded-full text-xs font-medium">
                    {documentItem.exam_year}
                  </span>
                )}
                {documentItem.part && (
                  <span className="px-3 py-1 bg-purple-100 dark:bg-purple-900/30 text-purple-800 dark:text-purple-200 rounded-full text-xs font-medium">
                    {documentItem.part}
                  </span>
                )}
                {documentItem.lesson && (
                  <span className="px-3 py-1 bg-teal-100 dark:bg-teal-900/30 text-teal-800 dark:text-teal-200 rounded-full text-xs font-medium">
                    {documentItem.lesson}
                  </span>
                )}
              </div>

              <div className="space-y-4 mb-6">
                {(documentItem.grade_name || documentItem.grade_id) && (
                  <div className="flex items-start gap-3">
                    <BookOpen className="w-5 h-5 text-amber-600 mt-0.5 flex-shrink-0" />
                    <div>
                      <p className="text-sm text-muted-foreground">Grade</p>
                      <p className="font-medium">
                        {documentItem.grade_name || `Grade #${documentItem.grade_id}`}
                      </p>
                    </div>
                  </div>
                )}

                {(documentItem.subject_name || documentItem.subject_id) && (
                  <div className="flex items-start gap-3">
                    <Tag className="w-5 h-5 text-amber-600 mt-0.5 flex-shrink-0" />
                    <div>
                      <p className="text-sm text-muted-foreground">Subject</p>
                      <p className="font-medium">
                        {documentItem.subject_name || `Subject #${documentItem.subject_id}`}
                      </p>
                    </div>
                  </div>
                )}

                {documentItem.medium && (
                  <div className="flex items-start gap-3">
                    <FileText className="w-5 h-5 text-amber-600 mt-0.5 flex-shrink-0" />
                    <div>
                      <p className="text-sm text-muted-foreground">Medium</p>
                      <p className="font-medium">
                        {MEDIUM_LABELS[documentItem.medium] || documentItem.medium}
                      </p>
                    </div>
                  </div>
                )}

                {documentItem.exam_year && (
                  <div className="flex items-start gap-3">
                    <Calendar className="w-5 h-5 text-amber-600 mt-0.5 flex-shrink-0" />
                    <div>
                      <p className="text-sm text-muted-foreground">Exam Year</p>
                      <p className="font-medium">{documentItem.exam_year}</p>
                    </div>
                  </div>
                )}

                {documentItem.created_at && (
                  <div className="flex items-start gap-3">
                    <Clock className="w-5 h-5 text-amber-600 mt-0.5 flex-shrink-0" />
                    <div>
                      <p className="text-sm text-muted-foreground">Added on</p>
                      <p className="font-medium">
                        {new Date(documentItem.created_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                )}
              </div>

              <div className="flex flex-col gap-3">
                <Button
                  onClick={handleDownload}
                  className="w-full bg-amber-600 hover:bg-amber-700 text-white flex items-center justify-center gap-2"
                >
                  <Download className="w-4 h-4" />
                  Download PDF
                </Button>

                <Button
                  onClick={() =>
                    documentItem.google_drive_url &&
                    window.open(documentItem.google_drive_url, '_blank', 'noopener,noreferrer')
                  }
                  variant="outline"
                  className="w-full flex items-center justify-center gap-2"
                >
                  <ExternalLink className="w-4 h-4" />
                  Open in Drive
                </Button>

                <Button
                  onClick={handleShare}
                  variant="outline"
                  className="w-full flex items-center justify-center gap-2"
                >
                  <Share2 className="w-4 h-4" />
                  Share
                </Button>
              </div>
            </div>
          </div>
        </div>

        {relatedItems.length > 0 && (
          <div className="mb-12">
            <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
              <BookOpen className="w-6 h-6 text-amber-600" />
              Related Materials
            </h2>
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-4">
              {relatedItems.map((related) => (
                <RelatedCard key={related.id} item={related} />
              ))}
            </div>
          </div>
        )}

        {recentItems.length > 0 && (
          <div>
            <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
              <Clock className="w-6 h-6 text-amber-600" />
              Recent Materials
            </h2>
            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-4">
              {recentItems.map((recent) => (
                <RelatedCard key={recent.id} item={recent} />
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default Paper
