import React, { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Button } from '../components/common/Button'
import { SlidersHorizontal, X, Search as SearchIcon, LayoutGrid, LayoutList } from 'lucide-react'
import { gradeAPI, paperAPI, textbookAPI, studyNoteAPI } from '../services/document.api'
import { DocumentCard } from '../features/papers/DocumentCard'
import { MEDIUM_OPTIONS, PAPER_TYPES } from '../features/papers/constants'

export const Resources = () => {
  const [searchParams] = useSearchParams()
  const initialTab = searchParams.get('tab') || 'papers'
  const initialSubjectName = searchParams.get('subject') || ''

  const [activeTab, setActiveTab] = useState(
    ['papers', 'textbooks', 'notes'].includes(initialTab) ? initialTab : 'papers'
  )
  const [showFilters, setShowFilters] = useState(false)
  const [viewMode, setViewMode] = useState('grid')
  const [grades, setGrades] = useState([])
  const [subjects, setSubjects] = useState([])
  const [papers, setPapers] = useState([])
  const [textbooks, setTextbooks] = useState([])
  const [notes, setNotes] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [searchQuery, setSearchQuery] = useState(initialSubjectName)

  const [selectedGrade, setSelectedGrade] = useState('')
  const [selectedSubject, setSelectedSubject] = useState('')
  const [selectedPaperType, setSelectedPaperType] = useState('')
  const [selectedMedium, setSelectedMedium] = useState('')
  const [selectedYear, setSelectedYear] = useState('')

  useEffect(() => {
    loadGrades()
  }, [])

  useEffect(() => {
    if (selectedGrade) {
      loadSubjects(selectedGrade)
    } else {
      setSubjects([])
      setSelectedSubject('')
    }
  }, [selectedGrade])

  useEffect(() => {
    if (activeTab === 'papers') {
      loadPapers()
    } else if (activeTab === 'textbooks') {
      loadTextbooks()
    } else {
      loadNotes()
    }
  }, [activeTab, selectedGrade, selectedSubject, selectedPaperType, selectedMedium, selectedYear])

  const loadGrades = async () => {
    try {
      setGrades((await gradeAPI.getAll()) || [])
    } catch (err) {
      setError(err.message || 'Failed to load grades')
    }
  }

  const loadSubjects = async (gradeId) => {
    try {
      setSubjects((await gradeAPI.getSubjects(gradeId)) || [])
    } catch (err) {
      setError(err.message || 'Failed to load subjects')
    }
  }

  const loadPapers = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await paperAPI.getAll(
        selectedGrade || null,
        selectedSubject || null,
        selectedPaperType || null,
        0,
        50,
        selectedMedium || null,
        selectedYear || null
      )
      setPapers(response || [])
    } catch (err) {
      setError(err.message || 'Failed to load papers')
    } finally {
      setLoading(false)
    }
  }

  const loadTextbooks = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await textbookAPI.getAll(
        selectedGrade || null,
        selectedSubject || null,
        0,
        50,
        selectedMedium || null
      )
      setTextbooks(response || [])
    } catch (err) {
      setError(err.message || 'Failed to load textbooks')
    } finally {
      setLoading(false)
    }
  }

  const loadNotes = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await studyNoteAPI.getAll(
        selectedGrade || null,
        selectedSubject || null,
        0,
        50,
        selectedMedium || null
      )
      setNotes(response || [])
    } catch (err) {
      setError(err.message || 'Failed to load notes')
    } finally {
      setLoading(false)
    }
  }

  const clearFilters = () => {
    setSelectedGrade('')
    setSelectedSubject('')
    setSelectedPaperType('')
    setSelectedMedium('')
    setSelectedYear('')
  }

  const filterDocuments = (documents) => {
    if (!searchQuery.trim()) return documents
    const query = searchQuery.toLowerCase()
    return documents.filter(
      (doc) =>
        doc.title.toLowerCase().includes(query) ||
        (doc.description && doc.description.toLowerCase().includes(query)) ||
        (doc.subject_name && doc.subject_name.toLowerCase().includes(query))
    )
  }

  const currentItems =
    activeTab === 'papers'
      ? filterDocuments(papers)
      : activeTab === 'textbooks'
      ? filterDocuments(textbooks)
      : filterDocuments(notes)

  const hasFilters = Boolean(
    selectedGrade || selectedSubject || selectedPaperType || selectedMedium || selectedYear
  )

  return (
    <div className="min-h-screen bg-background text-foreground py-12">
      <div className="container mx-auto px-4">
        <div className="mb-12">
          <h1 className="text-4xl md:text-5xl font-bold mb-2">
            Learning <span className="text-amber-600 dark:text-amber-500">Resources</span>
          </h1>
          <p className="text-lg text-muted-foreground">
            Access curated study materials for your grade and subjects
          </p>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg text-red-700 dark:text-red-300">
            {error}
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

        <div className="mb-8 relative">
          <div className="flex justify-between items-center mb-3 gap-4">
            <div className="relative w-full">
              <SearchIcon className="absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground w-5 h-5" />
              <input
                type="text"
                placeholder="Search by title, subject, or description..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-12 pr-4 py-2 border border-border rounded-lg bg-background text-foreground focus:outline-none focus:ring-2 focus:ring-amber-500"
              />
            </div>

            <Button
              onClick={() => setShowFilters(!showFilters)}
              variant="outline"
              aria-label="Toggle filters"
              className="text-muted-foreground hover:text-foreground"
            >
              {showFilters ? <X className="w-4 h-4" /> : <SlidersHorizontal className="w-4 h-4" />}
            </Button>
          </div>

          {showFilters && (
            <div className="bg-card border border-border rounded-lg p-6 mb-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-5 gap-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Grade</label>
                  <select
                    value={selectedGrade}
                    onChange={(e) => setSelectedGrade(e.target.value)}
                    className="w-full px-3 py-2 border border-border rounded-lg bg-background"
                  >
                    <option value="">All Grades</option>
                    {grades.map((grade) => (
                      <option key={grade.id} value={grade.id}>
                        {grade.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Subject</label>
                  <select
                    value={selectedSubject}
                    onChange={(e) => setSelectedSubject(e.target.value)}
                    disabled={!selectedGrade}
                    className="w-full px-3 py-2 border border-border rounded-lg bg-background disabled:opacity-50"
                  >
                    <option value="">All Subjects</option>
                    {subjects.map((subject) => (
                      <option key={subject.id} value={subject.id}>
                        {subject.name}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium mb-2">Medium</label>
                  <select
                    value={selectedMedium}
                    onChange={(e) => setSelectedMedium(e.target.value)}
                    className="w-full px-3 py-2 border border-border rounded-lg bg-background"
                  >
                    <option value="">All Mediums</option>
                    {MEDIUM_OPTIONS.map((m) => (
                      <option key={m.value} value={m.value}>
                        {m.label}
                      </option>
                    ))}
                  </select>
                </div>

                {activeTab === 'papers' && (
                  <>
                    <div>
                      <label className="block text-sm font-medium mb-2">Paper Type</label>
                      <select
                        value={selectedPaperType}
                        onChange={(e) => setSelectedPaperType(e.target.value)}
                        className="w-full px-3 py-2 border border-border rounded-lg bg-background"
                      >
                        <option value="">All Types</option>
                        {PAPER_TYPES.map((type) => (
                          <option key={type.value} value={type.value}>
                            {type.label}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="block text-sm font-medium mb-2">Exam Year</label>
                      <input
                        type="number"
                        placeholder="e.g. 2024"
                        value={selectedYear}
                        onChange={(e) => setSelectedYear(e.target.value)}
                        className="w-full px-3 py-2 border border-border rounded-lg bg-background"
                      />
                    </div>
                  </>
                )}
              </div>
            </div>
          )}

          <div className="flex items-center justify-between">
            <div className="flex flex-wrap items-center gap-2">
              {hasFilters ? (
                <Button onClick={clearFilters} variant="outline" size="sm">
                  Clear Filters
                </Button>
              ) : (
                <span className="text-sm text-muted-foreground">All Resources</span>
              )}
            </div>
            <div className="flex gap-2">
              <Button
                variant={viewMode === 'grid' ? 'default' : 'outline'}
                size="sm"
                aria-label="Grid view"
                onClick={() => setViewMode('grid')}
              >
                <LayoutGrid className="w-4 h-4" />
              </Button>
              <Button
                variant={viewMode === 'list' ? 'default' : 'outline'}
                size="sm"
                aria-label="List view"
                onClick={() => setViewMode('list')}
              >
                <LayoutList className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </div>

        {loading && (
          <div className="text-center py-12">
            <p className="text-muted-foreground">Loading resources...</p>
          </div>
        )}

        {!loading && currentItems.length === 0 && (
          <div className="text-center py-12 bg-card border border-border rounded-lg">
            <p className="text-lg font-medium mb-2">No resources found</p>
            <p className="text-muted-foreground">
              {searchQuery
                ? 'Try adjusting your search or filters'
                : 'Try adjusting your filters or check back later for new materials'}
            </p>
          </div>
        )}

        {!loading && currentItems.length > 0 && (
          <div
            className={
              viewMode === 'list'
                ? 'flex flex-col gap-4'
                : 'grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 gap-4'
            }
          >
            {currentItems.map((item) => (
              <DocumentCard
                key={item.id}
                item={item}
                type={activeTab}
                layout={viewMode}
                showPublicActions
              />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Resources
