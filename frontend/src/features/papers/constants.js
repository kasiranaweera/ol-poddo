export const PAPER_TYPES = [
  { value: 'past_paper', label: 'Past Paper' },
  { value: 'provisional_paper', label: 'Provisional Paper' },
  { value: 'school_paper', label: 'School Paper' },
  { value: 'model_paper', label: 'Model Paper' },
  { value: 'other', label: 'Other' },
]

export const PAPER_TYPE_LABELS = {
  past_paper: 'Past Paper',
  provisional_paper: 'Provisional Paper',
  school_paper: 'School Paper',
  model_paper: 'Model Paper',
  other: 'Other',
}

export const MEDIUM_OPTIONS = [
  { value: 'english', label: 'English' },
  { value: 'sinhala', label: 'Sinhala' },
  { value: 'tamil', label: 'Tamil' },
]

export const MEDIUM_LABELS = {
  sinhala: 'Sinhala',
  english: 'English',
  tamil: 'Tamil',
}

export function normalizeResourceType(type) {
  if (type === 'textbook' || type === 'textbooks') return 'textbooks'
  if (type === 'note' || type === 'notes' || type === 'study-note') return 'notes'
  return 'papers'
}

export function extractGoogleDriveId(url) {
  if (!url) return null
  const patterns = [/\/d\/([a-zA-Z0-9-_]+)/, /id=([a-zA-Z0-9-_]+)/]
  for (const pattern of patterns) {
    const match = url.match(pattern)
    if (match?.[1]) return match[1]
  }
  return null
}
