# Supabase PostgreSQL Setup & Security Guide (Database-Only Policy)

Per `SYSTEM_PLAN.md` Section 7.4, Supabase is used **solely as the managed PostgreSQL database host**.
Supabase Auth, Supabase Storage, Realtime, Edge Functions, and `supabase-js` are **not** used.

## 1. Configured Supabase Pooler Endpoints

- **Transaction Pooler (Runtime — `DATABASE_URL`):**
  `postgresql://postgres.hhpzvpaxahtlpromiiwi:[YOUR-DATABASE-PASSWORD]@aws-1-ap-southeast-2.pooler.supabase.com:6543/postgres?sslmode=require`
- **Session Pooler (Alembic Migrations — `MIGRATION_DATABASE_URL`):**
  `postgresql://postgres.hhpzvpaxahtlpromiiwi:[YOUR-DATABASE-PASSWORD]@aws-1-ap-southeast-2.pooler.supabase.com:5432/postgres?sslmode=require`

> If your database password contains special characters (`@`, `#`, `%`, `/`, `?`, `:`), percent-encode them before placing them in the URI.

## 2. Run Alembic Migrations Against Supabase

From `backend/`, run migrations using the **Session Pooler (`:5432`)**:

```bash
cd backend
MIGRATION_DATABASE_URL="postgresql://postgres.hhpzvpaxahtlpromiiwi:<ENCODED_PASSWORD>@aws-1-ap-southeast-2.pooler.supabase.com:5432/postgres?sslmode=require" \
  .venv/bin/alembic upgrade head
```

## 3. Disable PostgREST Data API or Enforce RLS

Because Supabase exposes a PostgREST Data API over `public` by default, either:
1. Disable the Data API in **Supabase Project Settings → Data API**, **or**
2. Run the following SQL in the **Supabase SQL Editor** to enable Row Level Security (RLS) on every table with no permissive `anon`/`authenticated` policies:

```sql
DO $$
DECLARE
    tbl text;
BEGIN
    FOR tbl IN
        SELECT tablename
        FROM pg_tables
        WHERE schemaname = 'public'
    LOOP
        EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY;', tbl);
    END LOOP;
END $$;
```

Because FastAPI connects via PostgreSQL (`DATABASE_URL`) rather than PostgREST, enabling RLS without `anon`/`authenticated` policies blocks all external Supabase Data API access while allowing backend queries to operate normally.

## 4. Vercel Environment Variables

Set these in **Vercel Dashboard → Backend Project → Settings → Environment Variables**:
- `ENVIRONMENT=production`
- `DATABASE_URL` = Transaction Pooler URI (`:6543`) with your real password
- `USE_NULL_POOL=true`
- `SECRET_KEY` = strong random key
- `FRONTEND_URL=https://ol-poddo.vercel.app`
- `CORS_ORIGINS=https://ol-poddo.vercel.app,https://www.ol-poddo.vercel.app`
- `GOOGLE_SERVICE_ACCOUNT_INFO` = service account JSON contents (or base64)
- `GOOGLE_DRIVE_PAPERS_FOLDER_ID`, `GOOGLE_DRIVE_TEXTBOOKS_FOLDER_ID`, `GOOGLE_DRIVE_NOTES_FOLDER_ID`
- `GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_OAUTH_CLIENT_SECRET`, `GOOGLE_OAUTH_REDIRECT_URI`
