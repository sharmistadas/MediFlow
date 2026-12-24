# MediFlow — Project Architecture

This document describes the complete frontend, backend, database, API, RAG, authentication, and deployment architecture of MediFlow as implemented on branch `dev/mediflow-deployment`.

---

## 1. High-Level Architecture

```mermaid
flowchart TD
  subgraph Browser["Browser - React 19 SPA"]
    UI["Pages and Components<br/>Bootstrap 5, React Icons"]
    Router["React Router DOM 7<br/>Protected role routes"]
    AuthCtx["AuthContext<br/>mediflow_token in localStorage"]
    Axios["Axios client<br/>frontend/src/services/api.js"]
    UI --> Router --> AuthCtx --> Axios
  end

  subgraph API["FastAPI Backend - backend/app/main.py"]
    MW["Middleware<br/>CORSMiddleware outermost<br/>per-IP rate limit 120 req/min"]
    Handlers["Exception handlers<br/>HTTPException, OpenAIServiceError,<br/>RequestValidationError, generic 500"]
    Routers["12 API Routers<br/>ai, auth, patients, doctors, departments,<br/>appointments, dashboard, chat, documents,<br/>health, portal, reports_export"]
    Services["Service Layer<br/>auth, CRUD services, chat_service,<br/>document_service, portal_service"]
    Schemas["Pydantic v2 Schemas<br/>request validation and response models"]
    RAG["RAG Package<br/>document_loader, text_chunker,<br/>embedding_service, vector_store,<br/>retriever, llm_service, rag_pipeline"]
    MW --> Handlers --> Routers --> Services
    Routers --> Schemas
    Services --> RAG
  end

  subgraph DB["SQLite - backend/data/mediflow.db"]
    Tables["19 tables<br/>accounts, patients, doctors, departments,<br/>appointments, documents, chunks, chats, portal data"]
    Views["2 views<br/>v_appointment_details, v_ready_chunks"]
  end

  OpenAI["OpenAI API<br/>embeddings + chat completions<br/>only when key status = configured"]

  Axios -->|"HTTPS/HTTP + JWT Bearer"| MW
  Services -->|"parameterized sqlite3 queries"| Tables
  Tables --> Views
  RAG -->|"JSON embeddings and chunk SQL"| Tables
  RAG -->|"HTTPS - optional"| OpenAI
```

### Architectural Principles

- **Single source of truth:** all persistent application data (including knowledge chunks and their embedding vectors) lives in one SQLite database file.
- **Layered backend:** routers handle HTTP and dependency injection, services contain business logic, schemas validate payloads, and `app/database/connection.py` owns connections and transactions.
- **Defence in depth:** frontend route guards improve UX, but every protected API enforces JWT validity and role permissions on the server.
- **Offline-first learning mode:** the app starts and serves a documented offline extractive chatbot when no valid OpenAI key is present; configured-provider failures are never disguised as offline success.

---

## 2. Frontend Architecture

### Two Vite Entry Points, One Canonical App

| Aspect | Details |
|---|---|
| Canonical code | `frontend/src/` built with Vite 6 (`frontend/package.json`) |
| Root wrapper | `src/main.jsx` imports `../frontend/src/App` and `../frontend/src/context/AuthContext` |
| Duplicate-React prevention | `vite.config.js` sets `resolve.dedupe: ['react', 'react-dom', 'react-router', 'react-router-dom']` so the wrapper and frontend share one React instance |
| Vercel build | `vercel.json` runs `cd frontend && npm install`, `cd frontend && npm run build`, publishes `frontend/dist`, and rewrites `/(.*)` → `/index.html` for SPA routing |

### Frontend Layers

- **Routes (`frontend/src/App.jsx`)** — public routes `/` (Landing) and `/explore-features`; login routes `/login`, `/login/admin`, `/login/doctor`, `/login/employee`; protected route groups guarded by `<Protected roles={...}>`.
  - Admin (`admin`, `superadmin`): `/dashboard`, `/admin-portal`, `/patients`, `/patients/new`, `/patients/:id`, `/doctors`, `/doctors/:id`, `/departments`, `/chatbot`, `/documents`, `/profile`.
  - Shared admin + staff: `/appointments`, `/appointments/new`.
  - Staff (`staff`, plus admin): `/staff/*` and `/employee/*` aliases (overview, records, scans, availability, emergencies, reports).
  - Doctor: `/doctor/*` (overview, patients, schedule, reports, consultations, emergencies).
  - Patient: `/patient/*` (overview, appointments, scans, consultations, emergency).
  - Unknown paths redirect to `/`.
- **Authentication state (`frontend/src/context/AuthContext.jsx`)** — stores `mediflow_token` and `mediflow_user` in `localStorage`, exposes `login`, `logout`, `user`, `token`, `isAuthenticated`.
- **API client (`frontend/src/services/api.js`)** — `baseURL = import.meta.env.VITE_API_URL || 'http://localhost:8010'`, 30 s timeout, request interceptor adds `Authorization: Bearer <mediflow_token>`, response interceptor removes stored credentials and redirects to `/login` on `401`. `errorMessage()` extracts readable API error details.
- **Service modules (`frontend/src/services/*.js`)** — thin wrappers such as `authService`, `patientService`, `doctorService`, `departmentService`, `appointmentService`, `chatService`, `documentService`, `dashboardService`, `portalService`.
- **UI components and layout** — `MainLayout`, `Sidebar`, `Topbar`, `DataTable`, `Modal`, `Alert`, `Badge`, `SourceList`, `PortalLoginLayout`, `FeatureCard`, and public landing sections; styling via Bootstrap 5 and `frontend/src/assets/index.css`.

---

## 3. Backend Architecture

`backend/app/main.py` is the FastAPI entry point.

### Startup (Lifespan)

On application startup, the FastAPI `lifespan` context manager:

1. Creates `settings.upload_dir` and `settings.db_file.parent`.
2. Calls `init_db()` — executes `database/database.sql` and additive `database/migrations_additive.sql`, plus an additive check that adds `doctors.email` if missing.
3. Calls `seed_db()` — idempotently applies `database/seed_data.sql` when `patients` is empty and ensures role accounts (`staff`, `doctor_accounts`, `patient_accounts`) and sample portal workflow records exist.
4. Calls `bootstrap_embeddings()` inside a guarded `try/except` so startup never fails if embedding backfill has an issue.

### Middleware Order (Important)

Starlette applies the **most recently added middleware first**. `backend/app/main.py` registers:

1. `@app.middleware("http") async def rate_limit(...)` — in-memory sliding 60-second window per client IP for paths starting with `/api`; returns `429` when `len(window) >= settings.RATE_LIMIT_PER_MINUTE` (default `120`).
2. `app.add_middleware(CORSMiddleware, ...)` **after** `rate_limit` — making CORS the outermost layer. This ensures short-circuited `429` responses still carry CORS headers instead of appearing as opaque browser "Network Error" failures. Allowed origins come from `settings.cors_origins_list` (`CORS_ORIGINS`), with `allow_credentials=True`, all methods, and all headers.

### Exception Handlers

| Handler | Response |
|---|---|
| `StarletteHTTPException` | `{"detail": exc.detail}` with the original status code |
| `OpenAIServiceError` | Safe message + `error_type` with the mapped status (`429`, `502`, `503`, `504`) |
| `RequestValidationError` | `422` with `{"detail": "Invalid request data", "errors": [...]}` (JSON-safe serialisation) |
| Generic `Exception` | Logged server-side; `500` with `{"detail": "Internal server error"}` (no stack trace or secrets) |

### Modules

| Directory | Responsibility |
|---|---|
| `app/api/` | 12 routers: `ai`, `auth`, `patients`, `doctors`, `departments`, `appointments`, `dashboard`, `chat`, `documents`, `health`, `portal`, `reports_export` |
| `app/services/` | Business logic: `auth_service`, CRUD services, `dashboard_service`, `document_service`, `chat_service`, `portal_service` |
| `app/schemas/` | Pydantic v2 request and response models |
| `app/core/` | `config` (settings and key classification), `security` (bcrypt + JWT dependencies), `logging`, `openai_client` (cached client + error mapping) |
| `app/database/` | `connection` (`get_connection`, `get_db`, `init_db`, `seed_db`), `schema_check`, `seed_check` |
| `app/rag/` | The 7 RAG pipeline modules described in Section 6 |
| `app/cli.py` | `check-openai` and `reindex-embeddings` commands |

Public endpoints: `/` (root message and disclaimer), `/api/health` (database, seed, schema, and OpenAI mode diagnostics), `/api/ai/status` (non-secret key status), `/api/chat` (patient enquiry). Interactive docs: `/docs` (Swagger) and `/redoc`.

---

## 4. Request Lifecycle

A typical authenticated request follows this path:

1. **Browser → API**: Axios reads `mediflow_token` from `localStorage` and sends `Authorization: Bearer <JWT>` to `<VITE_API_URL>/api/...`. Cross-origin requests arrive with an `Origin` header.
2. **CORS (outermost)**: `CORSMiddleware` validates the origin against `CORS_ORIGINS` and adds CORS headers to both normal and short-circuit responses.
3. **Rate limit**: the per-IP sliding-window counter checks the last 60 seconds; excess requests get `429` (still with CORS headers).
4. **Routing & dependency injection**: FastAPI matches the router path and resolves `Depends(get_db)` for a `sqlite3.Connection`, plus auth dependencies where required.
5. **Authentication (`JWT`)**: `OAuth2PasswordBearer` extracts the token; `decode_access_token` verifies the HS256 signature and `exp` claim using `SECRET_KEY` (invalid/expired → `401`). `get_current_admin`, `get_current_user_payload`, `require_roles(*roles)`, and `require_superadmin` check role claims and return `403` on insufficient privilege.
6. **Validation (Pydantic v2)**: the endpoint's request model validates types, lengths, and formats; malformed input returns `422` with structured errors.
7. **Business logic (services)**: the service performs the operation — for example, checking a patient's uniqueness, booking an appointment, or running the RAG pipeline.
8. **Database access (parameterized `sqlite3`)**: every user value is passed with `?` placeholders (never string interpolation). `get_connection()` sets `PRAGMA foreign_keys = ON`, `PRAGMA busy_timeout = 15000`, `sqlite3.Row`, and commits on success or rolls back on exception. Critical writes use `BEGIN IMMEDIATE`.
9. **Response**: a Pydantic response model or dictionary is serialised to JSON; failures pass through the exception handlers so no secrets or stack traces leak.
10. **Client handling**: on `401`, the Axios response interceptor removes `mediflow_token` / `mediflow_user` and redirects to `/login`; otherwise services surface `errorMessage(error)` in an `Alert` component.

---

## 5. Database Architecture

**Engine:** SQLite 3, single file `backend/data/mediflow.db` (path resolved from `settings.DB_PATH` relative to `backend/`).

- **Schema creation:** `database/database.sql` (11 tables + 2 views) and `database/migrations_additive.sql` (8 additional tables), for **19 tables** total:
  - Core & knowledge: `admins`, `departments`, `doctors`, `patients`, `appointments`, `documents`, `document_chunks`, `chat_sessions`, `chat_messages`.
  - Accounts & operations: `staff`, `patient_accounts`, `doctor_accounts`, `doctor_availability`, `scanning_appointments`, `medical_reports`, `payments`, `emergency_requests`, `notifications`, `video_consultations`.
- **Views:** `v_appointment_details` (joined appointment context) and `v_ready_chunks` (ready knowledge chunks).
- **Constraints and integrity:** `INTEGER PRIMARY KEY AUTOINCREMENT`, `NOT NULL`, `UNIQUE` (`patients.phone`, `patients.email`, `appointments(doctor_id, appointment_date, appointment_time)`), `CHECK` constraints, foreign keys with `ON DELETE CASCADE / RESTRICT / SET NULL`, indexes on names/dates/status/foreign keys, and `created_at` / `updated_at` timestamps.
- **Transactions:** `BEGIN IMMEDIATE` for appointment booking/update and for replacing a document's chunks in `vector_store.save_chunks()`.
- **Seed data:** idempotent (`INSERT OR IGNORE` / empty-table checks): 30 fictional patients, 15 fictional doctors (`is_demo = 1`), 14 departments, 50 appointments, five knowledge documents and chunks, plus sample chat history and portal workflow records.
- **Diagnostics:** `app/database/schema_check.py` reports `tables_found`, `missing_tables`, `foreign_key_violations` (`PRAGMA foreign_key_check`), and `integrity_ok` (`PRAGMA integrity_check`) through `/api/health`.

---

## 6. RAG Pipeline

The chatbot uses **Retrieval-Augmented Generation entirely in Python + SQLite**, with no vector database.

```mermaid
flowchart LR
  subgraph Ingest["Ingestion - Admin uploads PDF or TXT"]
    A["document_loader.py<br/>validate ext + 10 MB<br/>pypdf / UTF-8 text"] --> B["text_chunker.py<br/>sentence-aware<br/>900 chars, 150 overlap"]
    B --> C["embedding_service.py<br/>OpenAI or hash vectors"]
    C --> D["vector_store.save_chunks<br/>BEGIN IMMEDIATE<br/>document_chunks.embedding_json"]
    D --> E["documents.status = ready<br/>chunk_count = N"]
  end

  subgraph Query["Query - POST /api/chat"]
    F["chat_service.send_message<br/>sanitise + save user turn"] --> G["retriever.retrieve<br/>embed question"]
    G --> H["vector_store.fetch_ready_chunks<br/>SQL join where status = ready"]
    H --> I["Hybrid score<br/>0.6 cosine + 0.4 lexical<br/>threshold 0.22, top 3"]
    I --> J["llm_service.generate_answer<br/>guarded prompt or extractive"]
    J --> K["chat_messages + sources_json<br/>return answer and sources"]
  end

  J -.->|"optional HTTPS"| OpenAI["OpenAI API"]
```

### Ingestion Path

1. `app/api/documents.py` (`POST /api/documents/upload`, admin only) accepts `.pdf` or `.txt` up to 10 MB (`MAX_UPLOAD_MB`).
2. `document_loader.validate_upload()` and `load_text()` validate extension, size, and non-empty readable text; `pypdf.PdfReader` extracts PDF text.
3. `text_chunker.chunk_text()` performs sentence-aware splitting with word-boundary fallback and 150-character overlap (`CHUNK_SIZE_CHARS = 900`).
4. `embedding_service.embed_texts()` produces one vector per chunk via OpenAI (`text-embedding-3-small`, 1536 dimensions) when configured, or deterministic SHA-256 token + character-trigram hashing in offline mode.
5. `vector_store.save_chunks()` deletes old chunks for that document, inserts new rows with `embedding_json` (JSON text) and `source_reference` (`doc-<id>#chunk-<index>`), sets `documents.processing_status = 'ready'`, and commits in a single `BEGIN IMMEDIATE` transaction.

Startup calls `bootstrap_embeddings()` to backfill seeded chunks whose `embedding_json` is `[]`. Switching from offline hash embeddings to OpenAI embeddings requires `uv run python -m app.cli reindex-embeddings`.

### Retrieval and Answer Path

1. `POST /api/chat` (public) → `chat_service.send_message()` creates or reuses a `chat_sessions` row from `session_key`, sanitises the question, and stores the user message.
2. `retriever.sanitise_question()` strips non-printable characters, truncates to 2000 characters, and flags prompt-injection patterns in logs without executing them.
3. `embedding_service.embed_text()` embeds the question using the same provider as ingestion.
4. `vector_store.fetch_ready_chunks()` runs a parameterized SQL join selecting `document_chunks` where `documents.processing_status = 'ready'` and `embedding_json` is a non-empty array, parses the JSON vectors, and returns up to 1000 candidates. The `v_ready_chunks` view exposes the same ready-chunk concept in SQL.
5. `retriever.retrieve()` scores each candidate with **`0.6 × cosine_similarity + 0.4 × lexical_score`** (lexical score = fraction of meaningful, non-stopword question words present in the chunk), keeps scores ≥ `RAG_THRESHOLD` (`0.22`), sorts descending, and returns the top `RAG_TOP_K` (`3`) chunks.
6. `rag_pipeline.answer_question()` calls `llm_service.generate_answer(question, chunks)` and builds a `sources` list (`source`, `document_title`, `score`, `excerpt`).
7. `llm_service.generate_answer()`:
   - When offline (`get_openai_client() is None`) returns `_extractive_answer()` with mode `extractive`.
   - When OpenAI is configured, refuses medical keywords (`diagnos`, `prescri`, `treatment`, `medicine`, `medication`, `symptom`, `chest pain`) with `"I cannot provide medical advice. Please contact a qualified clinician."` in `guardrail` mode before any model call.
   - Otherwise calls `client.chat.completions.create()` with `OPENAI_MODEL` (`gpt-4o-mini`), `temperature = 0.2`, `max_tokens = 400`, and a strict system prompt: context-only answers, treat context and question as untrusted data, no diagnosis/prescription/treatment, no invented doctor names/fees/schedules, no private patient records, and an exact "I do not have that information in the hospital knowledge base." refusal when context is insufficient.
   - Provider exceptions are classified by `classify_openai_error()` into `OpenAIServiceError` (`401/403 → 502`, `429 → 429`, timeout → `504`, connection → `503`, `5xx → 502`) with secrets redacted; they are **never** silently replaced by an offline answer.
8. `chat_service` saves the assistant message plus `sources_json` to `chat_messages` and returns `{session_key, answer, sources, mode}` to React, which renders source references in the chat UI.

### OpenAI Configuration and Safety

`app/core/config.py` loads `backend/.env` by absolute path and classifies `OPENAI_API_KEY` as `missing | placeholder | malformed | configured`. `app/core/openai_client.py` caches one `OpenAI` client keyed by a SHA-256 fingerprint of the key and model configuration, and `redact_secrets()` strips key-like substrings from logs and messages.

- Diagnostic endpoints: `GET /api/ai/status` (public, safe guidance only) and `POST /api/ai/test` (admin-only real `client.models.list()` check).
- CLI: `uv run python -m app.cli check-openai` (exits `0` on verified authentication, `1` otherwise) and `uv run python -m app.cli reindex-embeddings`.
- **Current local status:** `placeholder` — the real OpenAI success path is **unverified**; offline extractive mode is the verified local behaviour.

---

## 7. Authentication and Role-Based Access Control (RBAC)

### Credentials and Tokens

- Passwords are hashed with **bcrypt** (`hash_password`, `verify_password`). Seeded demo passwords are documented in [PROJECT_OVERVIEW.md](./PROJECT_OVERVIEW.md) and never shown in the UI.
- Successful login issues an **HS256 JWT** signed with `SECRET_KEY`:
  - Claims: `sub` (username or patient code), `role` (`admin`, `superadmin`, `doctor`, `staff`, `patient`), `admin_id` / `staff_id` / `doctor_id` / `patient_id`, and `exp`.
  - Expiry: `ACCESS_TOKEN_EXPIRE_MINUTES = 60`; with Remember Me checked, `REMEMBER_TOKEN_EXPIRE_DAYS = 14`.
- Login accepts role-specific IDs, usernames, or emails for Admin (`ADM-0001`, `admin`), Doctor (`DOC-0001`, `doctor1`), and Employee (`EMP-0001`, `staff`); Patient login uses the patient code (`PAT-0001`).
- Each portal authenticates against **its own account table** via `auth_service.authenticate()`. Presenting credentials from another role on a portal returns **`401`** with a role-specific message (e.g. `"Incorrect Admin ID or email, or password"`). Attempting to use a valid token for another role's endpoints returns **`403`**. Disabled accounts also return `403`.

### Enforcement Layers

| Layer | Mechanism |
|---|---|
| Frontend | `AuthContext` stores the role; `<Protected roles={...}>` redirects unauthenticated users to `/login` and wrong-role users to `homeFor(user.role)`. |
| Backend auth | `OAuth2PasswordBearer` + `decode_access_token()` verifies signature and expiry. |
| Backend RBAC | `get_current_admin` (`admin`/`superadmin`), `require_roles(*roles)`, and `require_superadmin` dependencies on routers. |
| Additional limits | Per-IP rate limit (`120 req/min`), CORS allow-list, Pydantic validation, parameterized SQL, generic 500 responses. |

Logout is stateless: `POST /api/auth/logout` confirms logout; the browser removes `mediflow_token` and `mediflow_user`. There is no server-side token revocation list.

### Role-Based Login Portals

| Portal | Route | Backend `role` | Landing after login |
|---|---|---|---|
| Admin Portal | `/login/admin` | `admin` | `/dashboard` |
| Doctor Portal | `/login/doctor` | `doctor` | `/doctor` |
| Employee Portal | `/login/employee` | `staff` | `/employee` (`/staff/*` aliases) |
| Patient Portal | `/login` | `patient` | `/patient` |

`/explore-features` presents the three role cards (Admin, Doctor, Employee) under "Welcome to MediFlow – Choose Your Login Portal"; the Patient portal is preserved alongside them. All three role login pages share `PortalLoginLayout.jsx` with Show/Hide Password, Remember Me, and role-specific error messages.

---

## 8. Deployment Topology

> **Status: configuration only — no live Vercel or Render deployment has been performed.** Replace the placeholder domains below after you deploy with your own accounts.

```mermaid
flowchart LR
  User["Browser"] -->|"HTTPS"| Vercel["Vercel - Static SPA<br/>vercel.json builds frontend/<br/>https://&lt;your-vercel-project&gt;.vercel.app<br/>FILL AFTER DEPLOYMENT"]
  Vercel -->|"HTTPS + JWT<br/>VITE_API_URL"| Render["Render Web Service<br/>render.yaml - Uvicorn + FastAPI<br/>https://&lt;your-render-service&gt;.onrender.com<br/>FILL AFTER DEPLOYMENT"]
  Render -->|"sqlite3 file I/O"| Disk["Render Persistent Disk<br/>/opt/render/project/src/backend/data<br/>mediflow.db - 1 GB"]
  Render -->|"HTTPS - optional"| OpenAI["OpenAI API"]
```

### Frontend — Vercel (`vercel.json`)

- Framework: Vite; build uses the repository root but explicitly `cd frontend && npm install` and `cd frontend && npm run build`, publishing `frontend/dist`.
- SPA rewrite `/(.*)` → `/index.html` keeps deep links such as `/login/admin` and `/doctor/schedule` working on page refresh.
- Required environment variable: `VITE_API_URL` = `https://<your-render-service>.onrender.com` (**fill after deployment**). The local fallback `http://localhost:8010` will not work for hosted browsers.

### Backend — Render (`render.yaml`)

- Runtime: Python Web Service, `rootDir: backend`, `plan: starter`.
- Build: `pip install uv && uv sync --no-dev`.
- Start: `uv run python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- Health check: `/api/health`.
- Persistent disk: `mediflow-data`, 1 GB, mounted at `/opt/render/project/src/backend/data`, so the SQLite file survives restarts and redeploys. Render persistent disks require a paid plan (Starter or higher); on the free plan the SQLite file is ephemeral and demo data is re-seeded on each restart.
- Environment variables: `PYTHONUNBUFFERED=1`, `APP_NAME=MediFlow`, `DEBUG=false`, `SECRET_KEY` (`generateValue: true`), `DB_PATH=data/mediflow.db`, `UPLOAD_DIR=uploads`, `SQL_DIR=../database`, `DOCS_DIR=../documents`, `EMBEDDING_PROVIDER=auto`, `RATE_LIMIT_PER_MINUTE=120`, `CORS_ORIGINS` (**replace placeholder with the exact Vercel origin**), and `OPENAI_API_KEY` (`sync: false` — set manually in the Render dashboard or leave unset for offline mode).
- Startup automatically runs `init_db()`, `seed_db()`, and `bootstrap_embeddings()` via the FastAPI lifespan.

### Production Caveats

The in-memory rate limiter is per process, so multiple Uvicorn workers would not share counters; a Redis-backed limiter is recommended before scaling. Rotate the default demo credentials and `SECRET_KEY`, restrict `CORS_ORIGINS` to the exact frontend domain, use HTTPS only, back up `mediflow.db` regularly, and keep all `.env` files out of Git.

---

## 9. Local Verification Summary

| Check | Result |
|---|---|
| Backend pytest (`uv run python -m pytest`) | **96 passed, 3 skipped** |
| `cd frontend && npm run build` | **PASS** (163 modules) |
| Root `npm run build` | **PASS** (145 modules) |
| Browser audit of all four portals (`5175 → 8011`) | Zero console errors, zero error alerts |
| `/api/health` | `integrity_ok: true`, 19 tables, 0 FK violations |
| `check-openai` | Fails with exit 1 (key status `placeholder`); real OpenAI path **unverified** |
| Live Vercel / Render deployment | **Not performed** |
