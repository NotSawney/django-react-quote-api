# Translation Services — Quote Request Demo

A focused, runnable demo of the core feature behind a translation-agency website
rebuild: a **Django REST Framework** backend exposing a quote-request API with
**file upload**, consumed by a **React (Vite)** frontend with a clean, B2B-styled
form.

It is intentionally scoped to the highest-risk, highest-value slice of the brief
(the functional quote/order form) so the architecture and code quality can be
judged on something real rather than a slide deck.

---

## What it demonstrates

| Brief requirement | Where it lives |
|---|---|
| Django backend with a clean REST API | `backend/quotes/` (model → serializer → viewset → router) |
| Functional order/quote form with **file upload** | `frontend/src/QuoteForm.jsx` + DRF `MultiPartParser` |
| Server-side validation (file type/size, business rules) | `backend/quotes/serializers.py` |
| Mobile-responsive, professional frontend | `frontend/src/index.css` (mobile-first, no UI kit) |
| Spam protection on a public endpoint | DRF anon throttling in `settings.py` |
| Staff workflow to manage submissions | Django admin (`backend/quotes/admin.py`) |
| Automated tests | `backend/quotes/tests.py` (6 passing) |

---

## Architecture at a glance

```
┌──────────────────────┐        multipart/form-data        ┌──────────────────────────┐
│  React + Vite (SPA)  │  ───────────────────────────────▶ │  Django REST Framework    │
│  QuoteForm.jsx       │      POST /api/quotes/             │  QuoteRequestViewSet      │
│  - controlled fields │ ◀───────────────────────────────  │  - serializer validation  │
│  - file input        │   201 + JSON  |  400 + field errs │  - MultiPartParser        │
└──────────────────────┘                                   │  - throttling / CORS      │
                                                            └─────────────┬─────────────┘
                                                                          │
                                                          ┌───────────────┴───────────────┐
                                                          │  SQLite (demo) → Postgres (prod)│
                                                          │  Uploads on disk → S3 (prod)    │
                                                          │  Django admin for staff review  │
                                                          └─────────────────────────────────┘
```

**Why this shape** — A decoupled SPA + REST API is the right call for a rebuild
that wants a modern UI without coupling it to the backend's release cycle. The
backend stays a thin, well-validated JSON boundary; the frontend can later grow
to the other 4–5 pages (Home, Services, About, Contact) as additional routes
hitting the same API. Validation lives on the **server** (never trust the
browser); the client mirrors a subset only for instant feedback.

**Production deltas** (called out in code comments, not implemented here to keep
the demo lean): swap SQLite → Postgres, local disk → S3 for uploads, lock
`GET /api/quotes/` behind staff auth (only `POST` is public), add email
notifications on new submissions, and serve the built SPA from a CDN.

---

## Run it locally

You need **Python 3.11+** and **Node 18+** (with `pnpm`).

### 1. Backend (Django API) — port 8000

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
python manage.py migrate
python manage.py createsuperuser   # optional — to browse the admin
python manage.py runserver 8000
```

API is now at `http://localhost:8000/api/quotes/` and the admin at
`http://localhost:8000/admin/`.

### 2. Frontend (React) — port 5173

```bash
cd frontend
copy .env.example .env          # macOS/Linux: cp .env.example .env
pnpm install
pnpm dev
```

Open `http://localhost:5173` and submit the form. With both servers running
you'll see the request land in the API response and (if you created a superuser)
in the Django admin.

---

## API reference

### `POST /api/quotes/`
Submit a quote request. Accepts `multipart/form-data` (for the file) or JSON.

| Field | Type | Required |
|---|---|---|
| `full_name` | string | ✅ |
| `email` | email | ✅ |
| `company` | string | — |
| `service_type` | `translation` \| `certified` \| `localization` \| `proofreading` \| `interpreting` | ✅ |
| `source_language` | string | ✅ |
| `target_language` | string | ✅ (must differ from source) |
| `word_count` | integer | — |
| `deadline` | date (`YYYY-MM-DD`) | — |
| `message` | string | ✅ *unless* a document is attached |
| `document` | file (`pdf/doc/docx/txt/odt/rtf`, ≤10 MB) | ✅ *unless* a message is provided |

**201** → the created record as JSON.
**400** → `{ "field_name": ["error message"] }`, rendered inline by the form.

### `GET /api/quotes/`
Lists submissions. *Open in this demo for review convenience; would be
staff-only in production.*

---

## Tests

```bash
cd backend
python manage.py test
```

Covers the happy path (with and without a file), rejected file types, the
same-language guard, the "message or document required" rule, and that the
public form can never set the internal `status` field.

---

*Demo by David Segovia — Django REST + React. Built to illustrate approach and
code quality for the translation-website rebuild.*
