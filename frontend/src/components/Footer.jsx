import React from 'react'
import { Link } from 'react-router-dom'
import Logo from './Logo'

export const Footer = () => {
  const currentYear = new Date().getFullYear()

  return (
    <footer className="border-t border-border/40 bg-background">
      <div className="container mx-auto px-4 py-12">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-8">
          <div className="md:col-span-1">
            <Logo height={36} width="auto" />
            <p className="text-sm text-muted-foreground mt-3">
              Dedicated to providing free, quality educational resources to all O/L students in Sri
              Lanka, regardless of their location or economic background.
            </p>
          </div>

          <div className="md:col-span-2 grid grid-cols-3 gap-8 text-center">
            <div>
              <h3 className="font-semibold mb-4">Product</h3>
              <ul className="space-y-2 text-sm">
                <li>
                  <Link to="/" className="text-muted-foreground hover:text-primary transition-colors">
                    Home
                  </Link>
                </li>
                <li>
                  <Link
                    to="/about"
                    className="text-muted-foreground hover:text-primary transition-colors"
                  >
                    About Us
                  </Link>
                </li>
                <li>
                  <Link
                    to="/resources"
                    className="text-muted-foreground hover:text-primary transition-colors"
                  >
                    Resources
                  </Link>
                </li>
                <li>
                  <Link
                    to="/donate"
                    className="text-muted-foreground hover:text-primary transition-colors"
                  >
                    Donate
                  </Link>
                </li>
                <li>
                  <Link
                    to="/account"
                    className="text-muted-foreground hover:text-primary transition-colors"
                  >
                    Profile
                  </Link>
                </li>
              </ul>
            </div>

            <div>
              <h3 className="font-semibold mb-4">Subjects</h3>
              <ul className="space-y-2 text-sm">
                {['Mathematics', 'Science', 'Sinhala', 'English'].map((subject) => (
                  <li key={subject}>
                    <Link
                      to={`/resources?subject=${encodeURIComponent(subject)}`}
                      className="text-muted-foreground hover:text-primary transition-colors"
                    >
                      {subject}
                    </Link>
                  </li>
                ))}
                <li>
                  <Link
                    to="/resources"
                    className="text-muted-foreground hover:text-primary transition-colors"
                  >
                    All Subjects
                  </Link>
                </li>
              </ul>
            </div>

            <div>
              <h3 className="font-semibold mb-4">Support</h3>
              <ul className="space-y-2 text-sm">
                <li>
                  <Link
                    to="/about"
                    className="text-muted-foreground hover:text-primary transition-colors"
                  >
                    Our Mission
                  </Link>
                </li>
                <li>
                  <Link
                    to="/donate"
                    className="text-muted-foreground hover:text-primary transition-colors"
                  >
                    Contribute Materials
                  </Link>
                </li>
                <li>
                  <Link
                    to="/login"
                    className="text-muted-foreground hover:text-primary transition-colors"
                  >
                    Sign In
                  </Link>
                </li>
              </ul>
            </div>
          </div>
        </div>

        <div className="border-t border-border/40 pt-8">
          <div className="flex flex-col justify-between items-center text-sm text-muted-foreground">
            <p>&copy; {currentYear} | OL-Poddo | All rights reserved.</p>
            <p>Powered by Knowingz</p>
          </div>
        </div>
      </div>
    </footer>
  )
}
