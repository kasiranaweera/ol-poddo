import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button } from '../components/common/Button'
import { Search as SearchIcon, AlertCircle, Upload } from 'lucide-react'
import { paperAPI, textbookAPI, studyNoteAPI } from '../services/document.api'
import { DocumentCard } from '../features/papers/DocumentCard'

export const Documents = () => {
  const navigate = useNavigate()
  const [activeTab, setActiveTab] = useState('papers')
  const [papers, setPapers] = useState([])
  const [textbooks, setTextbooks] = useState([])
  const [notes, setNotes] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [deleteConfirm, setDeleteConfirm] = useState(null)
  const [deleting, setDeleting] = useState(false)

  useEffect(() => {
    loadDocuments()
  }, [activeTab])

  useEffect(() => {
    if (!error) return
    const timer = setTimeout(() => setError(null), 5000)
    return () => clearTimeout(timer)
  }, [error])

  useEffect(() => {
    if (!success) return
    const timer = setTimeout(() => setSuccess(null), 3000)
    return () => clearTimeout(timer)
  }, [success])

  const loadDocuments = async () => {
    setLoading(true)
    setError(null)
    try {
      if (activeTab === 'papers') {
        setPapers((await paperAPI.getUserPapers(0, 100)) || [])
      } else if (activeTab === 'textbooks') {
        setTextbooks((await textbookAPI.getUserTextbooks(0, 100)) || [])
      } else {
        setNotes((await studyNoteAPI.getUserStudyNotes(0, 100)) || [])
      }
    } catch (err) {
      setError(err.message || `Failed to load ${activeTab}`)
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (id) => {
    setDeleting(true)
    try {
      if (activeTab === 'papers') {
        await paperAPI.delete(id)
        setPapers((prev) => prev.filter((p) => p.id !== id))
      } else if (activeTab === 'textbooks') {
        await textbookAPI.delete(id)
        setTextbooks((prev) => prev.filter((t) => t.id !== id))
      } else {
        await studyNoteAPI.delete(id)
        setNotes((prev) => prev.filter((n) => n.id !== id))
      }
      setDeleteConfirm(null)
      setError(null)
      setSuccess('Document deleted successfully!')
    } catch (err) {
      setError(err.message || 'Failed to delete document')
      setDeleteConfirm(null)
    } finally {
      setDeleting(false)
    }
  }

  const filterDocuments = (documents) => {
    if (!searchQuery.trim()) return documents
    const query = searchQuery.toLowerCase()
    return documents.filter(
      (doc) =>
        doc.title.toLowerCase().includes(query) ||
        (doc.description && doc.description.toLowerCase().includes(query))
    )
  }

  const currentItems =
    activeTab === 'papers'
      ? filterDocuments(papers)
      : activeTab === 'textbooks'
      ? filterDocuments(textbooks)
      : filterDocuments(notes)

  return (
    <div className="min-h-screen bg-background text-foreground py-12">
      <div className="container mx-auto px-4">
        <div className="mb-12">
          <h1 className="text-4xl md:text-5xl font-bold mb-2">
            My <span className="text-amber-600 dark:text-amber-500">Documents</span>
          </h1>
          <p className="text-lg text-muted-foreground">Manage your donated study materials</p>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg text-red-700 dark:text-red-300 flex items-start gap-3">
            <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
            <div>{error}</div>
          </div>
        )}

        {success && (
          <div className="mb-6 p-4 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg text-green-700 dark:text-green-300">
            {success}
          </div>
        )}

        {deleteConfirm && (
          <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
            <div className="bg-card border border-border rounded-lg p-6 max-w-sm mx-4">
              <h3 className="text-lg font-semibold mb-4">Delete Document?</h3>
              <p className="text-muted-foreground mb-6">
                Are you sure you want to delete this document? This action cannot be undone.
              </p>
              <div className="flex gap-3 justify-end">
                <Button
                  variant="outline"
                  onClick={() => setDeleteConfirm(null)}
                  disabled={deleting}
                >
                  Cancel
                </Button>
                <Button
                  onClick={() => handleDelete(deleteConfirm)}
                  disabled={deleting}
                  className="bg-red-600 hover:bg-red-700 text-white"
                >
                  {deleting ? 'Deleting...' : 'Delete'}
                </Button>
              </div>
            </div>
          </div>
        )}

        <div className="flex gap-2 mb-4 border-b border-border overflow-x-auto">
          {[
            { id: 'papers', label: 'Papers', count: papers.length },
            { id: 'textbooks', label: 'Textbooks', count: textbooks.length },
            { id: 'notes', label: 'Study Notes', count: notes.length },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-6 py-3 font-medium transition-colors border-b-2 whitespace-nowrap ${
                activeTab === tab.id
                  ? 'border-amber-600 text-amber-600 dark:text-amber-500'
                  : 'border-transparent text-muted-foreground hover:text-foreground'
              }`}
            >
              {tab.label} <span className="text-xs ml-2">({tab.count})</span>
            </button>
          ))}
        </div>

        <div className="mb-8 flex justify-between items-center gap-4">
          <div className="relative flex-1">
            <SearchIcon className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground w-5 h-5" />
            <input
              type="text"
              placeholder="Search by title or description..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-12 pr-4 py-2 border border-border rounded-lg bg-background text-foreground focus:outline-none focus:ring-2 focus:ring-amber-500"
            />
          </div>
          <Button
            onClick={() => navigate('/donate')}
            className="bg-amber-600 hover:bg-amber-700 text-white whitespace-nowrap flex items-center gap-2"
          >
            <Upload className="w-4 h-4" />
            Upload New
          </Button>
        </div>

        {loading && (
          <div className="text-center py-12">
            <div className="w-12 h-12 rounded-full border-4 border-amber-600 border-t-transparent animate-spin mx-auto mb-4"></div>
            <p className="text-muted-foreground">Loading your documents...</p>
          </div>
        )}

        {!loading && currentItems.length === 0 && (
          <div className="text-center py-12 bg-card border border-border rounded-lg">
            <Upload className="w-12 h-12 mx-auto mb-4 text-muted-foreground opacity-50" />
            <p className="text-lg font-medium mb-2">No documents yet</p>
            <p className="text-muted-foreground mb-6">
              {searchQuery
                ? 'No documents match your search'
                : `You haven't uploaded any ${activeTab} yet. Share your study materials!`}
            </p>
            {!searchQuery && (
              <Button
                onClick={() => navigate('/donate')}
                className="bg-amber-600 hover:bg-amber-700 text-white"
              >
                <Upload className="w-4 h-4 mr-2" />
                Upload Documents
              </Button>
            )}
          </div>
        )}

        {!loading && currentItems.length > 0 && (
          <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {currentItems.map((item) => (
              <DocumentCard
                key={item.id}
                item={item}
                type={activeTab}
                onDelete={(id) => setDeleteConfirm(id)}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Documents
