import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Button } from '../components/common/Button'
import { Accordion } from '../components/common/Accordion'
import {
  Activity,
  BookOpen,
  CaseSensitive,
  FileText,
  FileType,
  Languages,
  Library,
  Microscope,
  Pi,
  Users,
} from 'lucide-react'
import studentsImage from '../assets/img-1.jpg'
import Logo from '../components/Logo'
import { paperAPI, studyNoteAPI, textbookAPI } from '../services/document.api'
import { useAuth } from '../context/AuthContext'

export const Home = () => {
  const { user } = useAuth()
  const [recentPapers, setRecentPapers] = useState([])
  const [counts, setCounts] = useState({ papers: null, textbooks: null, notes: null })

  useEffect(() => {
    let active = true
    Promise.allSettled([
      paperAPI.getAll(null, null, null, 0, 5),
      textbookAPI.getAll(null, null, 0, 5),
      studyNoteAPI.getAll(null, null, 0, 5),
    ]).then(([papersRes, textbooksRes, notesRes]) => {
      if (!active) return
      const p = papersRes.status === 'fulfilled' && Array.isArray(papersRes.value) ? papersRes.value : []
      const t = textbooksRes.status === 'fulfilled' && Array.isArray(textbooksRes.value) ? textbooksRes.value : []
      const n = notesRes.status === 'fulfilled' && Array.isArray(notesRes.value) ? notesRes.value : []
      setRecentPapers(p)
      setCounts({
        papers: p.length,
        textbooks: t.length,
        notes: n.length,
      })
    })
    return () => {
      active = false
    }
  }, [])

  const subjects = [
    { name: 'Mathematics', icon: Pi },
    { name: 'Science', icon: Microscope },
    { name: 'Sinhala', icon: Languages },
    { name: 'History', icon: Library },
    { name: 'English', icon: CaseSensitive },
    { name: 'Buddhism', icon: Activity },
  ]

  return (
    <div className="min-h-screen bg-background text-foreground">
      {/* Hero Section */}
      <section className="relative py-20 px-4 md:py-32">
        <div className="container mx-auto px-4">
          <div className="flex items-center gap-4 font-bold text-xl justify-center mb-8">
            <Logo height={100} width="auto" />
          </div>
          <div className="text-center space-y-6 max-w-3xl mx-auto">
            <h1 className="text-5xl md:text-6xl font-bold">
              Your Complete O/L <br /> Success Platform
            </h1>
            <p className="text-lg text-muted-foreground md:text-xl">
              Access past papers, textbooks, notes, and curriculum-aligned study materials — all in
              one place, completely free
            </p>
            <div className="flex flex-col sm:flex-row gap-3 justify-center pt-4 items-center">
              <Button asChild className="bg-amber-500 hover:bg-amber-600 text-white">
                <Link to="/resources">Browse Resources</Link>
              </Button>
              <Button asChild variant="outline">
                <Link to="/resources?tab=papers">Past Papers</Link>
              </Button>
            </div>
          </div>
        </div>
      </section>

      <section className="pb-16 px-4">
        <div className="container mx-auto px-4 mt-12 gap-4 grid-cols-2 md:grid-cols-4 grid">
          <Link to="/resources?tab=papers">
            <div className="flex justify-center items-center gap-4 p-4 border rounded-lg shadow bg-card border-border text-muted-foreground hover:text-primary transition-colors">
              <FileText className="w-12 h-12" />
              <div className="text-xl font-medium">
                {counts.papers !== null ? counts.papers : '—'} <br />
                Past Papers
              </div>
            </div>
          </Link>
          <Link to="/resources?tab=textbooks">
            <div className="flex justify-center items-center gap-4 p-4 border rounded-lg shadow bg-card border-border text-muted-foreground hover:text-primary transition-colors">
              <BookOpen className="w-12 h-12" />
              <div className="text-xl font-medium">
                {counts.textbooks !== null ? counts.textbooks : '—'} <br />
                Textbooks
              </div>
            </div>
          </Link>
          <Link to="/resources?tab=notes">
            <div className="flex justify-center items-center gap-4 p-4 border rounded-lg shadow bg-card border-border text-muted-foreground hover:text-primary transition-colors">
              <FileType className="w-12 h-12" />
              <div className="text-xl font-medium">
                {counts.notes !== null ? counts.notes : '—'} <br />
                Study Notes
              </div>
            </div>
          </Link>
          <Link to="/donate">
            <div className="flex justify-center items-center gap-4 p-4 border rounded-lg shadow bg-card border-border text-muted-foreground hover:text-primary transition-colors">
              <Users className="w-12 h-12" />
              <div className="text-xl font-medium">
                Share <br />
                Materials
              </div>
            </div>
          </Link>
        </div>
      </section>

      <section className="py-16 px-4">
        <div className="container px-4 mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl md:text-4xl font-bold mb-2">Why Students Trust Us</h2>
            <p className="text-muted-foreground">Our commitment to quality and accessibility</p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="mx-auto w-full">
              <img className="rounded-xl w-full" src={studentsImage} alt="O/L Students" />
            </div>
            <div className="mx-auto w-full">
              <Accordion items={keyPoints} />
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16 px-4">
        <div className="container mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="text-3xl md:text-4xl font-bold mb-2">What You&apos;ll Find Here</h2>
            <p className="text-muted-foreground">
              Choose your subject and access everything you need
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="space-y-8">
              <div>
                <h5 className="text-2xl mb-4">Explore by Subject</h5>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                  {subjects.map(({ name, icon: Icon }) => (
                    <Link
                      key={name}
                      to={`/resources?subject=${encodeURIComponent(name)}`}
                      className="border rounded-lg p-4 flex gap-3 justify-center items-center hover:bg-muted transition-colors"
                    >
                      <Icon className="w-5 h-5" />
                      <div className="text-base font-medium">{name}</div>
                    </Link>
                  ))}
                </div>
              </div>
              <div>
                <h5 className="text-2xl">Recent Uploads</h5>
                <p className="text-muted-foreground">Latest public papers added to the library</p>
                {recentPapers.length > 0 ? (
                  <ul className="list-disc list-inside mt-4 space-y-1">
                    {recentPapers.map((p) => (
                      <li key={p.id}>
                        <Link to={`/resources/papers/${p.id}`} className="hover:underline text-amber-600">
                          {p.title}
                        </Link>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-muted-foreground mt-4">
                    Visit the Resources library to browse available papers, textbooks, and notes.
                  </p>
                )}
              </div>
              <Button asChild variant="outline" className="rounded-lg px-4 py-1 hover:bg-muted">
                <Link to="/resources">See All Resources</Link>
              </Button>
            </div>
            <div>
              <h5 className="text-2xl mb-4">Resource Types</h5>
              <div className="grid grid-cols-1 gap-4">
                <Link
                  to="/resources?tab=papers"
                  className="border rounded-lg p-4 flex gap-4 items-center hover:bg-muted transition-colors"
                >
                  <div>
                    <h6 className="font-semibold">Past Papers</h6>
                    <p className="text-muted-foreground text-sm">
                      Complete question papers across Sinhala, English, and Tamil mediums
                    </p>
                  </div>
                </Link>
                <Link
                  to="/resources?tab=textbooks"
                  className="border rounded-lg p-4 flex gap-4 items-center hover:bg-muted transition-colors"
                >
                  <div>
                    <h6 className="font-semibold">Textbooks</h6>
                    <p className="text-muted-foreground text-sm">
                      Official textbooks and reference books for all subjects
                    </p>
                  </div>
                </Link>
                <Link
                  to="/resources?tab=notes"
                  className="border rounded-lg p-4 flex gap-4 items-center hover:bg-muted transition-colors"
                >
                  <div>
                    <h6 className="font-semibold">Study Notes</h6>
                    <p className="text-muted-foreground text-sm">
                      Concise, exam-focused notes shared by teachers and students
                    </p>
                  </div>
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="relative py-16 px-4">
        <div className="container mx-auto px-4">
          <div className="bg-card border border-border rounded-lg p-12 text-center space-y-4">
            <h2 className="text-3xl font-bold">Start Your Journey to Success Today</h2>
            <p className="text-muted-foreground max-w-2xl mx-auto">
              Join students using OL-Poddo to access O/L study materials and prepare effectively.
            </p>
            <div className="pt-4">
              <Button asChild size="lg" className="bg-amber-500 hover:bg-amber-600 text-white">
                <Link to={user ? '/resources' : '/register'}>Get Started Now</Link>
              </Button>
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}

const keyPoints = [
  {
    title: 'Comprehensive Coverage',
    content:
      'Subjects, paper types, and mediums organized in one searchable library for Sri Lankan O/L students in Sinhala, English, and Tamil.',
  },
  {
    title: 'Easy to Navigate',
    content:
      'Filter by grade, subject, medium, paper type, and exam year so you find the right study material in seconds.',
  },
  {
    title: 'Community Supported',
    content:
      'Students and educators can contribute papers, textbooks, and revision notes to support learners across the country.',
  },
  {
    title: 'Always Free',
    content:
      'Every resource on this platform is free to access with no paywalls or subscriptions.',
  },
]
