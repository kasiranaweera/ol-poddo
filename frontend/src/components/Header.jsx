import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  Flame,
  Folder,
  FolderOpen,
  Home,
  Info,
  Key,
  LogOut,
  Menu,
  Moon,
  Sun,
  User,
  X,
} from 'lucide-react'
import * as HoverCard from '@radix-ui/react-hover-card'
import { NavigationMenu } from './common/NavigationMenu'
import { useTheme } from '../context/ThemeContext'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'
import { Button } from './common/Button'
import Logo from './Logo'
import Knowingz from '../assets/knowingz.png'

export const Header = () => {
  const { isDark, toggleTheme } = useTheme()
  const { user, logout } = useAuth()
  const { language, toggleLanguage } = useLanguage()
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [profileMenuOpen, setProfileMenuOpen] = useState(false)

  const navigate = useNavigate()

  const handleLogout = async (e) => {
    e?.preventDefault()
    setProfileMenuOpen(false)
    setMobileMenuOpen(false)
    await logout()
    navigate('/login')
  }

  return (
    <header className="sticky top-0 z-50 w-full border-b border-border/40 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div className="mx-auto px-4 h-16 flex items-center justify-between">
        {/* Logo */}
        <Link to="/" className="flex gap-4 items-center">
          <div className="flex gap-1 items-center">
            <img src={Knowingz} alt="Knowingz Logo" className="h-8 w-auto" />
            <p className="font-klarissa text-3xl hidden xl:block">KnowingZ</p>
          </div>
          <div className="border-x-2 border-border h-6" />
          <Logo height={36} width="auto" />
        </Link>

        {/* Desktop Navigation */}
        <nav className="hidden lg:flex items-center gap-8">
          <Link to="/" className="font-medium transition-colors hover:text-primary">
            {language === 'si' ? (
              <span style={{ fontFamily: '"Noto Serif Sinhala", serif', fontWeight: 600 }}>
                මුල් පිටුව
              </span>
            ) : (
              'Home'
            )}
          </Link>
          <Link to="/about" className="font-medium transition-colors hover:text-primary">
            {language === 'si' ? (
              <span style={{ fontFamily: '"Noto Serif Sinhala", serif', fontWeight: 600 }}>
                අපි ගැන
              </span>
            ) : (
              'About'
            )}
          </Link>

          <HoverCard.Root>
            <HoverCard.Trigger asChild>
              <Link to="/resources" className="font-medium transition-colors hover:text-primary">
                {language === 'si' ? (
                  <span style={{ fontFamily: '"Noto Serif Sinhala", serif', fontWeight: 600 }}>
                    සම්පත්
                  </span>
                ) : (
                  'Resources'
                )}
              </Link>
            </HoverCard.Trigger>

            <HoverCard.Portal>
              <HoverCard.Content
                sideOffset={8}
                align="center"
                className="z-50 p-4 rounded-lg shadow-lg bg-card border border-border"
              >
                <NavigationMenu
                  subjects={[
                    {
                      id: 'math',
                      name: 'Mathematics',
                      slug: 'math',
                      resources: {
                        pastPapers: [
                          { label: 'Math Past Papers', href: '/resources?tab=papers&subject=Mathematics' },
                        ],
                        textbooks: [
                          { label: 'Math Textbooks', href: '/resources?tab=textbooks&subject=Mathematics' },
                        ],
                        notes: [
                          { label: 'Math Notes', href: '/resources?tab=notes&subject=Mathematics' },
                        ],
                      },
                    },
                    {
                      id: 'sci',
                      name: 'Science',
                      slug: 'science',
                      resources: {
                        pastPapers: [
                          { label: 'Science Past Papers', href: '/resources?tab=papers&subject=Science' },
                        ],
                        textbooks: [
                          { label: 'Science Textbooks', href: '/resources?tab=textbooks&subject=Science' },
                        ],
                        notes: [
                          { label: 'Science Notes', href: '/resources?tab=notes&subject=Science' },
                        ],
                      },
                    },
                    {
                      id: 'eng',
                      name: 'English',
                      slug: 'english',
                      resources: {
                        pastPapers: [
                          { label: 'English Past Papers', href: '/resources?tab=papers&subject=English' },
                        ],
                        textbooks: [
                          { label: 'English Textbooks', href: '/resources?tab=textbooks&subject=English' },
                        ],
                        notes: [
                          { label: 'English Notes', href: '/resources?tab=notes&subject=English' },
                        ],
                      },
                    },
                  ]}
                  resourceTypes={[
                    {
                      key: 'pastPapers',
                      title: 'Past Papers',
                      description: 'Official past papers with marking schemes.',
                      examples: [],
                    },
                    {
                      key: 'textbooks',
                      title: 'Textbooks',
                      description: 'Curated textbooks and references.',
                      examples: [],
                    },
                    {
                      key: 'notes',
                      title: 'Revision Notes',
                      description: 'Exam-focused revision notes and guides.',
                      examples: [],
                    },
                  ]}
                />
              </HoverCard.Content>
            </HoverCard.Portal>
          </HoverCard.Root>

          <Link to="/donate" className="font-medium transition-colors hover:text-primary">
            {language === 'si' ? (
              <span style={{ fontFamily: '"Noto Serif Sinhala", serif', fontWeight: 600 }}>
                පරිත්‍යාග
              </span>
            ) : (
              'Donate'
            )}
          </Link>
        </nav>

        {/* Right Section */}
        <div className="flex items-center gap-3">
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleTheme}
            className="rounded-full border border-border"
            aria-label="Toggle theme"
          >
            {isDark ? <Sun size={20} /> : <Moon size={20} />}
          </Button>

          <Button
            variant="ghost"
            size="icon"
            onClick={toggleLanguage}
            className="rounded-full border border-border"
            aria-label="Toggle language"
          >
            <span className="text-sm font-semibold">{language === 'en' ? 'SI' : 'EN'}</span>
          </Button>

          <Button
            variant="ghost"
            size="icon"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="rounded-full border border-border lg:hidden"
            aria-label="Toggle menu"
          >
            {mobileMenuOpen ? <X /> : <Menu />}
          </Button>

          {!user ? (
            <div className="lg:flex items-center gap-2 hidden">
              <Button asChild variant="ghost" className="hidden sm:inline-flex border border-border">
                <Link to="/login">Login</Link>
              </Button>
              <Button asChild variant="default" className="hidden sm:inline-flex">
                <Link to="/register" className="text-white">
                  Sign Up
                </Link>
              </Button>
            </div>
          ) : (
            <button
              type="button"
              onClick={() => setProfileMenuOpen(!profileMenuOpen)}
              aria-label="Account menu"
              className="w-8 h-8 rounded-full bg-teal-500 flex items-center justify-center text-white text-sm font-semibold"
            >
              {user.username?.charAt(0).toUpperCase()}
            </button>
          )}
        </div>
      </div>

      {/* Profile Menu */}
      {profileMenuOpen && user && (
        <div className="border mx-4 absolute border-border right-0 rounded-lg w-60 bg-background/95 backdrop-blur">
          <nav className="container mx-auto px-4 py-4 flex flex-col gap-4">
            <div className="flex flex-col">
              <span className="text-sm font-medium">{user.username}</span>
              <span className="text-xs font-medium text-muted-foreground">{user.email}</span>
            </div>
            <div className="border-t border-border" />
            <Link
              to="/documents"
              className="text-sm font-medium transition-colors hover:text-primary"
              onClick={() => setProfileMenuOpen(false)}
            >
              <div className="flex items-center gap-2">
                <FolderOpen className="inline w-4" />
                <span>Documents</span>
              </div>
            </Link>
            <Link
              to="/account"
              className="text-sm font-medium transition-colors hover:text-primary"
              onClick={() => setProfileMenuOpen(false)}
            >
              <div className="flex items-center gap-2">
                <User className="inline w-4" />
                <span>Account</span>
              </div>
            </Link>
            <button
              type="button"
              className="text-left text-sm font-medium transition-colors hover:text-primary"
              onClick={handleLogout}
            >
              <div className="flex items-center gap-2">
                <LogOut className="inline w-4" />
                <span>Logout</span>
              </div>
            </button>
          </nav>
        </div>
      )}

      {/* Mobile Menu */}
      {mobileMenuOpen && (
        <div className="lg:hidden border mx-4 absolute border-border right-0 rounded-lg w-56 bg-background/95 backdrop-blur">
          <nav className="container mx-auto px-4 py-4 flex flex-col gap-4">
            <Link
              to="/"
              className="text-sm font-medium transition-colors hover:text-primary"
              onClick={() => setMobileMenuOpen(false)}
            >
              <div className="flex items-center gap-2">
                <Home className="inline w-4" />
                <span>Home</span>
              </div>
            </Link>
            <Link
              to="/about"
              className="text-sm font-medium transition-colors hover:text-primary"
              onClick={() => setMobileMenuOpen(false)}
            >
              <div className="flex items-center gap-2">
                <Info className="inline w-4" />
                <span>About Us</span>
              </div>
            </Link>
            <Link
              to="/resources"
              className="text-sm font-medium transition-colors hover:text-primary"
              onClick={() => setMobileMenuOpen(false)}
            >
              <div className="flex items-center gap-2">
                <Folder className="inline w-4" />
                <span>Resources</span>
              </div>
            </Link>
            <Link
              to="/donate"
              className="text-sm font-medium transition-colors hover:text-primary"
              onClick={() => setMobileMenuOpen(false)}
            >
              <div className="flex items-center gap-2">
                <Flame className="inline w-4" />
                <span>Donate</span>
              </div>
            </Link>
            <div className="border-t border-border" />
            {user ? (
              <>
                <Link
                  to="/documents"
                  className="text-sm font-medium transition-colors hover:text-primary"
                  onClick={() => setMobileMenuOpen(false)}
                >
                  <div className="flex items-center gap-2">
                    <FolderOpen className="inline w-4" />
                    <span>Documents</span>
                  </div>
                </Link>
                <Link
                  to="/account"
                  className="text-sm font-medium transition-colors hover:text-primary"
                  onClick={() => setMobileMenuOpen(false)}
                >
                  <div className="flex items-center gap-2">
                    <User className="inline w-4" />
                    <span>Account</span>
                  </div>
                </Link>
                <button
                  type="button"
                  className="text-left text-sm font-medium transition-colors hover:text-primary"
                  onClick={handleLogout}
                >
                  <div className="flex items-center gap-2">
                    <LogOut className="inline w-4" />
                    <span>Logout</span>
                  </div>
                </button>
              </>
            ) : (
              <Link
                to="/login"
                className="text-sm font-medium transition-colors hover:text-primary"
                onClick={() => setMobileMenuOpen(false)}
              >
                <div className="flex items-center gap-2">
                  <Key className="inline w-4" />
                  <span>Login</span>
                </div>
              </Link>
            )}
          </nav>
        </div>
      )}
    </header>
  )
}
