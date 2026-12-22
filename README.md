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

The FastAPI-integrated React application lives in `frontend/`. The repository-root Vite entrypoint loads the same integrated app, so starting Vite from either the repository root or `frontend/` opens the API-backed website. `VITE_API_URL` points to the backend origin (for example, `http://127.0.0.1:8000`); the frontend appends `/api/...` routes. Set the deployed frontend domain in the backend's `CORS_ORIGINS` value.

Fresh databases are seeded with 30 fictional patients, 15 fictional demo doctors, 14 departments and 50 fictional appointments. Existing databases are not automatically cleared or rewritten; the seed scripts add missing IDs without deleting existing records. Public healthcare photography is loaded from Unsplash image URLs.

MediFlow has two sides:

- **Admin side** — manage patients, doctors, departments, appointments, documents and view a SQL-powered dashboard. Admin routes are protected by JWT authentication and role-based authorization.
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

### Security
bcrypt password hashing, JWT, role-based authorization, parameterized SQL, Pydantic validation, file type/size checks, per-IP rate limiting, CORS allow-list, generic error responses and no secrets in source code.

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
 │          dashboard, chat, documents, health                   │
 │ Services: SQL repositories + auth_service + chat_service     │
 └──────────────┬──────────────────────────────┬────────────────┘
                │ parameterized sqlite3        │ RAG pipeline
                ▼                              ▼
 ┌──────────────────────────┐   ┌────────────────────────────────┐
 │ SQLite mediflow.db       │   │ document_loader -> chunker      │
 │ 9 tables + 2 views       │   │ -> embedding_service            │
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
│   │   ├── components/{Sidebar,Topbar,DataTable,Modal,Loader,Alert,Badge,ConfirmDialog,SourceList}.jsx
│   │   ├── pages/{Login,Dashboard,Patients,AddPatient,PatientDetails,Doctors,DoctorDetails,
│   │   │          Departments,Appointments,BookAppointment,Chatbot,Documents,AdminProfile}.jsx
│   │   ├── layouts/MainLayout.jsx
│   │   ├── services/{api,authService,patientService,doctorService,departmentService,
│   │   │            appointmentService,chatService,documentService,dashboardService}.js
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
│   │   ├── api/{auth,patients,doctors,departments,appointments,dashboard,chat,documents,health}.py
│   │   ├── core/{config,security,logging}.py
│   │   ├── database/{connection,schema_check,seed_check}.py
│   │   ├── schemas/{common,auth,patient,doctor,department,appointment,chat,document,dashboard}.py
│   │   ├── services/{auth_service,patient_service,doctor_service,department_service,
│   │   │            appointment_service,dashboard_service,document_service,chat_service}.py
│   │   ├── models/domain.py
│   │   ├── rag/{document_loader,text_chunker,embedding_service,vector_store,retriever,
│   │   │        llm_service,rag_pipeline}.py
│   │   └── main.py
│   ├── tests/{conftest,test_auth,test_patients,test_doctors,test_departments,
│   │          test_appointments,test_database,test_rag,test_llm,test_chat,test_documents}.py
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
3. Put the key in `backend/.env`:

```powershell
notepad backend\.env
```

Replace `OPENAI_API_KEY=` with `OPENAI_API_KEY=sk-your-real-key`.

**Never commit `.env` or paste a key into source code.** Leaving the key empty is fine: the project runs in offline extractive mode.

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

Frontend: `VITE_API_URL=http://127.0.0.1:8000`.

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
uv run python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

On most Windows machines `uv run uvicorn app.main:app ...` also works. The `python -m` form avoids local Application Control policies that can block `.exe` entry points.

Health check: open http://localhost:8000/api/health
API docs: http://localhost:8000/docs

## 25. Frontend execution

Open a **second** PowerShell window:

```powershell
cd MediFlow\frontend
npm run dev
```

Open http://localhost:5173 and log in with:

- Username: `admin`
- Password: `admin123`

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

Swagger UI: http://localhost:8000/docs
ReDoc: http://localhost:8000/redoc

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/login` | No | Get JWT |
| GET | `/api/auth/me` | Yes | Current admin |
| POST | `/api/auth/logout` | Yes | Logout |
| GET | `/api/health` | No | DB + seed diagnostics |
| POST/GET | `/api/patients` | Yes | Create / list |
| GET/PUT/DELETE | `/api/patients/{id}` | Yes | Read / update / delete |
| GET | `/api/patients/{id}/appointments` | Yes | Patient history |
| POST/GET | `/api/doctors` | Yes | Create / list |
| GET/PUT/DELETE | `/api/doctors/{id}` | Yes | Read / update / delete |
| GET/POST | `/api/departments` | Yes | List / create |
| GET/PUT/DELETE | `/api/departments/{id}` | Yes | Read / update / delete |
| GET | `/api/departments/{id}/doctors` | Yes | Department doctors |
| POST/GET | `/api/appointments` | Yes | Book / list |
| GET/PUT/DELETE | `/api/appointments/{id}` | Yes | Read / update / delete |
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
| Port 8000/5173 in use | Stop the other app or use `--port 8001` / `npm run dev -- --port 5174`. |
| Login 401 | Confirm `admin` / `admin123` and that seed data was applied. |
| Chat says "I do not have that information" | Upload relevant documents or re-index; check `RAG_THRESHOLD`. |
| Rollup native binary blocked | Already handled: `package.json` overrides Rollup with `@rollup/wasm-node`. |
| `pytest` blocked on this machine | Use `uv run python -m pytest`. |
| Database locked | Close DB Browser or stop a second backend process. |
| CORS error in browser | Ensure the frontend URL is in `CORS_ORIGINS` and restart backend. |
| OpenAI errors | Check key or leave it empty to use offline mode. |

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

Frontend: http://localhost:3000, backend: http://localhost:8000.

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

Expected: **42 passed**.

Alternative (works on most systems):

```powershell
uv run pytest -q
```

Tests cover authentication, patient/doctor/department/appointment CRUD, duplicate slots, SQL foreign keys and cascades, seed labels, SQL retrieval, embeddings, LLM responses, document upload/re-index/delete and the chatbot API including medical guardrails.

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

---

**Built for learning.** Every record marked `Demo` is fictional, and the chatbot never gives medical advice.
