# MediFlow — Project Overview

> **Educational disclaimer:** MediFlow is an **independent educational demo project**. It is **not** an official Apollo Hospitals application and is **not affiliated with, endorsed by, or connected to Apollo Hospitals**. Hospital address and specialty names are used only as public reference information. **All patients, doctors, appointments, chat records, scans, payments and other transaction data are fictional seed data** created for learning and testing. No real doctor schedules, consultation fees, availability, or patient health information are stored or invented. The AI assistant never diagnoses, prescribes, or gives medical advice.

---

## 1. What MediFlow Is

MediFlow is a full-stack **hospital management and patient enquiry demo** built with React, Bootstrap 5, FastAPI, SQLite, and an optional OpenAI-powered RAG chatbot. It combines an ordinary relational CRUD application with role-based workspaces and a document-grounded question-answering assistant, so a student or interviewer can see how the pieces of a modern web application fit together in one codebase.

The application has three sides:

1. **Public website** — a healthcare landing page at `/` (Home, About Us, Our Services, Explore Features, Contact Us) and a dedicated feature showcase at `/explore-features` with 10 feature cards and role-based portal selection.
2. **Role-based workspaces** — separate login pages and protected dashboards for **Admin**, **Doctor**, **Employee (Staff)**, and **Patient** users. Each role sees only its own routes and API resources.
3. **Patient enquiry assistant** — a chatbot that answers general hospital questions using **Retrieval-Augmented Generation (RAG)** over documents stored in SQLite, returning answers with source references.

The reference hospital used for public information is Apollo Hospitals, Bhubaneswar (Plot No. 251, Sainik School Road, Unit 15, Gajapati Nagar, Bhubaneswar, Odisha – 751005). This is public reference context only; no official data feed or affiliation exists.

---

## 2. Repository and Branch

| Item | Value |
|---|---|
| Repository | https://github.com/sharmistadas/MediFlow.git |
| Development branch | `dev/mediflow-deployment` |
| `main` branch | Untouched by this documentation work |
| Frontend canonical source | `frontend/src/` (Vite 6) |
| Root Vite wrapper | `src/main.jsx` importing `../frontend/src/App` |
| Backend source | `backend/app/` |
| Database file | `backend/data/mediflow.db` |
| Deployment status | **Not deployed live** — `vercel.json` and `render.yaml` are prepared on the dev branch; no live URLs exist yet. |

---

## 3. Project Objectives

1. Learn a clean full-stack architecture: **React → FastAPI → SQLite → OpenAI**.
2. Practise relational database design with primary/foreign keys, `UNIQUE` and `CHECK` constraints, indexes, views, and transactions.
3. Understand **RAG without a separate vector database** — embeddings are stored as JSON text in SQLite and similarity is computed in Python.
4. See how **JWT authentication, bcrypt hashing, Pydantic validation, RBAC, and rate limiting** work in a real API.
5. Produce a portfolio-quality project with automated tests, clear documentation, and deployment configuration.

---

## 4. Problems Solved

| Real-world problem | How MediFlow addresses it (in demo form) |
|---|---|
| Scattered hospital workflows (registration, appointments, scans, reports, billing) | A single FastAPI backend and SQLite schema connect these workflows through shared `patients`, `doctors`, `departments`, and `appointments` records. |
| Duplicate appointment bookings | A `UNIQUE (doctor_id, appointment_date, appointment_time)` constraint plus `BEGIN IMMEDIATE` transactions prevent two bookings for the same doctor and slot. |
| Patients cannot easily find general hospital information | A document-grounded chatbot answers common questions (location, departments, visiting guidance) and cites the knowledge chunks it used. |
| Mixed user permissions in one application | Four distinct roles with frontend route guards and backend role checks; a login on the wrong portal is rejected with a role-specific error. |
| Hard-to-debug setups for beginners | One SQLite file, idempotent startup seeding, automatic database bootstrap in the FastAPI lifespan, and clear health diagnostics at `/api/health`. |
| Risk of invented medical advice | Guardrails refuse diagnosis/prescription/treatment questions, and the LLM system prompt restricts answers to supplied knowledge-base context. |

---

## 5. Real-World Applications (Design Mapping)

The patterns demonstrated here map to real healthcare software, with the important caveat that **this repository is a learning demo, not a clinical system**:

- **Hospital operations dashboard** → administrators monitor registrations, appointment status breakdowns, staff, payments, and exportable daily/revenue/patient reports (PDF and DOCX).
- **Front-desk / employee desk** → patient registration, appointment scheduling, doctor availability, scanning schedules, medical report upload/download, emergency request triage, and notifications.
- **Doctor workspace** → patient lists and histories, schedules, reports, video consultation links, and emergency cases.
- **Patient self-service** → appointment history, scans, consultation links, emergency requests, and general enquiries.
- **Knowledge-assisted enquiry** → the same RAG design pattern is used in real hospitals for visitor FAQs, service guides, and policy lookups, provided the knowledge base is curated and clinically reviewed.

---

## 6. User Roles and Login Portals

| Role | Login page | Destination | Main capabilities |
|---|---|---|---|
| Admin (`admin`, `superadmin`) | `/login/admin` | `/dashboard` | Full patient/doctor/department/appointment management, `/admin-portal`, staff & payments, `/chatbot`, `/documents` (PDF/TXT upload and re-indexing), `/profile`, exports |
| Doctor | `/login/doctor` | `/doctor` | Overview, patients, schedule/availability, reports, consultations, emergencies; read-only catalog access |
| Employee (`staff`) | `/login/employee` | `/employee` (aliases `/staff/*`) | Overview, patient records, scans, availability, emergencies, reports; shared `/appointments` access with admin |
| Patient | `/login` | `/patient` | Personal appointments, scans, consultations, emergency request, notifications |
| Public visitor | No login needed | `/`, `/explore-features`, chatbot API | Landing pages and general hospital enquiry via `POST /api/chat` |

### Demo Credentials (Educational Use Only)

These seeded accounts are for local demonstration and testing. **Change or remove them before any real deployment.**

| Portal | ID / Username | Seeded email | Password |
|---|---|---|---|
| Admin Portal (`/login/admin`) | `ADM-0001` or `admin` | `admin@mediflow.local` | `admin123` |
| Doctor Portal (`/login/doctor`) | `DOC-0001` or `doctor1` | `doctor1@mediflow.local` | `doctor123` |
| Employee Portal (`/login/employee`) | `EMP-0001` or `staff` | `staff@mediflow.local` | `staff123` |
| Patient Portal (`/login`) | `PAT-0001` | — (patient-code login) | `patient123` |

Admin, Doctor, and Employee portals accept a role-specific ID, username, or email. The Patient portal accepts a patient code. Passwords are stored as **bcrypt hashes**, never as plain text. A wrong-portal login is rejected by the backend (`HTTP 401` with a role-specific message), and using a token to access another role's endpoints returns `HTTP 403`.

---

## 7. Current Implementation Scope

**Backend and database**

- FastAPI application in `backend/app/main.py` with 12 API routers (`ai`, `auth`, `patients`, `doctors`, `departments`, `appointments`, `dashboard`, `chat`, `documents`, `health`, `portal`, `reports_export`), Pydantic v2 schemas, service layer, core utilities, and RAG modules.
- Single SQLite database `backend/data/mediflow.db` containing **19 tables** and **2 views** (`v_appointment_details`, `v_ready_chunks`), built from `database/database.sql` plus additive `database/migrations_additive.sql` and seeded idempotently from `database/seed_data.sql` and `backend/app/database/connection.py`.
- Seeded data: **30 fictional patients, 15 fictional doctors (`is_demo = 1`), 14 departments, 50 appointments**, five hospital knowledge documents with chunks, and sample chat history and portal workflow records.
- Safety features: parameterized SQL (`?` placeholders), `PRAGMA foreign_keys = ON`, `BEGIN IMMEDIATE` transactions, `UNIQUE` constraints on `patients.phone`, `patients.email`, and `appointments(doctor_id, date, time)`.
- Authentication and security: bcrypt password hashes, JWT signed with HS256 (`ACCESS_TOKEN_EXPIRE_MINUTES = 60`, `REMEMBER_TOKEN_EXPIRE_DAYS = 14`), role checks, per-IP sliding-window rate limit (`RATE_LIMIT_PER_MINUTE = 120`), CORS allow-list (`CORS_ORIGINS`), PDF/TXT upload validation (10 MB limit), and safe error handlers.
- API documentation at `/docs` (Swagger UI) and `/redoc`; diagnostics at `/api/health` and `/api/ai/status`.

**Frontend**

- React 19 + Bootstrap 5 + React Router DOM 7 + Axios + React Icons.
- Public landing and feature pages, four login flows, role-guarded dashboards, patient/doctor/department/appointment management pages, AI Chatbot page, and Documents management page.
- Central Axios client in `frontend/src/services/api.js` reads `import.meta.env.VITE_API_URL || 'http://localhost:8010'`, attaches the `mediflow_token` Bearer header, and redirects to `/login` on `401`.

**AI and RAG**

- Document ingestion (`document_loader` → `text_chunker` → `embedding_service` → `vector_store`) and retrieval (`retriever` hybrid cosine + lexical scoring → `llm_service`), with source references returned to the UI.
- Real OpenAI embeddings and chat completions when `OPENAI_API_KEY` is configured; documented **offline deterministic hash-embedding + extractive answer mode** when it is not.
- Guardrails against prompt injection and medical advice; configured OpenAI failures surface clear errors instead of masquerading as offline answers. CLI helpers: `uv run python -m app.cli check-openai` and `uv run python -m app.cli reindex-embeddings`.

**Exports and portal workflows**

- Doctor availability, scanning appointments, medical reports, emergency triage, Jitsi-style video consultation links, payments/revenue tracking, notifications, and PDF/DOCX daily, revenue, and patient report exports.

---

## 8. Verification Performed Locally

| Check | Result |
|---|---|
| Backend test suite (`uv run python -m pytest`) | **96 passed, 3 skipped** |
| Canonical frontend build (`cd frontend && npm run build`) | **PASS** (163 modules) |
| Root wrapper build (`npm run build`) | **PASS** (145 modules) |
| Live browser audit of all four portals (`5175 → 8011`) | Zero console errors, zero error alerts |
| `/api/health` | `integrity_ok: true`, 19 tables, 0 foreign-key violations |
| OpenAI real API success path | **UNVERIFIED** — local `backend/.env` has a placeholder key (status `placeholder`; `check-openai` exits 1). No key value is stored in documentation. |
| Vercel / Render deployment | **NOT PERFORMED** — external accounts not authorized; configuration files only. |

---

## 9. Known Limits

1. **No live deployment yet.** `vercel.json` and `render.yaml` are prepared on `dev/mediflow-deployment` with placeholder domains (`https://<your-vercel-project>.vercel.app` and `https://<your-render-service>.onrender.com`); fill these after your own deployment.
2. **Real OpenAI generation is unverified locally** because no valid key is configured. Offline extractive mode is the tested local behaviour.
3. **SQLite is a single-file database.** It is ideal for learning and small demos, but it is not a multi-region or high-concurrency production database; on a free Render plan without a persistent disk, data is ephemeral.
4. **Rate limiting is in-memory per process** (`_hits` dictionary in `backend/app/main.py`). It does not share state across multiple workers; a Redis-backed limiter would be needed for true multi-worker production.
5. **Stateless JWT logout.** `POST /api/auth/logout` acknowledges logout; the frontend discards the token from `localStorage`. There is no token revocation list or refresh-token rotation.
6. **Not a clinical or compliance-ready system.** No OAuth2 provider, no audit log table, no email/SMS delivery, no HL7/FHIR integration, and no real patient privacy controls beyond role checks. Do not enter real personal or medical data.
7. **Fictional operational data.** Doctor schedules, consultation links, payments, and emergency requests are demonstration records; video consultation URLs are Jitsi-style sample links, not a production telemedicine service.
8. **RAG quality depends on curated documents.** Hybrid hashing embeddings are an offline learning fallback, not a substitute for production semantic embeddings.

---

## 10. Documentation Index

- [Technology Stack](./TECHNOLOGY_STACK.md) — exact libraries, versions, and what is intentionally not used
- [Project Architecture](./PROJECT_ARCHITECTURE.md) — flow diagrams, request lifecycle, RAG pipeline, auth/RBAC, deployment topology
- [5-Minute Project Explanation](./PROJECT_EXPLANATION.md) — spoken script, demo pointer checklist, and follow-up Q&A
- Repository root `README.md` — setup commands, SQL reference, API endpoint list, and troubleshooting
