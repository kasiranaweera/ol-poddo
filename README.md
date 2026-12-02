# OL-Poddo

An educational resource-sharing platform for Sri Lankan G.C.E. O/L students, evolving into an **AI-powered O/L Mathematics learning and misconception detection platform** (see [SYSTEM_PLAN.md](SYSTEM_PLAN.md)).

---

## Table of Contents

- [Overview](#overview)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Setup & Running Locally](#setup--running-locally)
- [Database Setup (Supabase PostgreSQL)](#database-setup-supabase-postgresql)
- [Environment Variables](#environment-variables)
- [Running Tests & Builds](#running-tests--builds)
- [API Endpoints](#api-endpoints)
- [Deployment Notes](#deployment-notes)

---

## Overview

### Currently Implemented (Phase 0 Stabilized)
- **Authentication & Accounts:** Registration with email verification, JWT access/refresh tokens with automatic 401 refresh, password reset flow (`/forgot-password` & `/reset-password`), Google OAuth2 sign-in, and account management (`/api/users/*`).
- **Role-Based Access Control:** `student`, `teacher`, `content_manager`, and `admin` roles (`POST /api/grades` and `POST /api/subjects` restricted to `admin` / `content_manager`).
- **Resource Library:** Browse, search, and filter Past Papers, Model Papers, Textbooks, and Study Notes by grade, subject, medium (`sinhala`, `english`, `tamil`), paper type, and exam year.
- **Google Drive Document Storage:** Service-account Google Drive upload, preview, thumbnail, and direct download redirection (`/api/files/*`), with automatic mock fallback when Drive credentials are absent in local dev.
- **Personal Document Management:** View and delete user-owned uploads (`/documents`) including owner-only access to private materials.
- **UI & Accessibility Foundations:** Dark/light theme support, English/Sinhala (`en` / `si`) language toggle, and responsive Tailwind CSS + Radix UI components.
- **Backend Community Foundations:** API routers/models for `/api/resources`, `/api/notes`, `/api/forum`, and `/api/questions` (frontend integration planned in later phases).

---

## Tech Stack

- **Backend:** FastAPI `0.104.1`, SQLAlchemy `2.0.36`, Alembic `1.14.0`, `psycopg[binary]` `3.2.3`, Pydantic `>=2.10`, `python-jose`, `passlib[bcrypt]`, Google API Python Client
- **Database:** Supabase-hosted PostgreSQL (used strictly as a managed PostgreSQL host; SQLite is restricted to `ENVIRONMENT=test`)
- **Frontend:** React `18.3.1`, Vite `5.2.0`, React Router DOM `6.24.0`, Tailwind CSS `3.4.1`, Radix UI, Lucide React
- **Testing:** `pytest` + `httpx` (backend), `vitest` + `@testing-library/react` (frontend)
- **Hosting Config:** Vercel (`backend/vercel.json`, `frontend/vercel.json`)

---

## Project Structure

```text
ol-poddo/
├── Makefile                        # Setup, migration, dev, test, and build shortcuts
├── README.md
├── SYSTEM_PLAN.md                  # Full product, AI/ML research, and phase roadmap
├── docs/
│   └── architecture/
│       └── supabase_postgres_setup.md
├── backend/
│   ├── alembic.ini                 # Alembic configuration
│   ├── main.py                     # FastAPI app factory & local entrypoint
│   ├── requirements.txt            # Production Python dependencies
│   ├── requirements-dev.txt        # Production + pytest/httpx test dependencies
│   ├── vercel.json                 # Vercel Python 3.13 serverless config
│   ├── .env.example                # Backend environment template
│   ├── .env.production             # Production env template (placeholders only)
│   ├── api/
│   │   ├── index.py                # Vercel ASGI entrypoint
│   │   └── requirements.txt
│   ├── core/
│   │   ├── config.py               # Env-driven settings & PostgreSQL URL normalization
│   │   ├── database.py             # SQLAlchemy engine (NullPool/SSL support for Supabase)
│   │   ├── email.py                # SMTP verification & password reset emails
│   │   ├── google_drive.py         # Service-account Google Drive manager
│   │   ├── google_drive_oauth.py   # Personal OAuth2 Drive helper
│   │   ├── logging.py              # Structured logging with request IDs
│   │   ├── rate_limit.py           # In-memory rate limiter for auth & uploads
│   │   └── security.py             # Bcrypt, JWT, optional auth & role guards
│   ├── migrations/                 # Alembic migration scripts (0001, 0002, ...)
│   ├── models/                     # SQLAlchemy ORM models
│   ├── schemas/                    # Pydantic v2 validation schemas
│   ├── services/                   # Domain services (document validation/serialization)
│   ├── routes/                     # FastAPI routers (auth, users, documents, files, community)
│   └── tests/                      # Backend pytest suite
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── vercel.json                 # SPA rewrite & Vite build settings
    ├── .env.example                # Frontend environment template
    └── src/
        ├── App.jsx
        ├── context/                # AuthContext, ThemeContext, LanguageContext
        ├── features/papers/        # DocumentCard & paper constants
        ├── services/               # fetch clients (auto 401 refresh), auth/document/user APIs
        ├── components/             # Header, Footer, Logo, common UI components
        ├── pages/                  # Home, About, Resources, Paper, Donate, Documents, Auth pages
        └── tests/                  # Vitest + React Testing Library tests
```

---

## Prerequisites

- **Python:** 3.12+ (recommended)
- **Node.js:** 18+ (tested with Node 24)
- **PostgreSQL:** A Supabase project (used purely as managed PostgreSQL; see below)

---

## Setup & Running Locally

### Option A: Using `Makefile` (Recommended)

1. **Install backend & frontend dependencies:**
   ```bash
   make setup
   ```
2. **Configure environment files:**
   - Copy `backend/.env.example` to `backend/.env` and set your Supabase PostgreSQL `DATABASE_URL`, `MIGRATION_DATABASE_URL`, `SECRET_KEY`, and Google credentials.
   - Copy `frontend/.env.example` to `frontend/.env`.
3. **Run database migrations:**
   ```bash
   make migrate
   ```
4. **Start the development servers (in two terminals):**
   ```bash
   make dev-backend    # http://localhost:8000 (Swagger: /api/docs)
   make dev-frontend   # http://localhost:5173
   ```

### Option B: Manual Steps

**Backend:**
```bash
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements-dev.txt
cp backend/.env.example backend/.env   # edit with your Supabase & app values
cd backend && .venv/bin/alembic upgrade head
cd .. && backend/.venv/bin/uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

---

## Database Setup (Supabase PostgreSQL)

OL-Poddo uses Supabase **strictly as a managed PostgreSQL host** (Supabase Auth, Storage, Realtime, and `supabase-js` are not used). SQLite is disabled outside `ENVIRONMENT=test`.

1. In Supabase **Connect → Connection string (Type: `URI`)**:
   - Copy **Transaction pooler** (port `6543`) for `DATABASE_URL` (runtime).
   - Copy **Session pooler** (port `5432`) for `MIGRATION_DATABASE_URL` (Alembic migrations).
   - Percent-encode any special characters in the database password (`!` → `%21`, `@` → `%40`, `#` → `%23`).
2. Run migrations:
   ```bash
   cd backend
   MIGRATION_DATABASE_URL='postgresql://postgres.<project-ref>:<encoded-password>@<pooler-host>:5432/postgres?sslmode=require' \
     .venv/bin/alembic upgrade head
   ```
3. Disable the Supabase Data API or run the Row Level Security (RLS) lockdown script documented in [docs/architecture/supabase_postgres_setup.md](docs/architecture/supabase_postgres_setup.md).

---

## Environment Variables

- **Backend:** See [backend/.env.example](backend/.env.example) and [backend/.env.production](backend/.env.production).
  - Required for runtime: `ENVIRONMENT`, `DATABASE_URL`, `SECRET_KEY`.
  - Required for Alembic: `MIGRATION_DATABASE_URL` (Session Pooler `:5432` or Direct connection).
  - Required on Vercel serverless for Drive uploads: `GOOGLE_SERVICE_ACCOUNT_INFO` (inline JSON or base64), plus `USE_NULL_POOL=true`.
- **Frontend:** See [frontend/.env.example](frontend/.env.example).
  - `VITE_API_URL` (development, e.g. `http://localhost:8000/api`)
  - `VITE_API_URL_PROD` (production build, e.g. `https://ol-poddo-backend.vercel.app/api`)

> **Important:** Never commit real secrets (`.env`, `backend/keys/*.json`, `backend/*.db`) to version control.

---

## Running Tests & Builds

```bash
make test            # Run all backend and frontend tests
make test-backend    # backend/.venv/bin/pytest backend/tests -v
make test-frontend   # cd frontend && npm test
make build           # Build frontend production bundle (frontend/dist/)
```

---

## API Endpoints

Interactive OpenAPI docs are available at `http://localhost:8000/api/docs` and `http://localhost:8000/api/redoc`.

- **Health & Status:** `GET /api/health`, `GET /api/status`
- **Auth (`/api/auth`):** `/register`, `/verify-email`, `/login`, `/refresh`, `/logout`, `/forgot-password`, `/reset-password`, `/me`, `/google/auth-url`, `/google/callback`
- **Users (`/api/users`):** `GET /profile`, `PUT /profile`, `GET /profile/{username}`, `POST /change-password`, `POST /deactivate`, `DELETE ""`
- **Taxonomy (`/api`):** `GET /grades`, `GET /grades/{grade_id}`, `GET /grades/{grade_id}/subjects`, `POST /grades`, `POST /subjects` *(admin / content_manager)*
- **Documents (`/api`):**
  - Papers: `POST /papers/upload`, `GET /papers`, `GET /papers/my`, `GET /papers/{paper_id}`, `DELETE /papers/{paper_id}`
  - Textbooks: `POST /textbooks/upload`, `GET /textbooks`, `GET /textbooks/my`, `GET /textbooks/{textbook_id}`, `DELETE /textbooks/{textbook_id}`
  - Study Notes: `POST /study-notes/upload`, `GET /study-notes`, `GET /study-notes/my`, `GET /study-notes/{note_id}`, `DELETE /study-notes/{note_id}`
- **Drive Files (`/api/files`):** `GET /download/{file_id}`, `GET /preview/{file_id}`, `GET /thumbnail/{file_id}`, `GET /info/{file_id}`
- **Community (Backend API):** `/api/resources`, `/api/notes`, `/api/forum`, `/api/questions`

---

## Deployment Notes

- **Backend (Vercel):** Configured via [backend/vercel.json](backend/vercel.json) (`backend/api/index.py`). Set `ENVIRONMENT=production`, `DATABASE_URL` (`:6543` Transaction Pooler), `USE_NULL_POOL=true`, `SECRET_KEY`, `FRONTEND_URL`, `CORS_ORIGINS`, `ALLOWED_HOSTS`, and `GOOGLE_SERVICE_ACCOUNT_INFO` in Vercel Environment Variables.
- **Frontend (Vercel):** Configured via [frontend/vercel.json](frontend/vercel.json) with SPA fallback rewrites (`/(.*) -> /index.html`). Set `VITE_API_URL_PROD` to your deployed backend `/api` URL.

---

**Built by Kasi Ranaweera for Sri Lankan O-Level students.**
