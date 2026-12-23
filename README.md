# MediFlow — AI-Powered Hospital Management & Patient Enquiry System

**MediFlow** is a complete, beginner-friendly but production-style educational project built with **React + Bootstrap 5 + FastAPI + SQLite + OpenAI (LLM + RAG)**.

> **Important disclaimer:** This is an **independent educational project**. It is **not** an official Apollo Hospitals application and is not affiliated with Apollo Hospitals. Hospital address and specialty names are used as public reference information. **All patients, doctors, appointments and chat records are fictional demo data.** No real doctor schedules, fees, availability or patient information are stored or invented.

---

## Table of contents

1. [Project overview](#1-project-overview)
2. [Project objectives](#2-project-objectives)
3. [Features](#3-features)
4. [Technology stack](#4-technology-stack)
5. [Architecture diagram](#5-architecture-diagram)
6. [Folder structure](#6-folder-structure)
7. [Database ER diagram](#7-database-er-diagram)
8. [SQL database design](#8-sql-database-design)
9. [RAG architecture](#9-rag-architecture)
10. [LLM architecture](#10-llm-architecture)
11. [Prerequisites](#11-prerequisites)
12. [Git installation](#12-git-installation)
13. [Python installation](#13-python-installation)
14. [UV installation](#14-uv-installation)
15. [Node.js installation](#15-nodejs-installation)
16. [SQLite installation and why it was chosen](#16-sqlite-installation-and-why-it-was-chosen)
17. [SQL database setup](#17-sql-database-setup)
18. [OpenAI API key setup](#18-openai-api-key-setup)
19. [Environment variables](#19-environment-variables)
20. [Database creation](#20-database-creation)
21. [SQL script execution](#21-sql-script-execution)
22. [Backend installation](#22-backend-installation)
23. [Frontend installation](#23-frontend-installation)
24. [Backend execution](#24-backend-execution)
25. [Frontend execution](#25-frontend-execution)
26. [Chatbot testing](#26-chatbot-testing)
27. [Document upload instructions](#27-document-upload-instructions)
28. [API documentation](#28-api-documentation)
29. [Sample SQL queries](#29-sample-sql-queries)
30. [Common errors and solutions](#30-common-errors-and-solutions)
31. [GitHub upload instructions](#31-github-upload-instructions)
32. [Deployment](#32-deployment)
33. [Future enhancements](#33-future-enhancements)
34. [Testing](#34-testing)
35. [Development phases](#35-development-phases)

---

## 1. Project overview

MediFlow has three sides:

- **Public site** — a healthcare landing page (`/`) with Home, About Us, Our Services, Explore Features and Contact Us navigation, plus a dedicated **Explore Features** page (`/explore-features`) with 10 feature cards and role-based login portal selection.
- **Role-based workspaces** — separate Admin (`/login/admin` → `/dashboard`), Doctor (`/login/doctor` → `/doctor`) and Employee (`/login/employee` → `/employee`) login portals backed by real FastAPI authentication, plus the original Patient portal (`/login` → `/patient`). Each role can only access its own protected routes and APIs.
- **Patient enquiry side** — an AI chatbot answers general hospital questions using **Retrieval-Augmented Generation (RAG)**. The knowledge base lives in SQL tables, not in a separate vector database.

The chatbot retrieves document chunks stored in SQLite, computes similarity in Python, sends the best chunks as context to an OpenAI chat model, and returns the answer together with **source references**. It refuses to diagnose, prescribe or recommend treatment.

Reference hospital used for public information:

- Apollo Hospitals, Bhubaneswar
- Plot No. 251, Sainik School Road, Unit 15, Gajapati Nagar, Bhubaneswar, Odisha – 751005
- https://www.apollohospitals.com/hospitals/apollo-hospitals-bhubaneswar

## 2. Project objectives

1. Learn a clean full-stack architecture: React → FastAPI → SQLite → OpenAI.
2. practise relational database design with keys, constraints, indexes and transactions.
3. Understand RAG without any external vector database.
4. See how JWT auth, hashing, validation and rate limiting work in a real API.
5. Build a portfolio project with tests, documentation and deployment instructions.

## 3. Features

### Public landing page & Explore Features
Premium dark medical green, mint green, white and light grey healthcare identity with a responsive sticky navbar, healthcare logo, prominent **Explore Features** button, and a dedicated features page with a real healthcare team photo, dark overlay, 10 feature cards with short descriptions and **Learn More** details, followed by the portal selection section.

### Role-based login portals
`Welcome to MediFlow – Choose Your Login Portal` — three cards (Admin Portal, Doctor Portal, Employee Portal) linking to `/login/admin`, `/login/doctor` and `/login/employee`. Each login accepts a role-specific ID or email plus password, Show/Hide Password and Remember Me (extends JWT lifetime to 14 days). Admin, Doctor and Employee each redirect to their own dashboard; cross-role access is blocked by both React route guards and FastAPI RBAC. The Employee Portal maps to the backend `staff` role, and `/employee/*` routes are aliases of `/staff/*`.

### Admin dashboard
Total patients, doctors, departments, appointments, today's appointments, pending / completed / cancelled appointments, recent registrations, recent appointments and status breakdown — all from SQL queries.

### Patient management
Add, list, search (name / phone / email), filter by city, update, delete, profile and appointment history. Deleting a patient cascades to their demo appointments.

### Doctor management
Add, list, search, filter by department, update, delete, profile. Demo doctors are labelled `is_demo = 1`; no real names or schedules are invented.

### Department management
Add, list, update, delete, details and department-wise doctor listing.

### Appointment management
Book, list, search, filter by status/date, update status, cancel (status change) and delete. A SQL `UNIQUE (doctor_id, appointment_date, appointment_time)` constraint plus `BEGIN IMMEDIATE` transactions prevent duplicate slots.

### AI chatbot
Suggested questions, message bubbles, typing indicator, source references, conversation history, clear conversation, error handling, prompt-injection filtering and medical-advice guardrails.

### Document management
PDF/TXT upload (10 MB limit), text extraction with `pypdf`, sentence-aware chunking, embeddings, SQL storage, processing status, re-indexing and deletion.

### Portal workflows & exports
Patient registration, appointment booking, doctor availability, scanning schedules, medical report uploads/downloads, emergency request triage, online video consultation links (Jitsi-style join URLs), payments/revenue tracking, notifications, and PDF/DOCX daily, revenue and patient report exports.

### Security
bcrypt password hashing, JWT, role-based authorization (admin / doctor / staff / patient), parameterized SQL, Pydantic validation, file type/size checks, per-IP rate limiting, CORS allow-list, role-specific login error messages, Remember Me expiry, generic error responses and no secrets in source code.

## 4. Technology stack

| Layer | Technology |
|---|---|
| Frontend | React 19, JavaScript, HTML5, CSS3, Bootstrap 5, React Router DOM 7, Axios, React Icons, Vite |
| Backend | Python 3.11+, FastAPI, Pydantic v2, Uvicorn |
| Database | **SQLite 3** via Python's built-in `sqlite3` |
| AI | OpenAI Chat Completions + Embeddings, custom RAG in Python |
| Testing | pytest + FastAPI TestClient |
| Tools | Cursor IDE, UV, Git, GitHub, PowerShell, DB Browser for SQLite |

**Explicitly not used:** PostgreSQL, psycopg, pgvector, SQLAlchemy ORM, MongoDB, Firebase, ChromaDB, Pinecone, or any separate/vector database.

## 5. Architecture diagram

```text
 ┌──────────────────────────────────────────────────────────────┐
 │ Browser: React 19 + Bootstrap 5 (Vite dev server :5173)      │
 │ Pages | Components | Axios service layer | AuthContext        │
 └───────────────────────────┬──────────────────────────────────┘
                             │ HTTP + JWT Bearer token
                             ▼
 ┌──────────────────────────────────────────────────────────────┐
 │ FastAPI (:8000)                                               │
 │ CORS | rate limit | validation | error handlers              │
 │ Routers: auth, patients, doctors, departments, appointments,  │
 │          portal, reports_export, dashboard, chat, documents,  │
 │          health                                              │
 │ Services: SQL repositories + auth_service + portal_service   │
 │           + chat_service                                     │
 └──────────────┬──────────────────────────────┬────────────────┘
                │ parameterized sqlite3        │ RAG pipeline
                ▼                              ▼
 ┌──────────────────────────┐   ┌────────────────────────────────┐
 │ SQLite mediflow.db       │   │ document_loader -> chunker      │
 │ 19 tables + 2 views      │   │ -> embedding_service            │
 │ embeddings stored as JSON│◄──┤ -> vector_store (SQL + cosine)  │
 │ all persistent data here │   │ -> retriever -> llm_service     │
 └──────────────────────────┘   └───────────────┬────────────────┘
                                               │ HTTPS
                                               ▼
                                    ┌──────────────────────┐
                                    │ OpenAI API           │
                                    │ embeddings + chat    │
                                    └──────────────────────┘
```

Request flow for a chatbot question:

1. User types a question → `POST /api/chat`.
2. `chat_service` creates/reuses a session and saves the user message.
3. `rag_pipeline` → `retriever` embeds the question and calls SQL `v_ready_chunks`.
4. Python computes cosine similarity, adds a lexical score, applies threshold + top-K.
5. `llm_service` builds a guarded prompt and calls OpenAI (or extractive offline fallback).
6. Answer + sources are saved in `chat_messages` and returned to React.

## 6. Folder structure

```text
MediFlow/
├── frontend/
│   ├── public/index.html
│   ├── index.html                 # Vite entry
│   ├── src/
│   │   ├── assets/index.css
│   │   ├── components/{Sidebar,Topbar,DataTable,Modal,Loader,Alert,Badge,ConfirmDialog,SourceList,
│   │   │              BrandLogo,LandingNavbar,LandingFooter,HeroSection,FeatureCard,FeatureModal,
│   │   │              PortalCard,PortalLoginLayout}.jsx
│   │   ├── pages/{Login,AdminLogin,DoctorLogin,EmployeeLogin,ExploreFeatures,
│   │   │          Dashboard,PatientDashboard,DoctorDashboard,StaffDashboard,
│   │   │          Patients,AddPatient,PatientDetails,Doctors,DoctorDetails,
│   │   │          Departments,Appointments,BookAppointment,Chatbot,Documents,AdminProfile}.jsx
│   │   ├── data/features.jsx
│   │   ├── config/loginPortals.jsx
│   │   ├── layouts/MainLayout.jsx
│   │   ├── services/{api,authService,patientService,doctorService,departmentService,
│   │   │            appointmentService,chatService,documentService,dashboardService,portalService}.js
│   │   ├── context/AuthContext.jsx
│   │   ├── hooks/{useApi,useAuth}.js
│   │   ├── utils/format.js
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── .env.example
├── backend/
│   ├── app/
│   │   ├── api/{auth,patients,doctors,departments,appointments,portal,reports_export,
│   │   │        dashboard,chat,documents,health}.py
│   │   ├── core/{config,security,logging}.py
│   │   ├── database/{connection,schema_check,seed_check}.py
│   │   ├── schemas/{common,auth,patient,doctor,department,appointment,chat,document,dashboard}.py
│   │   ├── services/{auth_service,patient_service,doctor_service,department_service,
│   │   │            appointment_service,dashboard_service,document_service,chat_service,
│   │   │            portal_service}.py
│   │   ├── models/domain.py
│   │   ├── rag/{document_loader,text_chunker,embedding_service,vector_store,retriever,
│   │   │        llm_service,rag_pipeline}.py
│   │   └── main.py
│   ├── tests/{conftest,test_auth,test_patients,test_doctors,test_departments,
│   │          test_appointments,test_database,test_rag,test_llm,test_chat,test_documents,
│   │          test_workflow_integration}.py
│   ├── scripts/{hash_password,rebuild_index}.py
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── .env.example
├── database/{database.sql,seed_data.sql,sample_queries.sql}
├── documents/*.txt
├── .gitignore
├── docker-compose.yml
└── README.md
```

## 7. Database ER diagram

```text
 admins ──1:N──> documents (uploaded_by)
                    │
                    │ 1:N (ON DELETE CASCADE)
                    ▼
              document_chunks        chat_sessions ──1:N──> chat_messages
                    │
                    │ (embedding_json = JSON text, similarity in Python)
 departments ─1:N──> doctors
      │                 │
      └──1:N──> appointments <──N:1── patients
                    ▲
                    └── UNIQUE (doctor_id, appointment_date, appointment_time)
```

| Table | Purpose |
|---|---|
| `admins` | Admin accounts, bcrypt hash, role |
| `patients` | Fictional patient records |
| `departments` | Public specialty reference list |
| `doctors` | Fictional demo doctors (`is_demo=1`) |
| `appointments` | Fictional slots with status and unique constraint |
| `documents` | Uploaded/seed knowledge files + processing status |
| `document_chunks` | Chunk text, embedding JSON, source reference |
| `chat_sessions` | Conversation sessions |
| `chat_messages` | User/assistant turns with `sources_json` |
| `staff`, `doctor_accounts`, `patient_accounts` | Login accounts for the Employee, Doctor and Patient portals |
| `emergency_requests`, `medical_reports`, `scanning_appointments`, `video_consultations` | Portal workflow records |
| `payments`, `notifications` | Revenue tracking and role notifications |
| `doctor_availability` | Doctor schedule slots |

## 8. SQL database design

**Engine: SQLite.** A "database" in SQLite is a single file: `backend/data/mediflow.db`.

- Primary keys: `INTEGER PRIMARY KEY AUTOINCREMENT`
- Foreign keys with `ON DELETE CASCADE / RESTRICT / SET NULL`
- `NOT NULL`, `UNIQUE`, `CHECK` constraints
- Indexes on names, dates, status and foreign keys
- `created_at` / `updated_at` timestamps using `datetime('now')`
- Views: `v_appointment_details`, `v_ready_chunks`
- Transactions: `BEGIN IMMEDIATE` for appointment booking/update and chunk replacement
- Every Python query uses `?` placeholders — never f-strings for user values

Embedding approach: each chunk stores its OpenAI (or local hashing) vector as JSON text in `document_chunks.embedding_json`. SQL filters only `ready` chunks; Python loads the JSON and computes cosine similarity. This keeps **all** persistent data in one SQL file with no vector extension.

## 9. RAG architecture

```text
Admin uploads PDF/TXT
        │
        ▼
validate type + size  →  save to backend/uploads
        │
        ▼
documents row: status = processing
        │
        ▼
document_loader.load_text()  →  text_chunker.chunk_text()
        │
        ▼
embedding_service.embed_texts()  (OpenAI or deterministic hash fallback)
        │
        ▼
vector_store.save_chunks()  →  document_chunks (SQL, BEGIN IMMEDIATE)
        │
        ▼
documents row: status = ready, chunk_count = N

Patient question
        │
        ▼
retriever.sanitise_question() → embed question
        │
        ▼
SQL: v_ready_chunks → Python cosine + lexical hybrid score
        │
        ▼
threshold + top-K (default 3 / 0.22)
        │
        ▼
llm_service.generate_answer(question, chunks) + sources_json
        │
        ▼
chat_messages (SQL) + React answer bubbles with source references
```

`EMBEDDING_PROVIDER=auto` uses OpenAI when a valid key exists; otherwise it uses a deterministic hashing embedding so the whole demo still works offline. This is a learning fallback, not a replacement for OpenAI embeddings in production.

## 10. LLM architecture

- `OPENAI_MODEL=gpt-4o-mini` (configurable in `.env`)
- System prompt enforces: context-only answers, untrusted context/question handling, no diagnosis/prescription/treatment, no invented schedules/fees, explicit "I do not have that information" when context is missing.
- Guardrail: medical keywords are refused before any model call path.
- Error handling: OpenAI failures fall back to an extractive answer built from retrieved chunks.
- If no key is configured, `mode` in the API response is `extractive`; with OpenAI it is `openai`.

## 11. Prerequisites

- Windows 10/11
- Internet connection (only needed for installing packages and optional OpenAI calls)
- A GitHub account (optional, for upload)
- PowerShell (built in)

## 12. Git installation

```powershell
winget install --id Git.Git -e
git --version
```

## 13. Python installation

```powershell
winget install --id Python.Python.3.13 -e
python --version
```

During installation, tick **Add Python to PATH**.

## 14. UV installation

```powershell
winget install --id astral-sh.uv -e
uv --version
```

UV creates the virtual environment and installs dependencies much faster than plain `pip`.

## 15. Node.js installation

```powershell
winget install --id OpenJS.NodeJS.LTS -e
node --version
npm --version
```

## 16. SQLite installation and why it was chosen

**Why SQLite:** it is built into Python (`sqlite3`), so there is no server to install or configure, no service to start, and no additional credentials. It supports the SQL features this project needs (constraints, indexes, joins, transactions) and stores everything in one portable file, which makes learning and debugging simple. RAG works without pgvector because embeddings are JSON text and similarity is computed in Python.

Optional GUI tool:

```powershell
winget install --id sqlitebrowser.sqlitebrowser -e
```

Then open `backend/data/mediflow.db` with **DB Browser for SQLite** to browse tables and run the SQL scripts.

## 17. SQL database setup

The backend creates the folder and file automatically on first start. To create it manually:

```powershell
cd MediFlow
New-Item -ItemType Directory -Force -Path "backend\data" | Out-Null
New-Item -ItemType File -Force -Path "backend\data\mediflow.db"
```

## 18. OpenAI API key setup

1. Create an account at https://platform.openai.com/
2. Create a key at https://platform.openai.com/api-keys
3. Put the key in **`D:\MediFlow\backend\.env`** only (never in frontend code):

```powershell
notepad D:\MediFlow\backend\.env
```

Replace `OPENAI_API_KEY=` with your real key starting with `sk-` (no quotes, no spaces, no `Bearer` prefix).

**Common mistake:** leaving `PASTE_YOUR_API_KEY_HERE` in `.env` produces
`openai.AuthenticationError: 401 - Incorrect API key provided: PASTE_YO************HERE`.
The backend now detects missing, placeholder, and malformed keys and reports
safe guidance via `/api/ai/status` and `/api/health` without ever printing the key.

**Never commit `.env` or paste a key into source code.** Leaving the key empty is fine: the project runs in documented offline extractive mode. `.env` is already listed in `.gitignore`; `backend/.env.example` contains placeholders only.

### Verify the OpenAI connection

```powershell
cd D:\MediFlow\backend
uv run python -m app.cli check-openai
```

Admin API check (with backend running and a JWT token):

```powershell
Invoke-RestMethod http://127.0.0.1:8010/api/ai/status
Invoke-RestMethod -Method Post -Headers @{ Authorization = "Bearer $token" } http://127.0.0.1:8010/api/ai/test
```

When switching from offline hashing embeddings to real OpenAI embeddings, explicitly re-index the hospital knowledge documents once:

```powershell
uv run python -m app.cli reindex-embeddings
```

### Troubleshooting authentication / quota / network

| Error | Cause | Fix |
|---|---|---|
| 401 `Incorrect API key provided: PASTE_YO...` | Placeholder still in `backend/.env` | Paste the real `sk-...` key and restart backend. |
| 401 after pasting a real key | Revoked/wrong key or whitespace/quotes | Re-copy from OpenAI dashboard, no quotes/spaces. |
| 429 rate limit / quota | Billing or RPM limit | Check OpenAI usage/billing; retry later or leave key empty for offline mode. |
| Timeout / connection error | Network/proxy | Check internet/proxy; retry. |
| `uses_openai=False` in `/api/ai/status` | Key missing, placeholder, malformed, or `EMBEDDING_PROVIDER=hash` | Fix key/provider and restart backend. |

Real OpenAI calls are never silently disguised as offline answers. When OpenAI is configured and fails, `/api/chat` returns a clear error (502/429/503/504) instead of a fake response.

## 19. Environment variables

From the project root:

```powershell
Copy-Item backend\.env.example backend\.env
Copy-Item frontend\.env.example frontend\.env
```

Backend variables are documented in `backend/.env.example`. Important ones:

| Variable | Meaning |
|---|---|
| `SECRET_KEY` | Long random string for JWT signing |
| `DB_PATH` | SQLite file, relative to `backend/` |
| `OPENAI_API_KEY` | Optional; enables OpenAI embeddings/LLM |
| `EMBEDDING_PROVIDER` | `auto`, `openai` or `hash` |
| `RAG_TOP_K` | Number of chunks sent to the LLM |
| `RAG_THRESHOLD` | Minimum similarity score |
| `CORS_ORIGINS` | Allowed frontend origins |
| `RATE_LIMIT_PER_MINUTE` | Per-IP API limit |
| `REMEMBER_TOKEN_EXPIRE_DAYS` | JWT lifetime when Remember Me is checked (default `14`) |

Frontend: `VITE_API_URL=http://localhost:8010`.

## 20. Database creation

Start the backend once; lifespan code runs `init_db()` and `seed_db()` automatically. Alternatively, run the SQL files manually in DB Browser for SQLite in this order:

1. `database/database.sql`
2. `database/seed_data.sql`
3. `database/sample_queries.sql` (optional examples)

## 21. SQL script execution

From PowerShell using Python (no extra tool required):

```powershell
cd MediFlow\backend
uv run python -c "from app.database.connection import init_db, seed_db; init_db(); seed_db()"
```

Rebuild embeddings after changing the embedding model:

```powershell
uv run python scripts\rebuild_index.py
```

Generate a new bcrypt password hash:

```powershell
uv run python scripts\hash_password.py "my-new-password"
```

## 22. Backend installation

```powershell
cd MediFlow\backend
uv sync --extra dev
```

## 23. Frontend installation

```powershell
cd MediFlow\frontend
npm install
```

## 24. Backend execution

```powershell
cd MediFlow\backend
uv run python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8010
```

On most Windows machines `uv run uvicorn app.main:app ...` also works. The `python -m` form avoids local Application Control policies that can block `.exe` entry points.

Health check: open http://localhost:8010/api/health
API docs: http://localhost:8010/docs

## 25. Frontend execution

Open a **second** PowerShell window:

```powershell
cd MediFlow\frontend
npm run dev
```

Open http://localhost:5173:

- `/` — public landing page; use **Explore Features** in the navbar or button to open `/explore-features`.
- On `/explore-features`, choose a login portal:
  - **Admin Portal** → `/login/admin` → `/dashboard`
  - **Doctor Portal** → `/login/doctor` → `/doctor`
  - **Employee Portal** → `/login/employee` → `/employee`
- Patient login remains at `/login` → `/patient`.

Each portal accepts its role-specific ID or email (e.g. `ADM-0001`, `DOC-0001`, `EMP-0001`, `PAT-0001`, usernames or seeded emails) plus password, with Show/Hide Password and Remember Me. Demo seed credentials are documented only here and are never displayed in the UI:

| Portal | ID / username | Email | Password |
|---|---|---|---|
| Admin | `admin` / `ADM-0001` | `admin@mediflow.local` | `admin123` |
| Doctor | `doctor1` / `DOC-0001` | `doctor1@mediflow.local` | `doctor123` |
| Employee (`staff`) | `staff` / `EMP-0001` | `staff@mediflow.local` | `staff123` |
| Patient | `PAT-0001` | — | `patient123` |

## 26. Chatbot testing

Log in, open **AI Enquiry** and try:

- Where is the hospital located?
- Which departments are available?
- Which doctors are listed?
- How can I book an appointment?
- What documents should I bring?
- Can you diagnose my chest pain? (should be refused)

Each answer shows the SQL-stored source chunks that were used.

## 27. Document upload instructions

1. Open **Documents** in the admin UI.
2. Click **Upload document** and choose a `.txt` or `.pdf` file (max 10 MB).
3. Status changes from `uploaded` → `processing` → `ready`.
4. Use the **re-index** button to re-chunk and re-embed a document.
5. Deleting a document also deletes its chunks (SQL cascade).

Five sample knowledge documents are already present in `documents/` and seeded into SQL.

## 28. API documentation

Swagger UI: http://localhost:8010/docs
ReDoc: http://localhost:8010/redoc

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/login` | No | Get JWT (`username`, `password`, optional `role`, `remember_me`); accepts ID or email for admin/doctor/staff |
| GET | `/api/auth/me` | Yes | Current user profile |
| POST | `/api/auth/logout` | Yes | Logout |
| GET | `/api/health` | No | DB + seed diagnostics |
| POST/GET | `/api/patients` | Yes | Create / list |
| GET/PUT/DELETE | `/api/patients/{id}` | Yes | Read / update / delete |
| GET | `/api/patients/{id}/appointments` | Yes | Patient history |
| POST | `/api/doctors` | Admin | Create |
| GET | `/api/doctors`, `/api/doctors/{id}` | Admin/Doctor/Staff | Read catalog (read-only for doctor/staff) |
| PUT/DELETE | `/api/doctors/{id}` | Admin | Update / delete |
| POST | `/api/departments` | Admin | Create |
| GET | `/api/departments`, `/api/departments/{id}` | Admin/Doctor/Staff | Read catalog (read-only for doctor/staff) |
| PUT/DELETE | `/api/departments/{id}` | Admin | Update / delete |
| GET | `/api/departments/{id}/doctors` | Admin/Doctor/Staff | Department doctors |
| POST/GET | `/api/appointments` | Admin/Staff | Book / list |
| GET/PUT/DELETE | `/api/appointments/{id}` | Admin/Staff | Read / update / delete |
| GET/POST | `/api/portal/admin/staff`, `/api/portal/admin/payments` | Admin | Staff and payment management |
| GET/POST | `/api/portal/staff/patients`, `/api/portal/staff/scans` | Staff/Admin | Registration and scanning |
| GET/POST/DELETE | `/api/portal/availability` | Role-scoped | Doctor availability |
| GET/POST/PATCH | `/api/portal/emergencies` | Role-scoped | Emergency triage |
| GET/POST | `/api/portal/reports` | Role-scoped | Medical reports and file upload |
| GET/POST | `/api/portal/video-consultations` | Role-scoped | Online consultation links |
| GET | `/api/portal/{admin,staff,doctor,patient}/stats` or `/dashboard` | Role-scoped | Portal dashboards and notifications |
| GET | `/api/reports-export/{daily,revenue,patient/{id}}?format=pdf\|docx` | Role-scoped | PDF/DOCX exports |
| GET | `/api/dashboard/stats` | Yes | Dashboard aggregates |
| POST | `/api/chat` | No | Ask the chatbot |
| GET | `/api/chat/history` | No | Session history |
| DELETE | `/api/chat/history/{key}` | No | Clear history |
| POST | `/api/documents/upload` | Yes | Upload PDF/TXT |
| GET | `/api/documents` | Yes | List documents |
| POST | `/api/documents/{id}/reprocess` | Yes | Re-index |
| DELETE | `/api/documents/{id}` | Yes | Delete document |

## 29. Sample SQL queries

See `database/sample_queries.sql`. Examples:

```sql
-- Dashboard
SELECT (SELECT COUNT(*) FROM patients) AS total_patients,
       (SELECT COUNT(*) FROM appointments WHERE status = 'pending') AS pending;

-- INNER JOIN
SELECT p.full_name, d.full_name AS doctor, a.appointment_date
FROM appointments a
JOIN patients p ON p.patient_id = a.patient_id
JOIN doctors d ON d.doctor_id = a.doctor_id;

-- GROUP BY + HAVING
SELECT status, COUNT(*) AS total FROM appointments
GROUP BY status HAVING COUNT(*) >= 1;

-- RAG retrieval source
SELECT c.content, c.embedding_json, c.source_reference
FROM document_chunks c
JOIN documents d ON d.document_id = c.document_id
WHERE d.processing_status = 'ready';
```

## 30. Common errors and solutions

| Problem | Solution |
|---|---|
| `uv: command not found` | Close and reopen PowerShell after installing UV. |
| `npm: command not found` | Reinstall Node.js and restart PowerShell. |
| Port 8010/5173 in use | Stop the other app or use `--port 8001` / `npm run dev -- --port 5174`. |
| Login 401 | Confirm `admin` / `admin123` and that seed data was applied. |
| Chat says "I do not have that information" | Upload relevant documents or re-index; check `RAG_THRESHOLD`. |
| Rollup native binary blocked | Already handled: `package.json` overrides Rollup with `@rollup/wasm-node`. |
| `pytest` blocked on this machine | Use `uv run python -m pytest`. |
| Database locked | Close DB Browser or stop a second backend process. |
| CORS error in browser | Ensure the frontend URL is in `CORS_ORIGINS` and restart backend. |
| OpenAI errors | Run `uv run python -m app.cli check-openai`; fix placeholder/401/429 in `backend/.env` or leave key empty for offline mode. |

## 31. GitHub upload instructions

```powershell
cd MediFlow
git init
git add .
git commit -m "MediFlow: FastAPI + React + SQLite + RAG hospital demo"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/MediFlow.git
git push -u origin main
```

Check before committing:

```powershell
git status
git check-ignore backend\.env frontend\.env
```

The `.gitignore` excludes `.env`, `.db`, `node_modules`, `.venv`, `dist` and uploads. Never force-add secrets.

## 32. Deployment

### Frontend — Vercel

1. Push to GitHub, import the repo in Vercel.
2. Framework: Vite. Root directory: `frontend`.
3. Environment variable: `VITE_API_URL=https://your-backend.onrender.com`
4. Build command: `npm run build`, output: `dist`.

### Backend — Render (Web Service)

1. Create a Web Service pointing to the repo, root directory `backend`.
2. Build: `uv sync --no-dev`
3. Start: `uv run uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add a **persistent disk** mounted at `/app/data` (SQLite file lives there).
5. Environment variables: `SECRET_KEY`, `DB_PATH=data/mediflow.db`, `SQL_DIR=../database`, `DOCS_DIR=../documents`, `OPENAI_API_KEY`, `CORS_ORIGINS=https://your-frontend.vercel.app`, `EMBEDDING_PROVIDER`.

### Database

SQLite file on the backend persistent disk. Back it up by copying `mediflow.db`. No PostgreSQL or pgvector is used.

### Docker (local alternative)

```powershell
cd MediFlow
docker compose up --build
```

Frontend: http://localhost:3000, backend: http://localhost:8010.

### Production security checklist

- Replace `SECRET_KEY` and the default admin password.
- Set `DEBUG=false`.
- Restrict `CORS_ORIGINS` to exact frontend domains.
- Keep `.env` out of Git; use platform secret storage.
- Enable HTTPS only.
- Back up the SQLite file regularly.
- Replace the in-memory rate limiter with Redis for multiple workers.
- Re-verify any doctor data against official sources before displaying it as real.
- Never expose patient records through public endpoints.

## 33. Future enhancements

- Real OAuth2 provider and refresh tokens.
- Fine-grained role permissions (receptionist, doctor, admin).
- Calendar-based appointment scheduling with verified availability.
- PDF generation for appointment slips.
- Email/SMS notifications.
- Better local embeddings (e.g. sentence-transformers) with SQL-stored vectors.
- Multi-language chatbot.
- Audit log table for all admin changes.

## 34. Testing

Run all tests:

```powershell
cd MediFlow\backend
uv run python -m pytest -q
```

Expected: **46 passed** (original 40 tests + 4 auth/portal RBAC tests + 2 end-to-end portal workflow smoke tests).

Alternative (works on most systems):

```powershell
uv run pytest -q
```

Tests cover authentication (ID/email login, wrong-portal errors, Remember Me expiry, logout), role-based API blocking and read-only catalog boundaries, patient/doctor/department/appointment CRUD, duplicate slots, SQL foreign keys and cascades, seed labels, SQL retrieval, embeddings, LLM responses, document upload/re-index/delete, the chatbot API including medical guardrails, and full portal workflows (registration, appointments, scans, report upload/download, payments, PDF/DOCX exports, emergencies and video consultation links).

## 35. Development phases

1. Architecture and requirements
2. Folder structure
3. SQL schema
4. Reference + fictional seed data
5. FastAPI + SQLite connectivity
6. Patient APIs
7. Doctor/department APIs
8. Appointment APIs
9. React setup
10. Dashboard and all pages
11. Frontend/backend integration
12. OpenAI LLM integration
13. SQL document/embedding storage
14. RAG processing and retrieval
15. Chatbot integration
16. Auth and security
17. Testing and debugging
18. README
19. GitHub upload
20. Deployment

## UI redesign, public landing page & synthetic data (current edition)

### Design & experience

MediFlow uses a premium dark medical green, mint green, white and light grey healthcare identity: soft neutral backgrounds, rounded cards, gentle shadows, hover animations, modern typography and a responsive layout for desktop, tablet and mobile. Icons are provided exclusively by React Icons (no emojis). Real, relevant healthcare photography from Unsplash is used with responsive `srcSet`/`sizes`, careful positioning and dark overlays on the Explore Features hero and login backgrounds.

- **Public landing page** at `/` with a sticky navbar containing the MediFlow healthcare logo, **Home**, **About Us**, **Our Services**, **Explore Features**, **Contact Us** and a prominent **Explore Features** button, plus a collapsible mobile menu, hero, about, services, contact section and footer.
- **Explore Features page** at `/explore-features` — healthcare team hero photo with dark overlay and 10 feature cards (each with a short description and **Learn More** modal): Patient Management, Doctor Management, Employee Management, Department Management, Appointment Booking, Scanning and Diagnostic Management, Medical Reports, Emergency Management, Online Video Consultation and Hospital Revenue Management.
- **Login portal selection** at the bottom of `/explore-features` — title `Welcome to MediFlow – Choose Your Login Portal`, subtitle `Access your personalized healthcare workspace securely.` and three role cards (Admin Portal, Doctor Portal, Employee Portal) with exact role-specific descriptions.
- **Three dedicated login pages** — `/login/admin`, `/login/doctor` and `/login/employee` (each with role ID or email, password, show/hide password, Remember Me, login button, meaningful errors and a role-themed background photo/overlay). Successful login redirects to `/dashboard`, `/doctor` or `/employee`; wrong-portal login is rejected by the API.
- **Patient portal** at `/login` → `/patient` is preserved alongside the new portals.
- **Protected dashboards** — Admin (`/dashboard`), Doctor (`/doctor`), Employee (`/employee`, alias of `/staff`) and Patient (`/patient`) with role guards on both frontend and backend. Logout clears the stored token and returns to the appropriate login page.

The footer explicitly states that MediFlow is an independent educational project and is not officially affiliated with Apollo Hospitals.

### Photo credits & licensing

Background and feature photography is loaded from [Unsplash](https://unsplash.com/license) under the [Unsplash License](https://unsplash.com/license) (free for commercial and non-commercial use, no attribution required; credited here as good practice). The following Unsplash photo IDs are used, sized responsively via `images.unsplash.com` query parameters:

- `photo-1631217868264-e5b90bb7e133` — landing / healthcare team
- `photo-1551076805-e1869033e561` — medical equipment / hospital care
- `photo-1576091160399-112ba8d25d1d` — employee / clinical workspace
- `photo-1584515933487-779824d29309` — healthcare team / features hero
- `photo-1622253692010-333f2da6031d` — doctor / consultation
- `photo-1556761175-b413da4baf72` — admin / operations team
- `photo-1579684385127-1ef15d508118` — patient login / hospital care

Photos are decorative illustrations for this educational demo and do not depict real MediFlow staff or patients.

### Synthetic data note

All patient, doctor and appointment transaction records in `database/seed_data.sql` are **synthetic fictional records** generated for educational testing. Names use realistic Indian/Odisha patterns and locations (Bhubaneswar, Cuttack, Jagatsinghpur, Puri, Khordha, Jajpur, Balasore, Angul), but no record represents an actual person. Current seed: **30 patients, 15 fictional doctors, 14 departments, 50 appointments**, five hospital knowledge documents/chunk sets and sample chat history. Doctor records carry `is_demo = 1` internally to mark them as educational data; ordinary UI labels use normal fictional names rather than "Demo Patient"/"Demo Doctor". Hospital address and website are public reference information only — no phone numbers, emails, fees or schedules are invented.

To apply a fresh seed after changing `database/seed_data.sql`:

```powershell
cd MediFlow\backend
uv run python -c "from app.core.config import settings; settings.DB_PATH = 'data/mediflow.db'; import sqlite3, pathlib; p = pathlib.Path(settings.db_file); p.unlink(missing_ok=True); from app.database.connection import init_db, seed_db; init_db(); seed_db()"
```

### AI configuration behaviour

The chatbot is real: it uses FastAPI endpoints, SQL-stored document chunks, Python hybrid retrieval (cosine + lexical scoring) and OpenAI when `OPENAI_API_KEY` is configured. With no key it uses a deterministic offline embedding plus extractive answers; it does not pretend to call a model. The knowledge base contains no private patient records, and the assistant refuses diagnosis/prescription requests.

### Commands (Windows PowerShell)

```powershell
# Install
cd MediFlow\backend
uv sync --extra dev
cd ..\frontend
npm install

# Run (two terminals)
cd MediFlow\backend
uv run python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8010

cd MediFlow\frontend
npm run dev

# Test
cd MediFlow\backend
uv run python -m pytest -q
cd ..\frontend
npm run build
```

Open http://localhost:5173 for the landing page, http://localhost:8010/docs for Swagger.

---

**Built for learning.** Every record marked `Demo` is fictional, and the chatbot never gives medical advice.
