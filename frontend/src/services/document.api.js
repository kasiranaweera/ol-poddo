/**
 * Document/Resource API Service
 * Handles Grades, Subjects, Papers, Textbooks, and Study Notes
 */
import { API_BASE_URL, privateClient, publicClient } from './common/clients'

const getReaderClient = () => (privateClient.isAuthenticated() ? privateClient : publicClient)

const buildListParams = ({ gradeId, subjectId, paperType, medium, examYear, q, skip = 0, limit = 20 }) => {
  const params = new URLSearchParams()
  if (gradeId) params.append('grade_id', gradeId)
  if (subjectId) params.append('subject_id', subjectId)
  if (paperType) params.append('paper_type', paperType)
  if (medium) params.append('medium', medium)
  if (examYear) params.append('exam_year', examYear)
  if (q && q.trim()) params.append('q', q.trim())
  params.append('skip', skip)
  params.append('limit', limit)
  return params.toString()
}

export const getBackendOrigin = () => API_BASE_URL.replace(/\/api\/?$/, '')

export const resolveDocumentFileUrl = (doc, kind = 'download') => {
  if (!doc) return null
  const rel = kind === 'preview' ? doc.preview_url : doc.download_url
  if (rel) {
    return rel.startsWith('http') ? rel : `${getBackendOrigin()}${rel}`
  }
  return doc.google_drive_url || null
}

// Grade and Subject endpoints
export const gradeAPI = {
  getAll: () => publicClient.get('/grades'),
  getSubjects: (gradeId) => publicClient.get(`/grades/${gradeId}/subjects`),
  create: (gradeData) => privateClient.post('/grades', gradeData),
  createSubject: (subjectData) => privateClient.post('/subjects', subjectData),
}

// Paper endpoints
export const paperAPI = {
  upload: (formData) => privateClient.post('/papers/upload', formData),

  getAll: (
    gradeId = null,
    subjectId = null,
    paperType = null,
    skip = 0,
    limit = 20,
    medium = null,
    examYear = null,
    q = null
  ) => {
    const qs = buildListParams({ gradeId, subjectId, paperType, medium, examYear, q, skip, limit })
    return publicClient.get(`/papers?${qs}`)
  },

  getById: (id) => getReaderClient().get(`/papers/${id}`),
  delete: (id) => privateClient.delete(`/papers/${id}`),
  getUserPapers: (skip = 0, limit = 20) =>
    privateClient.get(`/papers/my?skip=${skip}&limit=${limit}`),

  getTypes: () => [
    { value: 'past_paper', label: 'Past Paper' },
    { value: 'provisional_paper', label: 'Provisional Paper' },
    { value: 'school_paper', label: 'School Paper' },
    { value: 'model_paper', label: 'Model Paper' },
    { value: 'other', label: 'Other' },
  ],
}

// Textbook endpoints
export const textbookAPI = {
  upload: (formData) => privateClient.post('/textbooks/upload', formData),

  getAll: (
    gradeId = null,
    subjectId = null,
    skip = 0,
    limit = 20,
    medium = null,
    q = null
  ) => {
    const qs = buildListParams({ gradeId, subjectId, medium, q, skip, limit })
    return publicClient.get(`/textbooks?${qs}`)
  },

  getById: (id) => getReaderClient().get(`/textbooks/${id}`),
  delete: (id) => privateClient.delete(`/textbooks/${id}`),
  getUserTextbooks: (skip = 0, limit = 20) =>
    privateClient.get(`/textbooks/my?skip=${skip}&limit=${limit}`),
}

// Study Notes endpoints
export const studyNoteAPI = {
  upload: (formData) => privateClient.post('/study-notes/upload', formData),

  getAll: (
    gradeId = null,
    subjectId = null,
    skip = 0,
    limit = 20,
    medium = null,
    q = null
  ) => {
    const qs = buildListParams({ gradeId, subjectId, medium, q, skip, limit })
    return publicClient.get(`/study-notes?${qs}`)
  },

  getById: (id) => getReaderClient().get(`/study-notes/${id}`),
  delete: (id) => privateClient.delete(`/study-notes/${id}`),
  getUserStudyNotes: (skip = 0, limit = 20) =>
    privateClient.get(`/study-notes/my?skip=${skip}&limit=${limit}`),
}

export const getDocumentByTypeAndId = (type, id) => {
  if (type === 'textbook' || type === 'textbooks') {
    return textbookAPI.getById(id)
  }
  if (type === 'note' || type === 'notes' || type === 'study-note') {
    return studyNoteAPI.getById(id)
  }
  return paperAPI.getById(id)
}

export default { gradeAPI, paperAPI, textbookAPI, studyNoteAPI }
