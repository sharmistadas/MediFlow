# MediFlow – Healthcare Management System

> **An independent educational full-stack project:** React + Bootstrap 5 + FastAPI + SQLite + OpenAI (optional RAG chatbot).  
> Built for college practicals, project demonstrations and technical interview preparation.

![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-6%20%2B%208-646CFF?logo=vite&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)
![pytest](https://img.shields.io/badge/tests-96%20passed-2E8B57?logo=pytest&logoColor=white)

**Important disclaimer:** MediFlow is an **independent educational demo**. It is **not** affiliated with or an official application of Apollo Hospitals. Hospital address and specialty names are public reference information; all patients, doctors, appointments, payments and chat records are **fictional synthetic demo data**. The chatbot refuses diagnosis and prescription requests.

---

## Table of Contents

1. [Project Title](#1-project-title)
2. [Project Overview](#2-project-overview)
3. [Live Demo](#3-live-demo)
4. [Project Screenshots](#4-project-screenshots)
5. [Features](#5-features)
6. [Technology Stack](#6-technology-stack)
7. [System Architecture](#7-system-architecture)
8. [Project Folder Structure](#8-project-folder-structure)
9. [Installation and Setup](#9-installation-and-setup)
10. [Environment Variables](#10-environment-variables)
11. [API Documentation](#11-api-documentation)
12. [User Roles and Permissions](#12-user-roles-and-permissions)
13. [Database Design](#13-database-design)
14. [Deployment Guide](#14-deployment-guide)
15. [Testing](#15-testing)
16. [Troubleshooting](#16-troubleshooting)
17. [Interview Preparation](#17-interview-preparation)
18. [Future Enhancements](#18-future-enhancements)
19. [Contributing](#19-contributing)
20. [License](#20-license)
21. [Author and Contact](#21-author-and-contact)

---

## 1. Project Title

**MediFlow – Healthcare Management System**

**Tagline:** *One platform for hospital operations, role-based workspaces and AI-assisted hospital enquiries.*

**Repository:** [github.com/sharmistadas/MediFlow](https://github.com/sharmistadas/MediFlow)  
**Active development branch:** `dev/mediflow-deployment` (work in progress; `main` kept stable)

---

## 2. Project Overview

### What is MediFlow?

MediFlow is a full-stack hospital management demo with three connected sides:

- **Public healthcare site** (`/`, `/explore-features`) — landing page, about, services, 10 feature cards with detail modals and role-based login portal selection.
- **Four role-based workspaces** — Admin (`/login/admin` → `/dashboard`), Doctor (`/login/doctor` → `/doctor`), Employee (`/login/employee` → `/employee`, aliases of `/staff/*`) and Patient (`/login` → `/patient`). Each workspace is protected by React route guards **and** FastAPI role-based access control (RBAC).
- **Patient enquiry chatbot** (`/chatbot`) — Retrieval-Augmented Generation (RAG) over hospital knowledge documents stored in SQLite, with source references and medical-advice guardrails.

### Why was it developed?

To learn and demonstrate a complete, realistic full-stack workflow in one project: relational schema design, parameterized SQL, REST APIs, JWT authentication, password hashing, RBAC, CORS, rate limiting, React SPA routing, document ingestion, embeddings and RAG, automated tests, and cloud deployment — without requiring a paid database server or a separate vector database.

### What problems does it solve?

| Hospital problem | MediFlow feature |
|---|---|
| Fragmented patient registration and records | Centralized patient, doctor and department CRUD with search and filters |
| Double-booked doctor slots | `UNIQUE (doctor_id, appointment_date, appointment_time)` + `BEGIN IMMEDIATE` transactions |
| Unclear role boundaries | JWT + bcrypt + four-role RBAC on frontend routes and backend endpoints |
| Repeated phone enquiries about hospital info | SQL-backed RAG chatbot with source references and "I do not have that information" fallback |
| Manual daily/revenue reporting | PDF and DOCX exports scoped by role |
| Emergency and scan coordination | Emergency triage, scanning schedules, report uploads and notifications |

### Real-world applications

The architecture maps to real hospital information systems: front-desk registration, OPD appointment scheduling, doctor schedules, diagnostic workflow, emergency triage, revenue tracking and an internal knowledge assistant. For actual clinical use, you would replace SQLite with a managed relational database, add audit logs, encrypted PHI storage, HIPAA/DPDP compliance, OAuth2/SSO and verified staff/doctor identities.

---

## 3. Live Demo

> **Deployment status:** Vercel and Render deployment configurations are prepared on `dev/mediflow-deployment`, but **live deployment has not been executed yet** because external account authorization has not been granted. The placeholders below become active after deployment; no live URL is claimed here.

| Resource | URL | Status |
|---|---|---|
| Vercel frontend | `https://<your-vercel-project>.vercel.app` | **Pending deployment** — set `VITE_API_URL` to the Render backend URL |
| Render backend | `https://<your-render-service>.onrender.com` | **Pending deployment** — deploy `render.yaml` or Web Service with `rootDir: backend` |
| Render API health check | `https://<your-render-service>.onrender.com/api/health` | **Pending deployment** |
| Swagger UI (FastAPI) | `https://<your-render-service>.onrender.com/docs` | **Pending deployment** (local: `http://127.0.0.1:8010/docs`) |
| ReDoc | `https://<your-render-service>.onrender.com/redoc` | **Pending deployment** (local: `http://127.0.0.1:8010/redoc`) |

**Database:** SQLite 3, single file `backend/data/mediflow.db` (19 tables, 2 SQL views). On Render, a **persistent disk** mounted at `/opt/render/project/src/backend/data` keeps the file across restarts (paid plan required; free plan SQLite is ephemeral and re-seeded). **No database credentials or connection strings are stored in the repository.**

**Local demo credentials** (seeded automatically on first backend start; fictional demo accounts only):

| Portal | Login URL | ID / username | Email | Password |
|---|---|---|---|---|
| Admin | `/login/admin` | `ADM-0001` or `admin` | `admin@mediflow.local` | `admin123` |
| Doctor | `/login/doctor` | `DOC-0001` or `doctor1` | `doctor1@mediflow.local` | `doctor123` |
| Employee (`staff`) | `/login/employee` | `EMP-0001` or `staff` | `staff@mediflow.local` | `staff123` |
| Patient | `/login` → Patient Login | `PAT-0001` | — | `patient123` |

> Change demo passwords before exposing any real deployment to the internet. Never commit `.env` files.

---

## 4. Project Screenshots

Actual screenshots captured from the **production Vite build** (`npm run build` + `vite preview`) connected to the live local FastAPI backend and SQLite database. No mockups or fabricated images.

### Landing and login

| Landing page | Explore Features & portal selection | Admin login portal |
|---|---|---|
| ![MediFlow landing page](docs/screenshots/01-landing.png) | ![Explore features and login portal cards](docs/screenshots/02-explore-features.png) | ![Admin login](docs/screenshots/03-admin-login.png) |

### Role dashboards and panels

| Admin dashboard | Admin portal (staff & payments) | Doctor dashboard |
|---|---|---|
| ![Admin dashboard](docs/screenshots/04-admin-dashboard.png) | ![Admin portal](docs/screenshots/05-admin-portal.png) | ![Doctor dashboard](docs/screenshots/06-doctor-dashboard.png) |

| Employee dashboard | Patient dashboard |
|---|---|
| ![Employee dashboard](docs/screenshots/07-employee-dashboard.png) | ![Patient dashboard](docs/screenshots/08-patient-dashboard.png) |

---

## 5. Features

### Authentication and role-based access
- Separate login pages for **Admin**, **Doctor**, **Employee** (`staff` role) and **Patient**.
- Login accepts role code (`ADM-0001`, `DOC-0001`, `EMP-0001`), numeric ID, username or seeded email.
- bcrypt password hashing, JWT HS256 tokens, Show/Hide Password and **Remember Me** (14-day token expiry vs 60-minute default).
- Wrong-portal login is rejected by the API; protected React routes redirect unauthorized roles to their own home.

### Admin workspace
- Dashboard aggregates from SQL: total patients, doctors, departments, appointments, today's appointments, and pending / confirmed / completed / cancelled breakdown.
- Patient management: add, list, search (name / phone / email), city filter, view profile and appointment history, update, delete (cascades appointments).
- Doctor and department management: CRUD, department-wise doctor listing, doctor catalog (`is_demo` marks fictional records).
- Appointment management: book, list, filter by status/date, update status, cancel, delete.
- Admin Portal: staff accounts, payments and revenue, notifications, emergency triage.
- Document management: PDF/TXT upload (10 MB), chunking, embeddings, re-index, delete.
- AI Enquiry chatbot and PDF/DOCX report exports.

### Doctor workspace
- Personal stats, appointment schedule, authorized patient list and patient detail view.
- Availability slots (boolean `is_available` parsed safely), medical reports, video consultation links, emergency cases.

### Employee / Staff workspace
- `/employee/*` routes are aliases of `/staff/*`; Employee Portal maps to backend `staff` role.
- Patient registration, scanning appointments, doctor availability, medical report upload/download, emergency requests, notifications, and daily/revenue/patient exports.

### Patient workspace
- Personal dashboard with appointments, scans, reports, video consultation booking and emergency assistance.
- Patient data is isolated: a patient can only read their own dashboard and records.

### AI chatbot (RAG)
- Suggested questions, message history by session key, source references, clear conversation.
- Document loader → sentence-aware chunker → embeddings stored as JSON text in SQLite → cosine + lexical hybrid retrieval → guarded prompt → OpenAI chat model.
- **Offline mode:** when `OPENAI_API_KEY` is missing or a placeholder, deterministic hash embeddings and extractive answers keep the demo runnable. When a real key is configured, provider failures return safe structured errors (429/502/503/504) instead of fake success.

### Security
- Parameterized sqlite3 queries (`?` placeholders, never f-string user values), Pydantic v2 validation, file type/size checks, per-IP sliding-window rate limiting (120 req/min default), CORS allow-list, secret redaction in OpenAI errors, generic 500 responses, `.gitignore` excluding `.env` and `*.db`.

---

## 6. Technology Stack

| Layer | Technology | Purpose in MediFlow |
|---|---|---|
| Frontend UI | **React 19**, JavaScript (JSX), HTML5, CSS3 | Component-based SPA for public site and four portals |
| Styling | **Bootstrap 5** + custom CSS (`frontend/src/assets/index.css`) | Responsive grid, forms, cards, modals, dark medical-green identity |
| Routing | **React Router DOM 7** | Client-side routes, route guards, `/employee/*` aliases, SPA refresh support |
| HTTP client | **Axios** | `frontend/src/services/api.js` base URL, JWT Bearer interceptor, 401 handling |
| Icons | **React Icons** | UI iconography (no emojis in UI) |
| Build tool | **Vite 6** (`frontend/`) and **Vite 8** (root wrapper via `src/main.jsx`) | Fast dev server and production bundling; root config uses `resolve.dedupe` to avoid duplicate React copies |
| Backend | **Python 3.11+**, **FastAPI**, **Pydantic v2**, **Uvicorn** | Async-capable REST API, validation, OpenAPI docs (`/docs`), ASGI serving |
| Database | **SQLite 3** via Python stdlib `sqlite3` | Single-file relational DB with constraints, indexes, views, transactions; no DB server needed |
| Auth | **bcrypt**, **PyJWT** (HS256) | Password hashing and signed stateless tokens with role claims |
| Configuration | **python-dotenv**, **pydantic-settings**, **uv** | Typed env config anchored to absolute `backend/.env`; fast dependency resolution via `backend/uv.lock` |
| AI / RAG | **OpenAI Python SDK** (pinned `3.73.0` in `backend/uv.lock`), custom Python RAG | Chat completions + embeddings; cosine + lexical retrieval without a vector DB |
| Documents | **pypdf**, **reportlab**, **python-docx**, **python-multipart** | PDF text extraction, PDF/DOCX exports, file uploads |
| Testing | **pytest**, FastAPI `TestClient` | 96 passing tests across auth, CRUD, RBAC, RAG, portal workflows and audit regressions |
| Hosting | **Vercel** (frontend), **Render** (backend), **GitHub** (source) | Static SPA hosting, Python Web Service, Git-based auto-deploy |

**Explicitly not used:** PostgreSQL, psycopg, pgvector, SQLAlchemy ORM, MongoDB, Firebase, ChromaDB, Pinecone, Redis or any separate vector database.

---

## 7. System Architecture

```mermaid
flowchart LR
  subgraph Browser["Browser (React 19 + Bootstrap 5 SPA)"]
    UI["Public pages, 4 role portals, Axios services, AuthContext"]
  end

  subgraph Vercel["Vercel (Static SPA)"]
    SPA["vercel.json → frontend/dist\nSPA rewrite /(.*) → /index.html"]
  end

  subgraph Render["Render Web Service (FastAPI)"]
    MW["CORSMiddleware (outermost)\n+ per-IP rate limit (/api)"]
    API["12 routers: auth, patients, doctors, departments,\nappointments, dashboard, portal, reports_export,\nchat, documents, ai, health"]
    SVC["Services + Pydantic schemas + RBAC deps\n+ bcrypt / JWT / OpenAI client"]
    RAG["RAG pipeline: loader → chunker →\nembeddings → hybrid retrieval → LLM"]
  end

  DB[("SQLite mediflow.db\n19 tables + 2 views\nRender persistent disk")]
  OPENAI["OpenAI API\n(optional, real sk- key)"]

  UI -->|"HTTPS + Bearer JWT"| SPA
  SPA -->|"POST/GET /api/*"| MW
  MW --> API --> SVC
  SVC -->|"parameterized SQL"| DB
  SVC --> RAG
  RAG -->|"embeddings_json in SQL"| DB
  RAG -->|"HTTPS (when configured)"| OPENAI
```

### How an API request travels

1. Browser sends `fetch`/Axios request to `VITE_API_URL` (Vercel sets this to the Render URL in production).
2. `frontend/src/services/api.js` attaches `Authorization: Bearer <mediflow_token>` from `localStorage`.
3. FastAPI applies **CORSMiddleware outermost** (registered after the rate-limit middleware so even HTTP 429 responses include CORS headers).
4. Per-IP sliding-window rate limiter allows up to `RATE_LIMIT_PER_MINUTE` requests per 60 seconds on `/api`.
5. Router checks JWT signature/expiry and role dependency (`get_current_admin`, `_catalog_reader`, etc.); unauthorized roles get `403`.
6. Pydantic v2 validates the request body/query; invalid data returns `422` with field errors.
7. Service executes parameterized `sqlite3` queries with `PRAGMA foreign_keys = ON` and `busy_timeout`; bookings use `BEGIN IMMEDIATE`.
8. Response returns JSON (or PDF/DOCX `FileResponse`), logged by Uvicorn. A `401` response clears frontend tokens and redirects to `/login`.

### RAG request flow (`POST /api/chat`)

`chat_service` saves the user message → `retriever` sanitizes the question and embeds it → SQL view `v_ready_chunks` loads ready chunks from SQLite → Python computes cosine + lexical hybrid score, applies `RAG_THRESHOLD` (0.22) and `RAG_TOP_K` (3) → `llm_service` builds a guarded context-only prompt → OpenAI (or documented offline extractive mode) produces an answer with `sources_json` → saved in `chat_messages` and rendered with source chips in React.

---

## 8. Project Folder Structure

```text
MediFlow/
├── README.md                       # This document
├── vercel.json                     # Vercel frontend build + SPA rewrite
├── render.yaml                     # Render backend Blueprint
├── docker-compose.yml              # Local Docker alternative
├── index.html                      # Root Vite HTML entry (imports frontend/src)
├── package.json / package-lock.json# Root Vite wrapper dependencies
├── vite.config.js                  # React dedupe configuration
├── src/main.jsx                    # Wrapper importing ../frontend/src/App
├── .env.example                    # Frontend env template (root wrapper)
├── .gitignore                      # Excludes .env, *.db, node_modules, .venv, dist
├── frontend/
│   ├── package.json                # Canonical frontend dependencies (Vite 6)
│   ├── vite.config.js
│   ├── index.html / .env.example
│   ├── public/
│   └── src/
│       ├── App.jsx                 # All routes + Protected role guards
│       ├── main.jsx
│       ├── assets/index.css
│       ├── components/             # Alert, Topbar, Sidebar, BrandLogo, FeatureCard,
│       │                           # PortalCard, PortalLoginLayout, DataTable, Modal...
│       ├── config/loginPortals.jsx # Admin / Doctor / Employee portal definitions
│       ├── context/AuthContext.jsx
│       ├── data/features.jsx
│       ├── hooks/                  # useApi.js, useAuth.js
│       ├── layouts/MainLayout.jsx
│       ├── pages/                  # Landing, ExploreFeatures, Login, AdminLogin,
│       │                           # DoctorLogin, EmployeeLogin, Dashboard,
│       │                           # AdminPortal, StaffDashboard, DoctorDashboard,
│       │                           # PatientDashboard, Patients, Doctors,
│       │                           # Departments, Appointments, Chatbot, Documents...
│       ├── services/               # api.js + domain service modules
│       └── utils/                  # format.js, roles.js
├── backend/
│   ├── pyproject.toml / uv.lock    # Python dependencies (uv)
│   ├── Dockerfile
│   ├── .env.example                # Safe env template (never commit .env)
│   ├── app/
│   │   ├── main.py                 # FastAPI entry, middleware, exception handlers
│   │   ├── cli.py                  # check-openai, reindex-embeddings commands
│   │   ├── api/                    # 12 routers
│   │   ├── core/                   # config, security, logging, openai_client
│   │   ├── database/               # connection, schema_check, seed_check
│   │   ├── models/domain.py
│   │   ├── rag/                    # document_loader, text_chunker, embedding_service,
│   │   │                           # vector_store, retriever, llm_service, rag_pipeline
│   │   ├── schemas/                # Pydantic v2 models
│   │   └── services/               # Business logic and SQL repositories
│   ├── scripts/                    # hash_password.py, rebuild_index.py
│   ├── tests/                      # pytest suite (17 test modules + conftest)
│   ├── data/mediflow.db            # SQLite DB (gitignored)
│   └── uploads/                    # Uploaded documents (gitignored)
├── database/
│   ├── database.sql                # Base 9 tables + indexes + 2 views
│   ├── migrations_additive.sql     # 10 additive portal tables + indexes
│   ├── seed_data.sql               # Fictional demo seed data
│   └── sample_queries.sql          # Learning SQL examples
├── documents/                      # 5 seeded hospital knowledge .txt files
├── docs/screenshots/               # Actual application screenshots (8 PNGs)
└── PROJECT_DOCUMENTATION/          # 10 interview/viva/deployment docs
    ├── PROJECT_OVERVIEW.md
    ├── TECHNOLOGY_STACK.md
    ├── PROJECT_ARCHITECTURE.md
    ├── API_DOCUMENTATION.md
    ├── DATABASE_DOCUMENTATION.md
    ├── DEPLOYMENT_GUIDE.md
    ├── INTERVIEW_QUESTIONS.md      # 100 Q&A
    ├── VIVA_QUESTIONS.md
    ├── PROJECT_EXPLANATION.md
    └── TROUBLESHOOTING.md
```

**Why two Vite entry points?** `frontend/` is the canonical audited application (Vite 6, React 19, `@rollup/wasm-node` override to avoid native Rollup binary blocks on locked-down Windows machines). The repository root also contains a Vite 8 wrapper (`src/main.jsx`) that imports `../frontend/src/App` and dedupes React to prevent duplicate-React "Invalid hook call" errors. `vercel.json` builds `frontend/` directly, so Vercel uses the canonical app.

---

## 9. Installation and Setup

### Prerequisites

- **Node.js LTS** and npm (`node --version`, `npm --version`)
- **Python 3.11+** and **uv** (`python --version`, `uv --version`)
- **Git** (`git --version`)
- PowerShell (Windows) or a POSIX shell
- Optional: **DB Browser for SQLite** to inspect `backend/data/mediflow.db`

### 1. Clone the repository

```powershell
git clone https://github.com/sharmistadas/MediFlow.git
cd MediFlow
git checkout dev/mediflow-deployment   # development work; main stays stable
```

### 2. Install backend dependencies

```powershell
cd backend
uv sync --extra dev
```

### 3. Install frontend dependencies

```powershell
cd ..\frontend
npm install
```

### 4. Configure environment variables

```powershell
cd ..
Copy-Item backend\.env.example backend\.env
Copy-Item frontend\.env.example frontend\.env
```

Set `VITE_API_URL=http://127.0.0.1:8010` in `frontend/.env` for local development. Leave `OPENAI_API_KEY` empty for offline mode or paste your own `sk-...` key into `backend/.env`. **Never commit `.env` files.** Verify with:

```powershell
git check-ignore backend\.env frontend\.env
```

### 5. Connect the database

No manual setup is required. On first backend startup, `init_db()` executes `database/database.sql` and `database/migrations_additive.sql`, then `seed_db()` applies `database/seed_data.sql` idempotently (`INSERT OR IGNORE`) and creates role accounts. To initialize manually:

```powershell
cd backend
uv run python -c "from app.database.connection import init_db, seed_db; init_db(); seed_db()"
```

### 6. Start the backend

```powershell
cd backend
uv run python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8010
```

- Health: `http://127.0.0.1:8010/api/health`
- Swagger: `http://127.0.0.1:8010/docs`
- ReDoc: `http://127.0.0.1:8010/redoc`

### 7. Start the frontend (second terminal)

```powershell
cd MediFlow\frontend
npm run dev
```

Open `http://localhost:5173`. Use **Explore Features** to choose Admin, Doctor or Employee login, or `/login` for the Patient portal.

> **Local `.env` note:** If `frontend/.env` still contains `http://localhost:8000`, that points to a *different* backend/database on port 8000; set it to `http://127.0.0.1:8010` for the D:\MediFlow backend. You can also override temporarily without editing `.env`: `$env:VITE_API_URL='http://127.0.0.1:8010'; npm run dev`.

### Docker alternative

```powershell
cd MediFlow
docker compose up --build
```
Frontend `http://localhost:3000`, backend `http://localhost:8000`.

---

## 10. Environment Variables

Safe templates are committed as `.env.example` (root), `frontend/.env.example` and `backend/.env.example`. Real `.env` files are gitignored.

### Frontend (`VITE_*` are baked into the build at build time)

| Variable | Example | Meaning |
|---|---|---|
| `VITE_API_URL` | `http://127.0.0.1:8010` (local) / `https://<your-render-service>.onrender.com` (Vercel) | Base URL used by Axios; defaults to `http://localhost:8010` when unset |
| `VITE_EMERGENCY_NUMBER` | *(optional)* | Clickable emergency number on the patient dashboard; when unset the UI shows front-desk instructions |

### Backend (`backend/.env` or platform env vars)

| Variable | Default | Meaning |
|---|---|---|
| `APP_NAME` | `MediFlow` | Application name shown in health/docs |
| `DEBUG` | `true` (`false` in production) | Debug logging flag |
| `SECRET_KEY` | dev-only fallback | HS256 JWT signing key — **set a strong random value in production** |
| `ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Standard JWT lifetime |
| `REMEMBER_TOKEN_EXPIRE_DAYS` | `14` | JWT lifetime when Remember Me is checked |
| `DB_PATH` | `data/mediflow.db` | SQLite file path relative to `backend/` |
| `UPLOAD_DIR` | `uploads` | Uploaded report/document folder relative to `backend/` |
| `DOCS_DIR` | `../documents` | Seeded knowledge documents folder |
| `SQL_DIR` | `../database` | SQL schema/seed folder |
| `OPENAI_API_KEY` | empty | Optional `sk-...` key; empty/placeholder uses documented offline mode |
| `OPENAI_MODEL` | `gpt-4o-mini` | Chat completion model |
| `OPENAI_EMBEDDING_MODEL` | `text-embedding-3-small` | Embedding model |
| `EMBEDDING_PROVIDER` | `auto` | `auto`, `openai` or `hash` (deterministic local fallback) |
| `EMBEDDING_DIMENSIONS` | `1536` | Embedding vector size |
| `OPENAI_TIMEOUT_SECONDS` | `30` | Provider timeout |
| `OPENAI_MAX_RETRIES` | `2` | Provider retries |
| `RAG_TOP_K` | `3` | Number of retrieved chunks sent to the LLM |
| `RAG_THRESHOLD` | `0.22` | Minimum hybrid similarity score |
| `CHUNK_SIZE_CHARS` / `CHUNK_OVERLAP_CHARS` | `900` / `150` | Document chunking parameters |
| `MAX_UPLOAD_MB` | `10` | Max PDF/TXT upload size |
| `RATE_LIMIT_PER_MINUTE` | `120` | Per-IP sliding-window limit on `/api` |
| `CORS_ORIGINS` | localhost dev origins | Comma-separated exact frontend origins (no trailing slash) |

Check the optional OpenAI key safely (never prints the key):

```powershell
cd backend
uv run python -m app.cli check-openai
```

---

## 11. API Documentation

Interactive Swagger UI is served by FastAPI at `/docs` (local: `http://127.0.0.1:8010/docs`; Render: `https://<your-render-service>.onrender.com/docs` after deployment).

**Conventions:** JSON request/response; Bearer JWT in `Authorization`; `201` on create; `204` on delete; `400/403/404/409/422` for client errors; `429` when rate-limited; `502/503/504` for configured OpenAI failures. CORS headers are applied outermost so browser clients see all error responses.

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| `GET` | `/api/health` | Public | Status, SQLite file, schema integrity, seed counts, OpenAI key status (never the key) |
| `POST` | `/api/auth/login` | Public | Authenticate by role ID / email / username + password; optional `role`, `remember_me` |
| `GET` | `/api/auth/me` | Any role | Current user profile |
| `POST` | `/api/auth/logout` | Any role | Logout confirmation |
| `POST` / `GET` | `/api/patients` | Any authenticated | Create (unique phone/email, `409` on conflict) / list & search patients |
| `GET` / `PUT` / `DELETE` | `/api/patients/{id}` | Any authenticated | Read / update / delete patient (cascades appointments) |
| `GET` | `/api/patients/{id}/appointments` | Any authenticated | Appointment history for a patient |
| `POST` | `/api/doctors` | Admin | Create doctor |
| `GET` | `/api/doctors`, `/api/doctors/{id}` | Admin / Doctor / Staff | Read catalog (read-only for doctor/staff) |
| `PUT` / `DELETE` | `/api/doctors/{id}` | Admin | Update / delete doctor |
| `POST` | `/api/departments` | Admin | Create department |
| `GET` | `/api/departments`, `/api/departments/{id}`, `/api/departments/{id}/doctors` | Admin / Doctor / Staff | Read departments and department doctors |
| `PUT` / `DELETE` | `/api/departments/{id}` | Admin | Update / delete department |
| `POST` / `GET` | `/api/appointments` | Admin / Staff | Book (unique slot) / list & filter appointments |
| `GET` / `PUT` / `DELETE` | `/api/appointments/{id}` | Admin / Staff | Read / update status / delete appointment |
| `GET` | `/api/dashboard/stats` | Any authenticated | Aggregate stats incl. `confirmed_appointments` |
| `GET` / `POST` | `/api/portal/admin/staff`, `/api/portal/admin/payments` | Admin | Staff accounts and payment records |
| `GET` / `POST` | `/api/portal/staff/patients`, `/api/portal/staff/scans` | Staff / Admin | Registration and scanning workflow |
| `PATCH` | `/api/portal/staff/scans/{scan_id}` | Staff / Admin | Update scan status |
| `GET` / `POST` | `/api/portal/availability` | Role-scoped | Doctor availability slots (`_as_bool` parses `'0'` correctly) |
| `DELETE` | `/api/portal/availability/{id}` | Role-scoped | Delete availability slot |
| `GET` / `POST` / `PATCH` | `/api/portal/emergencies`, `/api/portal/emergencies/{id}` | Role-scoped | Emergency triage (blank details preserve existing notes) |
| `GET` | `/api/portal/doctor/stats`, `/api/portal/doctor/patients`, `/api/portal/doctor/patients/{id}` | Doctor / Admin | Doctor stats and authorized patient histories |
| `GET` | `/api/portal/staff/stats`, `/api/portal/admin/stats`, `/api/portal/patient/dashboard` | Role-scoped | Portal dashboards |
| `GET` / `POST` | `/api/portal/reports`, `/api/portal/video-consultations` | Role-scoped | Medical reports and video consultation links |
| `GET` | `/api/portal/reports/{id}/download` | Role-scoped | Authenticated report file download |
| `GET` / `POST` | `/api/portal/notifications`, `/api/portal/notifications/{id}/read` | Any authenticated | Ownership-scoped notifications |
| `GET` | `/api/reports-export/daily`, `/revenue`, `/patient/{id}?format=pdf\|docx` | Role-scoped | PDF/DOCX report exports |
| `POST` | `/api/chat` | Public | Ask the RAG chatbot; returns answer + sources + mode |
| `GET` / `DELETE` | `/api/chat/history`, `/api/chat/history/{session_key}` | Public | Conversation history / clear |
| `POST` / `GET` | `/api/documents/upload`, `/api/documents` | Any authenticated | Upload PDF/TXT / list documents |
| `POST` / `DELETE` | `/api/documents/{id}/reprocess`, `/api/documents/{id}` | Any authenticated | Re-index / delete document (cascades chunks) |
| `GET` | `/api/ai/status`, `/api/ai/test` | Admin | OpenAI key status / live connection test |

Example login (PowerShell):

```powershell
$body = @{ username = 'ADM-0001'; password = 'admin123'; role = 'admin' } | ConvertTo-Json
$res = Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8010/api/auth/login' `
  -ContentType 'application/json' -Body $body
$token = $res.access_token
Invoke-RestMethod -Uri 'http://127.0.0.1:8010/api/dashboard/stats' `
  -Headers @{ Authorization = "Bearer $token" }
```

---

## 12. User Roles and Permissions

| Role | Login portal | Home route | Can do | Restricted from |
|---|---|---|---|---|
| **admin** / **superadmin** | `/login/admin` | `/dashboard` | Full CRUD on patients, doctors, departments, appointments; staff & payments; document upload/re-index/delete; all exports; AI status | — |
| **doctor** | `/login/doctor` | `/doctor` | View catalog and own stats/schedule/availability, authorized patient histories, reports, video consultations, emergencies | Creating/updating/deleting doctors, departments, admin staff/payments |
| **staff** (Employee Portal) | `/login/employee` | `/employee` (alias `/staff`) | Patient registration, appointments, scanning schedules, doctor availability, reports, emergency triage, notifications, exports | Admin-only staff/payment management and doctor/department writes |
| **patient** | `/login` → Patient Login | `/patient` | View own dashboard, appointments, scans, reports; book video consultations; request emergency assistance | Other patients' data and all administrative endpoints |

Enforcement is **two-layer**: React `<Protected roles={...}>` guards in `frontend/src/App.jsx` and FastAPI dependencies (`get_current_admin`, `_catalog_reader`, portal role checks) in `backend/app/api/`. Never rely on frontend guards alone for security.

---

## 13. Database Design

**Engine:** SQLite 3 (`backend/data/mediflow.db`), built into Python's standard library. One portable file, zero server setup, full SQL constraints and transactions.

- **Base schema** (`database/database.sql`): `admins`, `departments`, `doctors`, `patients`, `appointments`, `documents`, `document_chunks`, `chat_sessions`, `chat_messages` + 11 indexes + views `v_appointment_details`, `v_ready_chunks`.
- **Additive portal schema** (`database/migrations_additive.sql`): `staff`, `patient_accounts`, `doctor_accounts`, `doctor_availability`, `scanning_appointments`, `medical_reports`, `payments`, `emergency_requests`, `notifications`, `video_consultations` + 8 indexes.
- **Total: 19 tables, 2 views, 19 indexes** (plus additive `doctors.email` migration in `connection.py`).
- **Integrity:** `PRAGMA foreign_keys = ON`, `busy_timeout = 15000`, `ON DELETE CASCADE / RESTRICT / SET NULL`, `CHECK` constraints, `UNIQUE` constraints (`patients.phone`, `patients.email`, `appointments(doctor_id, appointment_date, appointment_time)`), `BEGIN IMMEDIATE` transactions for slot booking and chunk replacement.
- **Embeddings:** stored as JSON text in `document_chunks.embedding_json`; cosine + lexical similarity computed in Python over `v_ready_chunks` — no vector database extension.

```mermaid
erDiagram
  departments ||--o{ doctors : "department_id (RESTRICT)"
  departments ||--o{ appointments : "department_id (RESTRICT)"
  doctors ||--o{ appointments : "doctor_id (RESTRICT)"
  patients ||--o{ appointments : "patient_id (CASCADE)"
  patients ||--o| patient_accounts : "patient_id (CASCADE)"
  doctors ||--o| doctor_accounts : "doctor_id (CASCADE)"
  doctors ||--o{ doctor_availability : "doctor_id (CASCADE)"
  admins ||--o{ documents : "uploaded_by (SET NULL)"
  documents ||--o{ document_chunks : "document_id (CASCADE)"
  chat_sessions ||--o{ chat_messages : "session_id (CASCADE)"
  patients ||--o{ scanning_appointments : "patient_id (CASCADE)"
  doctors ||--o{ scanning_appointments : "doctor_id (SET NULL)"
  departments ||--o{ scanning_appointments : "department_id (SET NULL)"
  patients ||--o{ medical_reports : "patient_id (CASCADE)"
  doctors ||--o{ medical_reports : "doctor_id (SET NULL)"
  scanning_appointments ||--o{ medical_reports : "scan_id (SET NULL)"
  patients ||--o{ payments : "patient_id (CASCADE)"
  appointments ||--o{ payments : "appointment_id (SET NULL)"
  scanning_appointments ||--o{ payments : "scan_id (SET NULL)"
  patients ||--o{ emergency_requests : "patient_id (SET NULL)"
  doctors ||--o{ emergency_requests : "assigned_doctor_id (SET NULL)"
  patients ||--o{ video_consultations : "patient_id (CASCADE)"
  doctors ||--o{ video_consultations : "doctor_id (CASCADE)"
  appointments ||--o{ video_consultations : "appointment_id (SET NULL)"

  admins { int admin_id PK }
  departments { int department_id PK }
  doctors { int doctor_id PK, int department_id FK }
  patients { int patient_id PK, text phone UK, text email UK }
  appointments { int appointment_id PK, int patient_id FK, int doctor_id FK }
  documents { int document_id PK, int uploaded_by FK }
  document_chunks { int chunk_id PK, int document_id FK, text embedding_json }
  chat_sessions { int session_id PK }
  chat_messages { int message_id PK, int session_id FK }
  staff { int staff_id PK }
  patient_accounts { int account_id PK, int patient_id FK }
  doctor_accounts { int account_id PK, int doctor_id FK }
  doctor_availability { int availability_id PK, int doctor_id FK }
  scanning_appointments { int scan_id PK, int patient_id FK }
  medical_reports { int report_id PK, int patient_id FK }
  payments { int payment_id PK, int patient_id FK }
  emergency_requests { int emergency_id PK }
  notifications { int notification_id PK }
  video_consultations { int consultation_id PK, int patient_id FK }
```

Example queries are in `database/sample_queries.sql`. Backup is a file copy of `backend/data/mediflow.db` while the backend is stopped (or using SQLite's backup API).

---

## 14. Deployment Guide

The repository includes ready-to-use deployment configs on `dev/mediflow-deployment`. **Live deployment requires your authorization of GitHub/Vercel/Render accounts** and has not been executed yet.

### Vercel frontend

`vercel.json` at the repository root:

```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "framework": "vite",
  "installCommand": "cd frontend && npm install",
  "buildCommand": "cd frontend && npm run build",
  "outputDirectory": "frontend/dist",
  "rewrites": [{ "source": "/(.*)", "destination": "/index.html" }]
}
```

1. Push `dev/mediflow-deployment` and, after review, merge into `main` (do not force-push).
2. In Vercel → **Add New → Project** → import `sharmistadas/MediFlow`.
3. Keep **Root Directory** at the repository root (the commands above `cd frontend`); framework auto-detects Vite. (Alternatively select `frontend` as Root Directory and clear the `cd frontend &&` prefixes.)
4. Add Environment Variable: `VITE_API_URL` = `https://<your-render-service>.onrender.com`.
5. Deploy. Pushes to the production branch (`main`) auto-deploy; other branches create preview deployments.
6. The catch-all rewrite sends `/dashboard`, `/doctor`, `/employee`, `/patient`, etc. to `index.html` so browser refresh never 404s.

### Render backend

`render.yaml` Blueprint provisions a Python Web Service (`mediflow-backend`, `rootDir: backend`):

| Setting | Value |
|---|---|
| Build command | `pip install uv && uv sync --no-dev` |
| Start command | `uv run python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| Health check | `/api/health` |
| `SECRET_KEY` | `generateValue: true` (Render-generated random secret) |
| `CORS_ORIGINS` | Exact Vercel origin, e.g. `https://<your-vercel-project>.vercel.app` |
| `OPENAI_API_KEY` | `sync: false` — set manually in Render dashboard only if you have a real key |
| `DEBUG` | `false` |
| `SQL_DIR` / `DOCS_DIR` | `../database` / `../documents` (full repo checkout) |
| Persistent disk | `/opt/render/project/src/backend/data`, 1 GB |

> **Important:** Render persistent disks require a paid plan (Starter+). On the free tier, SQLite lives on ephemeral storage and is recreated/re-seeded on restarts; for durable production data use a paid disk or migrate to PostgreSQL.

### Auto-deploy workflow

`GitHub push → Vercel rebuilds frontend (VITE_API_URL) + Render rebuilds backend → CORS_ORIGINS must include the Vercel domain → verify /api/health and all four portals`.

Full step-by-step instructions are in [`PROJECT_DOCUMENTATION/DEPLOYMENT_GUIDE.md`](PROJECT_DOCUMENTATION/DEPLOYMENT_GUIDE.md).

---

## 15. Testing

### Commands

```powershell
# Backend suite (pytest + FastAPI TestClient)
cd backend
uv run python -m pytest -q

# Frontend production build (canonical app)
cd ..\frontend
npm run build

# Root Vite production build (vercel.json uses frontend/)
cd ..
npm run build

# OpenAI key status check (safe, never prints the key)
cd backend
uv run python -m app.cli check-openai
```

### Actual results on this branch

| Check | Result |
|---|---|
| Backend full suite | **96 passed, 3 skipped** (auth, RBAC, CRUD, duplicate slots, SQL cascades, RAG, LLM, documents, chat, portal workflows, exports, OpenAI status, CORS/429 regression) |
| `cd frontend && npm run build` | **PASS** — 163 modules transformed, `✓ built` |
| Root `npm run build` | **PASS** — 145 modules transformed, `✓ built` |
| `/api/health` on live local DB | **PASS** — `integrity_ok: true`, 19 tables, 0 foreign-key violations |
| Live browser audit (production preview build → FastAPI → SQLite) | **PASS** — all four portals' sidebar routes, login/logout, notifications severity colors, stats, forms; **zero console errors** and **zero error alerts** |
| `uv run python -m app.cli check-openai` | **Exit 1 / `status=placeholder`** — expected while `backend/.env` holds a placeholder key |

### Known limitations

- **Real OpenAI success path is unverified** because `backend/.env` still contains a placeholder key. Offline extractive/hash-embedding mode is verified and functional; configured-provider errors are handled safely without fake success.
- In-memory rate limiter is per-process; replace with Redis for multi-worker deployments.
- Free-tier Render has no persistent disk; SQLite data resets on restart.
- Vite build emits an advisory warning that the main JS chunk is ~505 kB (>500 kB); the build succeeds.
- `VITE_EMERGENCY_NUMBER` is unset by default, so the patient dashboard shows front-desk instructions instead of a clickable number.

---

## 16. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Network Error` on HTTP 429 | Rate-limit middleware outside CORS | Already fixed in `backend/app/main.py`: `CORSMiddleware` added after `rate_limit` (outermost); regression test `test_rate_limit_429_keeps_cors_headers` |
| `openai.AuthenticationError: 401 ... PASTE_YO************HERE` | Placeholder key in `backend/.env` | Replace with real `sk-...` key or leave empty for offline mode; run `uv run python -m app.cli check-openai` |
| `AssertionError` from `find_dotenv()` | Fragile env discovery | Fixed in `backend/app/core/config.py` by loading absolute `BACKEND_DIR / ".env"` |
| `Invalid hook call` / `Cannot read properties of null (reading 'useRef')` | Two React copies via root wrapper | Fixed by `resolve.dedupe` in `vite.config.js`; Vercel now builds `frontend/` directly |
| Rollup native binary blocked on Windows | `@rollup/rollup-win32-x64-msvc` blocked | `frontend/package.json` overrides `rollup` with `npm:@rollup/wasm-node` |
| Login succeeds but data is from another project | `frontend/.env` `VITE_API_URL=http://localhost:8000` | Set `VITE_API_URL=http://127.0.0.1:8010` for local D: backend, or override env when launching Vite |
| CORS error in browser after deployment | Vercel origin missing from `CORS_ORIGINS` | Add exact Vercel URL (no trailing slash) to Render env var and restart backend |
| Notebook/DB Browser says `database is locked` | Another process holds SQLite write lock | Stop extra backend instances or close DB Browser; `busy_timeout` is 15 s |
| Port 8010 / 5173 already in use | Another app is listening | Stop that process or use `--port 8011` / `npm run dev -- --port 5174` |
| Vercel/SPA refresh shows 404 | Missing SPA rewrite | Keep `rewrites` in `vercel.json` mapping `/(.*)` → `/index.html` |
| Render build fails on `uv` | `uv` not preinstalled | `render.yaml` build command runs `pip install uv && uv sync --no-dev` |
| `uv: command not found` / `npm: command not found` | PATH not refreshed | Reopen PowerShell after installing tools |
| "Emergency number not configured" | `VITE_EMERGENCY_NUMBER` unset | Optional: set the number in frontend env (local or Vercel) |

More detailed scenarios: [`PROJECT_DOCUMENTATION/TROUBLESHOOTING.md`](PROJECT_DOCUMENTATION/TROUBLESHOOTING.md).

---

## 17. Interview Preparation

### 2-minute explanation

"MediFlow is a full-stack healthcare management demo built with React 19, Bootstrap 5, FastAPI and SQLite. It has a public landing page and four role-based portals — Admin, Doctor, Employee and Patient — each guarded on both the frontend and backend using JWT and bcrypt with role claims. The FastAPI backend exposes REST endpoints for patient, doctor, department and appointment CRUD, plus portal workflows such as registration, scanning, reports, payments, emergencies and video consultations, with PDF/DOCX exports. All data lives in a single SQLite file created from SQL scripts with constraints, indexes and transactions; a `UNIQUE` constraint on doctor/date/time prevents double booking. There is also an optional RAG chatbot that retrieves chunks from SQLite documents using cosine plus lexical scoring and calls OpenAI when configured, or works in an honest offline extractive mode when no key is present. I tested it with 96 passing pytest cases, production builds for both frontends, and a browser audit of all four portals."

### 5-minute explanation

1. **Problem & scope (30 s):** Hospitals need coordinated front-desk, clinical and administrative workflows; MediFlow models this as a learning project with synthetic fictional data and no real PHI.
2. **Frontend (60 s):** Vite + React SPA, Bootstrap 5 styling, React Router 7 route guards, Axios service layer attaching JWT, AuthContext, notification bar with severity colors, and dedicated login pages feeding role-specific dashboards. `/employee/*` aliases `/staff/*` because the Employee Portal maps to the `staff` role.
3. **Backend (75 s):** FastAPI entry in `backend/app/main.py` with lifespan initialization (`init_db`, `seed_db`, `bootstrap_embeddings`), CORS allow-list registered outermost, per-IP rate limiting, structured exception handlers, 12 routers, Pydantic v2 validation, and services executing parameterized SQL. RBAC dependencies prevent cross-role access; patient and notification ownership is enforced per user.
4. **Database (45 s):** 19 tables across base schema and additive portal migration, 2 views, foreign keys with CASCADE/RESTRICT/SET NULL, indexes, `UNIQUE` phone/email and slot constraints, `BEGIN IMMEDIATE` for booking. SQLite keeps setup simple and RAG embeddings as JSON text in SQL without a vector DB.
5. **AI / RAG (45 s):** Upload PDF/TXT → chunk → embed → store chunks → retrieve with hybrid score → guarded prompt → OpenAI or extractive offline fallback; source references shown in UI; strict refusal of medical advice; safe 401/429/timeout error mapping with secret redaction.
6. **Quality & deployment (35 s):** 96 passing pytest tests, frontend builds, live browser audit; Vercel config builds `frontend/` with SPA rewrite; Render Blueprint runs Uvicorn on `$PORT` with persistent SQLite disk and CORS pointed at Vercel.

### Key concepts to revise

JWT vs sessions · bcrypt salting · RBAC vs ACL · CORS preflight & middleware ordering · rate limiting · SQL constraints, indexes, foreign keys, ACID & `BEGIN IMMEDIATE` · REST status codes · Pydantic validation · SPA client-side routing & rewrites · RAG (chunking, embeddings, cosine similarity, top-K, threshold) · environment variables & secret management · CI/CD-style auto-deploy.

### Common interviewer questions (short answers)

- **Why SQLite?** Zero server setup, built into Python, portable single file, enough constraints/transactions for a demo; no credentials to manage.
- **Why no vector DB?** Embeddings are stored as JSON text in `document_chunks` and cosine + lexical scoring runs in Python — simpler to teach and keeps one source of truth.
- **How is double booking prevented?** `UNIQUE (doctor_id, appointment_date, appointment_time)` plus `BEGIN IMMEDIATE` transaction and a `409`/`400` conflict response.
- **Why is CORSMiddleware registered after the rate limiter?** Starlette applies the most recently added middleware first, so CORS is outermost and 429 responses still include CORS headers instead of causing opaque browser "Network Error".
- **What happens if the OpenAI key is invalid?** Config classifies `missing|placeholder|malformed|configured`; configured-provider failures return safe 429/502/503/504 errors — never fake offline success. Offline mode only applies when unconfigured.
- **How are passwords and tokens secured?** bcrypt hashes (never plaintext) and HS256 JWTs signed with `SECRET_KEY`; Remember Me extends expiry to 14 days.

### Challenges faced and solved

| Challenge | Solution |
|---|---|
| OpenAI placeholder caused 401 crashes and exposed masked key in logs | Absolute-path `.env` loading, key-state classification, cached client, secret redaction and structured error mapping |
| Duplicate React copies in root Vite wrapper caused "Invalid hook call" | `resolve.dedupe` in `vite.config.js`; Vercel builds `frontend/` directly |
| HTTP 429 appeared as "Network Error" in browser | Reordered CORS middleware outermost + regression test |
| Form Save buttons outside `<form>` did not submit | `type="submit" form="...-form"` in Patients / Doctors / Departments modals |
| Dashboard status counts did not sum to total | Added `confirmed_appointments` to SQL aggregate, Pydantic schema and UI |
| String `'0'` saved doctor availability as Available | `_as_bool()` parses `'0'/'false'/'no'/'off'` → `False` |

Full question bank: [`PROJECT_DOCUMENTATION/INTERVIEW_QUESTIONS.md`](PROJECT_DOCUMENTATION/INTERVIEW_QUESTIONS.md) (100 Q&A) and [`PROJECT_DOCUMENTATION/VIVA_QUESTIONS.md`](PROJECT_DOCUMENTATION/VIVA_QUESTIONS.md).

---

## 18. Future Enhancements

**Not yet implemented — realistic next steps:**

- Managed PostgreSQL (e.g. Render PostgreSQL) with `pgvector` for larger datasets and multi-instance deployments.
- Redis-backed distributed rate limiting and caching.
- Refresh tokens with revocation and OAuth2/SSO login.
- Fine-grained permissions/audit log table for every admin action.
- Calendar-based scheduling with verified doctor availability and patient reminders.
- Email/SMS notifications for appointments and emergency triage.
- Local sentence-transformer embeddings to remove OpenAI dependency entirely.
- Multi-language chatbot and role-scoped chat sessions.
- Containerized production stack with automated DB backups and CI checks.

---

## 19. Contributing

1. Fork the repository and create a feature branch from `main` (never commit `.env`, `*.db` or secrets).
2. Install backend (`uv sync --extra dev`) and frontend (`npm install`) dependencies.
3. Make focused changes following existing file structure and naming.
4. Run `uv run python -m pytest -q` and `npm run build` before opening a pull request.
5. Describe the problem, root cause, fix, commands run and any screenshot or test output in the PR.

---

## 20. License

**No license has been selected or approved yet.** All source code is currently provided as-is for educational use; do not assume an open-source license until one is explicitly added to the repository.

---

## 21. Author and Contact

- **GitHub:** [@sharmistadas](https://github.com/sharmistadas) — [MediFlow repository](https://github.com/sharmistadas/MediFlow)
- **Portfolio / other contact:** Not provided in the repository. Add links here only if you want them published.

---

*Built for learning. Every patient, doctor, appointment and payment record is fictional, and the chatbot never provides medical advice.*
