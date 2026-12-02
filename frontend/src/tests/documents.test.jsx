import React from 'react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { describe, expect, it, vi, beforeEach } from 'vitest'
import { Donate } from '../pages/Donate'
import { Paper } from '../pages/Paper'
import * as AuthContextModule from '../context/AuthContext'
import { gradeAPI, paperAPI, textbookAPI } from '../services/document.api'

vi.mock('../services/document.api', async (importOriginal) => {
  const actual = await importOriginal()
  return {
    ...actual,
    gradeAPI: {
      getAll: vi.fn(),
      getSubjects: vi.fn(),
      create: vi.fn(),
      createSubject: vi.fn(),
    },
    paperAPI: {
      ...actual.paperAPI,
      upload: vi.fn(),
      getAll: vi.fn(),
      getById: vi.fn(),
    },
    textbookAPI: {
      ...actual.textbookAPI,
      upload: vi.fn(),
      getAll: vi.fn(),
      getById: vi.fn(),
    },
    studyNoteAPI: {
      ...actual.studyNoteAPI,
      upload: vi.fn(),
      getAll: vi.fn(),
      getById: vi.fn(),
    },
    getDocumentByTypeAndId: vi.fn((type, id) => {
      if (type === 'textbooks' || type === 'textbook') return textbookAPI.getById(id)
      return paperAPI.getById(id)
    }),
  }
})

describe('Donate and Document Viewer Flows', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    gradeAPI.getAll.mockResolvedValue([{ id: 1, name: 'Grade 11 (O-Level)', level: 11 }])
    gradeAPI.getSubjects.mockResolvedValue([{ id: 10, name: 'Mathematics', grade_id: 1 }])
  })

  it('submits paper upload with medium field and hides admin taxonomy buttons for students', async () => {
    vi.spyOn(AuthContextModule, 'useAuth').mockReturnValue({
      user: { id: 1, username: 'student1', role: 'student', is_admin: false },
      isAdminOrManager: false,
    })
    paperAPI.upload.mockResolvedValue({ file_id: 'f1', message: 'Paper uploaded successfully!' })

    render(
      <MemoryRouter>
        <Donate />
      </MemoryRouter>
    )

    await waitFor(() => expect(gradeAPI.getAll).toHaveBeenCalled())
    expect(screen.queryByText('+ New Grade')).not.toBeInTheDocument()

    fireEvent.change(screen.getByLabelText(/Grade/i), { target: { value: '1' } })
    await waitFor(() => expect(gradeAPI.getSubjects).toHaveBeenCalledWith('1'))

    fireEvent.change(screen.getByLabelText(/Subject/i), { target: { value: '10' } })
    fireEvent.change(screen.getByLabelText(/Medium/i), { target: { value: 'sinhala' } })
    fireEvent.change(screen.getByLabelText(/Title/i), { target: { value: 'O/L Math 2024' } })

    const fileInput = document.getElementById('fileInput')
    const pdfFile = new File(['%PDF-1.4 test'], 'math2024.pdf', { type: 'application/pdf' })
    fireEvent.change(fileInput, { target: { files: [pdfFile] } })

    fireEvent.submit(fileInput.closest('form'))

    await waitFor(() => expect(paperAPI.upload).toHaveBeenCalledTimes(1))
    const uploadedFormData = paperAPI.upload.mock.calls[0][0]
    expect(uploadedFormData.get('medium')).toBe('sinhala')
    expect(uploadedFormData.get('title')).toBe('O/L Math 2024')
  })

  it('loads textbook details when navigated to /resources/textbooks/:id', async () => {
    textbookAPI.getById.mockResolvedValue({
      id: 42,
      title: 'Grade 11 Mathematics Textbook',
      grade_id: 1,
      subject_id: 10,
      grade_name: 'Grade 11 (O-Level)',
      subject_name: 'Mathematics',
      medium: 'english',
      part: 'Part 1',
      google_drive_id: 'drive-42',
      google_drive_url: 'https://drive.google.com/file/d/drive-42/view',
      created_at: '2026-01-01T00:00:00Z',
    })
    textbookAPI.getAll.mockResolvedValue([])

    render(
      <MemoryRouter initialEntries={['/resources/textbooks/42']}>
        <Routes>
          <Route path="/resources/:type/:id" element={<Paper />} />
        </Routes>
      </MemoryRouter>
    )

    await waitFor(() => expect(textbookAPI.getById).toHaveBeenCalledWith('42'))
    expect(screen.getByText('Grade 11 Mathematics Textbook')).toBeInTheDocument()
    expect(screen.getByText('Grade 11 (O-Level)')).toBeInTheDocument()
    expect(screen.getByText('Mathematics')).toBeInTheDocument()
  })
})
