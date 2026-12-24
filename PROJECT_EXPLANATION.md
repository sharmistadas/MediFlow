# MediFlow — 5-Minute Project Explanation

A polished spoken walkthrough for interviews, viva voce, or project demonstrations. Read the **Script** column aloud (~145 words/minute, total **5:00**), use the **Point at** column to drive the live demo, and keep the **Follow-Up Questions** section open for the discussion afterwards.

> Keep this disclaimer ready for the first 30 seconds: MediFlow is an **independent educational demo**, **not affiliated with Apollo Hospitals**, and **all patients, doctors, appointments, and chat records are fictional**. Never present it as a clinical or production hospital system.

---

## 1. Section Timings at a Glance

| Time | Section | Focus |
|---|---|---|
| 0:00 – 0:30 | Introduction and disclaimer | What MediFlow is; ethical boundaries |
| 0:30 – 1:15 | Problem and objectives | Why it exists; what it teaches |
| 1:15 – 2:00 | Architecture | React → FastAPI → SQLite → OpenAI |
| 2:00 – 2:45 | Portals and security | Four roles, JWT, RBAC, rate limit |
| 2:45 – 3:45 | RAG chatbot live demo | Document → chunk → embed → retrieve → answer + sources |
| 3:45 – 4:30 | Database, testing, deployment | 19 tables, verification, Vercel + Render plan |
| 4:30 – 5:00 | Limitations and closing | Honest scope and takeaway |

---

## 2. Spoken Script with Demo Cues

### 0:00 – 0:30 · Introduction and Disclaimer

**Script**

> "Hi, I'm presenting **MediFlow** — a full-stack hospital management and patient enquiry demo built with React 19, Bootstrap 5, FastAPI, SQLite, and an optional OpenAI-powered RAG chatbot. Before anything else: this is an **independent educational project**, not an official Apollo Hospitals application and not affiliated with Apollo Hospitals. Hospital address and specialty names are public reference information only; **every patient, doctor, appointment, and chat record is fictional demo data**. The assistant never diagnoses or prescribes."

**Point at** — `/` landing page footer disclaimer, then click **Explore Features** → `/explore-features`.

---

### 0:30 – 1:15 · Problem and Objectives

**Script**

> "Hospital software touches many workflows at once: registration, doctors and departments, appointments, scans, reports, billing, emergency requests, and patient questions. For a learning project, the challenge is to show all of that without hiding the fundamentals behind heavy infrastructure. My objectives were five: build a clean React-to-FastAPI-to-SQLite-to-OpenAI stack; practise real relational design with keys, constraints, views, and transactions; understand **RAG without a separate vector database**; implement JWT authentication, bcrypt hashing, validation, RBAC, and rate limiting; and back the result with automated tests and deployment config."

**Point at** — `/explore-features` feature cards (10 cards with **Learn More** modals) and the "Choose Your Login Portal" section.

---

### 1:15 – 2:00 · Architecture

**Script**

> "The frontend is a React 19 SPA in `frontend/src`, routed with React Router 7 and styled with Bootstrap 5. A single Axios client attaches the stored JWT as a Bearer token and redirects to `/login` on a 401. The backend is FastAPI in `backend/app/main.py`, split into 12 API routers, a service layer, Pydantic v2 schemas, core security and config helpers, and a RAG package. All persistent data — including document chunks and their embeddings as JSON — lives in **one SQLite file**, `backend/data/mediflow.db`, with 19 tables and 2 views. Startup automatically creates the schema and seeds idempotent demo data through the FastAPI lifespan."

**Point at** — architecture diagram in [PROJECT_ARCHITECTURE.md](./PROJECT_ARCHITECTURE.md) or `/docs` Swagger router list; briefly show `/api/health` with `integrity_ok: true`.

---

### 2:00 – 2:45 · Portals and Security

**Script**

> "There are four role-based login portals. The Explore Features page links to the **Admin**, **Doctor**, and **Employee** portals, and the original **Patient** portal is preserved at `/login`. The Employee portal maps to the backend `staff` role, and `/employee/*` routes alias `/staff/*`. Passwords are bcrypt-hashed; login returns a 60-minute HS256 JWT, extended to 14 days with Remember Me. Frontend route guards hide the wrong dashboard, but real enforcement is server-side: each portal checks its own account table — wrong-portal credentials get a 401 — and protected endpoints return 403 for the wrong role. A per-IP sliding-window limiter allows 120 requests per minute, and CORS is registered outermost so even 429 responses carry CORS headers."

**Point at** — `/login/admin`, successful login → `/dashboard` (admin stats), then sign out and show `/login/employee` or `/login/doctor` distinct dashboard.

---

### 2:45 – 3:45 · RAG Chatbot Live Demo

**Script**

> "The most interesting part is the patient enquiry chatbot, and I'll demonstrate it live. Admin uploads a PDF or TXT document — up to 10 MB — and `document_loader` extracts text with `pypdf` for PDFs. `text_chunker` splits it into sentence-aware chunks of about 900 characters with 150-character overlap. `embedding_service` creates vectors — OpenAI embeddings when a valid key is configured, or a deterministic hashing fallback offline — and `vector_store` saves each vector as JSON text in `document_chunks` inside a `BEGIN IMMEDIATE` transaction.
>
> Now when I ask, 'Where is the hospital located?', `retriever` sanitises the question, embeds it, fetches only ready chunks from SQL, and computes a hybrid score: **0.6 cosine similarity plus 0.4 lexical overlap**, keeping the top three above a 0.22 threshold. `llm_service` sends those chunks as untrusted context with a strict system prompt to the OpenAI chat model — or gives a deterministic extractive answer offline — and returns the answer **with source references** saved to `chat_messages`. If I ask, 'Can you diagnose my chest pain?', guardrails refuse before any model call: 'I cannot provide medical advice. Please contact a qualified clinician.' If a configured OpenAI key fails, the API returns a clear error rather than faking an offline answer."

**Point at** — `/documents` (document list and status), then `/chatbot` (ask a location/departments question, show source chips, then ask the chest-pain refusal question).

---

### 3:45 – 4:30 · Database, Testing, Deployment

**Script**

> "The database uses parameterized `?` queries throughout, foreign keys enabled, unique constraints on patient phone and email and on `appointments(doctor_id, date, time)`, and `BEGIN IMMEDIATE` transactions so two staff members cannot book the same slot. The seeded demo contains 30 fictional patients, 15 fictional doctors, 14 departments, 50 appointments, and five knowledge documents. Locally, the backend suite passes **96 tests with 3 skipped**, both the frontend and root Vite builds pass, the four portals passed a live browser audit with zero console errors, and `/api/health` reports 19 tables with zero foreign-key violations. For hosting, `vercel.json` builds the frontend for Vercel and `render.yaml` describes a Render web service with a persistent disk for SQLite — **that live deployment has not been done yet**; the domains in the docs are placeholders to fill after deployment."

**Point at** — `/dashboard` status breakdown, `/api/health` JSON, and the `vercel.json` / `render.yaml` files.

---

### 4:30 – 5:00 · Limitations and Closing

**Script**

> "To be transparent about scope: real OpenAI generation is currently **unverified** because the local `backend/.env` holds a placeholder key, so the tested AI path is offline extractive mode. SQLite is deliberately simple rather than multi-region, the rate limiter is in-memory per process, and there is no OAuth, audit log, or clinical compliance. That's intentional for an educational project. MediFlow shows how authentication, relational SQL, document-grounded RAG, tests, and deployment planning fit together in one readable codebase. Thank you — I'm happy to walk through any part of it."

**Point at** — `/api/ai/status` (safe `key_status: placeholder` guidance, no secret value) and close on the architecture diagram.

---

## 3. What to Point at During the Demo

Prepare the local stack first: backend on port `8010` (`uv run python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8010`) and frontend on port `5173` (`npm run dev`). Set `VITE_API_URL=http://localhost:8010` in `frontend/.env` if needed.

| Step | Screen / Route | What to show | Credentials or action |
|---|---|---|---|
| 1 | `/` | Landing page, navbar, disclaimer in footer | Scroll to footer |
| 2 | `/explore-features` | 10 feature cards, Learn More modal, three portal cards | Click a feature card |
| 3 | `/login/admin` → `/dashboard` | Role login with Remember Me; admin counts and status breakdown | `ADM-0001` / `admin123` |
| 4 | `/patients`, `/appointments` | Search/filter, appointment booking, duplicate-slot protection | Browse or show `/appointments/new` |
| 5 | `/documents` | Seeded knowledge documents, status `ready`, re-index button | Admin only |
| 6 | `/chatbot` | Suggested question → answer + source chips; guardrail refusal | Ask "Where is the hospital located?" and "Can you diagnose my chest pain?" |
| 7 | `/login/doctor` → `/doctor` | Doctor workspace: patients, schedule, reports, consultations | `DOC-0001` / `doctor123` |
| 8 | `/login/employee` → `/employee` | Employee (staff) workspace: records, scans, emergencies, reports | `EMP-0001` / `staff123` |
| 9 | `/login` → `/patient` | Patient portal: appointments, scans, consultations, emergency | `PAT-0001` / `patient123` |
| 10 | `/docs` and `/api/health` | Swagger UI; 19 tables, 0 FK violations, `integrity_ok: true`, `openai_key_status` | Public endpoints |
| 11 | `/api/ai/status` | Safe OpenAI key status and guidance, no key value | Public endpoint |

**Demo safety:** never display `.env` contents or paste an API key on screen. Demo credentials are fictional and documented only in [PROJECT_OVERVIEW.md](./PROJECT_OVERVIEW.md).

---

## 4. Likely Follow-Up Questions and Crisp Answers

**Q1. Is this affiliated with Apollo Hospitals or does it use real patient data?**
No. It is an independent educational demo, explicitly not affiliated with Apollo Hospitals. Address and specialty names are public reference information. All 30 patients, 15 doctors, 50 appointments, chats, scans, payments, and reports are fictional seed data; doctors carry `is_demo = 1`.

**Q2. Why SQLite instead of PostgreSQL?**
SQLite is built into Python's standard library (`sqlite3`), so there is no server, credential set, or extension to configure. It supports foreign keys, `UNIQUE`/`CHECK` constraints, indexes, views, and `BEGIN IMMEDIATE` transactions — everything this demo needs — in one portable file that is easy to inspect and back up.

**Q3. How do you do RAG without ChromaDB, Pinecone, or pgvector?**
Each chunk's embedding is stored as JSON text in `document_chunks.embedding_json`. `vector_store.fetch_ready_chunks()` loads ready chunks from SQL, Python computes cosine similarity, `retriever` blends it with a lexical score (`0.6` cosine + `0.4` lexical), filters by threshold `0.22`, and takes the top `3` chunks. No separate vector database or vector extension is needed.

**Q4. What happens if the OpenAI API key is missing or invalid?**
`config.py` classifies the key as `missing`, `placeholder`, `malformed`, or `configured` without ever printing it. When unconfigured, the app runs documented offline mode: hashing embeddings and deterministic extractive answers. When a key *is* configured and the provider fails (401, 429, timeout, network, 5xx), `openai_client.py` maps it to a safe `OpenAIServiceError` (429/502/503/504) — it never fakes an offline success.

**Q5. Has the real OpenAI path been verified?**
No. The local `backend/.env` currently contains a placeholder key, so `uv run python -m app.cli check-openai` exits with status 1 and the real OpenAI success path remains **unverified**. With a real key, you would run `check-openai` and `reindex-embeddings`. The offline extractive path is the locally verified behaviour.

**Q6. How is authentication secured?**
bcrypt salted password hashes, HS256 JWTs signed with `SECRET_KEY` (60-minute expiry, 14 days with Remember Me), role claims in the token, frontend route guards plus server-side `get_current_admin` / `require_roles` / `require_superadmin` dependencies, per-IP rate limiting (120 req/min), CORS allow-list, and generic error responses. Wrong-portal login returns 401; cross-role API access returns 403.

**Q7. Why are there two Vite configurations in the repo?**
`frontend/src/` is the canonical app built with Vite 6. The root `src/main.jsx` wrapper imports `../frontend/src/App` and `AuthContext` so Vercel can build from the repository root, using Vite 8. `vite.config.js` sets `resolve.dedupe` to prevent loading two copies of React, and `vercel.json` explicitly builds `frontend/` and serves `frontend/dist`.

**Q8. Is the app deployed online?**
Not yet. `vercel.json` and `render.yaml` are prepared on `dev/mediflow-deployment` with placeholder URLs — `https://<your-vercel-project>.vercel.app` and `https://<your-render-service>.onrender.com` (**fill after deployment**) — but no external accounts have been authorized, so no live URLs exist.

**Q9. How would deployment work?**
Vercel builds `frontend/` with `VITE_API_URL` set to the Render backend. Render runs `uv sync --no-dev` and `uv run python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT` with a persistent disk mounted at `/opt/render/project/src/backend/data` for `mediflow.db`, `CORS_ORIGINS` set to the exact Vercel origin, and `SECRET_KEY` generated by Render. FastAPI lifespan initializes and seeds SQLite on startup; `/api/health` is the health check path.

**Q10. What tests and builds have passed?**
Locally: backend `pytest` — **96 passed, 3 skipped**; `cd frontend && npm run build` — PASS (163 modules); root `npm run build` — PASS (145 modules); live browser audit of all four portals — zero console errors and zero error alerts; `/api/health` — `integrity_ok: true`, 19 tables, 0 FK violations. No live deployment or real OpenAI success test is claimed.

**Q11. How are duplicate appointments prevented?**
A `UNIQUE (doctor_id, appointment_date, appointment_time)` constraint in SQLite plus `BEGIN IMMEDIATE` transactions for booking and status updates. Even concurrent requests cannot reserve the same doctor and time slot twice.

**Q12. What stops the chatbot from giving medical advice?**
A keyword guardrail refuses diagnosis, prescription, treatment, medication, symptom, and chest-pain questions before a model call, and the system prompt restricts answers strictly to supplied context, forbids invented doctors/fees/schedules, treats context and questions as untrusted data, and requires an explicit "I do not have that information" response when context is missing. Answers also show their source chunk references.

**Q13. What are the main limitations?**
No live deployment, no verified real OpenAI success path, single-file SQLite (not multi-region or high concurrency), in-memory per-process rate limiting, stateless JWT logout without revocation or refresh tokens, no OAuth2, no audit log, no email/SMS, and no clinical compliance. It is a teaching demo, not production healthcare software.

**Q14. How do I add new knowledge to the chatbot?**
Log in as admin, open `/documents`, upload a `.txt` or `.pdf` (max 10 MB), and the pipeline extracts text, chunks it, embeds it, and stores the chunks with status `ready`. Use **re-index** to re-chunk/re-embed, or delete a document to cascade-delete its chunks. After changing embedding providers, run `uv run python -m app.cli reindex-embeddings`.

**Q15. What would you improve next?**
Redis-backed rate limiting and a production database for multi-worker scaling, refresh tokens and an audit log table, verified real OpenAI evaluation with curated documents, OAuth2, calendar-based appointment scheduling, email/SMS notifications, and proper clinical review before any real-world use.

---

## 5. Related Documentation

- [PROJECT_OVERVIEW.md](./PROJECT_OVERVIEW.md) — scope, roles, demo credentials, disclaimer, limits
- [TECHNOLOGY_STACK.md](./TECHNOLOGY_STACK.md) — exact libraries, versions, and excluded technologies
- [PROJECT_ARCHITECTURE.md](./PROJECT_ARCHITECTURE.md) — diagrams, request lifecycle, RAG, RBAC, deployment topology
