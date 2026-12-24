# MediFlow — Technology Stack

This document lists **only technologies actually present in the repository**, with the reason each one was chosen. Frontend versions come from `frontend/package.json`; root wrapper versions come from `package.json`; backend dependencies come from `backend/pyproject.toml` and resolved versions in `backend/uv.lock`.

---

## 1. Stack at a Glance

| Layer | Technologies |
|---|---|
| Frontend (canonical) | React 19, JavaScript (ES modules + JSX), Bootstrap 5, React Router DOM 7, Axios, React Icons, Vite 6 |
| Root Vite wrapper | Vite 8, `src/main.jsx` re-exporting `frontend/src/App` and `AuthContext`, `resolve.dedupe` |
| Backend | Python 3.11+, FastAPI, Pydantic v2, Uvicorn, `sqlite3` (standard library), bcrypt, PyJWT, python-dotenv, pydantic-settings, OpenAI SDK (`3.73.0` in `uv.lock`), pypdf, ReportLab, python-docx, python-multipart, httpx |
| Database | SQLite 3 — one file: `backend/data/mediflow.db` |
| AI / RAG | Custom Python pipeline + OpenAI Chat Completions and Embeddings (optional; offline fallback when unconfigured) |
| Testing | pytest (+ FastAPI TestClient via httpx) |
| Developer tooling | `uv` (Python environment and lockfile), npm (frontend), `oxlint` (root lint script) |
| Hosting targets | **Vercel** (frontend) + **Render** (FastAPI backend + SQLite persistent disk) — configuration prepared, **not deployed live** |

---

## 2. Frontend Technologies

Canonical application code lives in **`frontend/src/`** and is built by **`frontend/package.json`**.

| Technology | Declared version | Why it is used |
|---|---|---|
| **React 19** | `react`, `react-dom`: `^19.1.0` | Component-based UI, hooks, and `AuthContext` for shared authentication state across all portals. |
| **JavaScript** | ES modules, JSX (`.jsx`, `.js`) | No TypeScript compilation step; beginner-friendly and fast to iterate. |
| **Bootstrap 5** | `bootstrap: ^5.3.3` | Responsive grid, forms, tables, badges, modals, and default component styling. Custom theme rules live in `frontend/src/assets/index.css`. |
| **React Router DOM 7** | `react-router-dom: ^7.6.0` | Client-side routing for public pages, four login pages, and role-guarded dashboards; `<BrowserRouter>`, `<Routes>`, `<Route>`, `<Navigate>`. |
| **Axios** | `axios: ^1.8.4` | Central HTTP client in `frontend/src/services/api.js` with a 30 s timeout, request interceptor attaching the `mediflow_token` Bearer header, and response interceptor redirecting to `/login` on `401`. |
| **React Icons** | `react-icons: ^5.5.0` | Consistent iconography (Font Awesome / React Icons sets) across navbar, feature cards, portals, dashboards, and buttons; no emoji icons. |
| **Vite 6** | `vite: ^6.3.5`, `@vitejs/plugin-react: ^4.4.1` | Fast dev server and production bundling. `overrides.rollup` pins `npm:@rollup/wasm-node@^4.34.0` to avoid native Rollup binary issues on locked-down Windows machines. |

### Root Wrapper (`package.json` + `vite.config.js` + `src/main.jsx`)

The repository root also contains a Vite setup used for Vercel's root-directory build:

- **Vite 8** (`vite: ^8.3.6`, `@vitejs/plugin-react: ^6.1.2`) with React 19.3.1, Bootstrap 5.3.9, React Router DOM 7.18.5, Axios, React Icons, plus `oxlint` for `npm run lint`. Root `recharts` is declared but is **not imported** by `frontend/src/`.
- `src/main.jsx` imports `../frontend/src/App` and `../frontend/src/context/AuthContext`, so Vercel can build from the repo root.
- `vite.config.js` sets `resolve.dedupe: ['react', 'react-dom', 'react-router', 'react-router-dom']`. Without this, the wrapper can load a second copy of React from `frontend/node_modules` while `react-dom` comes from root `node_modules`, causing "Invalid hook call" errors.
- **`vercel.json`** overrides the automatic Vite build so Vercel always builds the canonical frontend: `installCommand: cd frontend && npm install`, `buildCommand: cd frontend && npm run build`, `outputDirectory: frontend/dist`, plus SPA rewrite `/(.*)` → `/index.html`.
- Environment: `VITE_API_URL` sets the API base URL; local fallback is `http://localhost:8010`.

---

## 3. Backend Technologies

| Technology | Declared constraint / version | Why it is used |
|---|---|---|
| **Python 3.11+** | `requires-python = ">=3.11"` | Modern type hints (`dict[str, Any]`, `X \| Y`), standard-library `sqlite3`, and FastAPI/Pydantic v2 compatibility. |
| **FastAPI** | `fastapi>=0.115.0` | ASGI web framework; automatic OpenAPI docs (`/docs`, `/redoc`), dependency injection (`Depends`), middleware, routers, and exception handlers. |
| **Pydantic v2** | `pydantic>=2.10.0` | Request/response schema validation in `app/schemas/` and settings validation in `app/core/config.py`. Invalid payloads become structured `422` responses. |
| **Uvicorn** | `uvicorn[standard]>=0.30.0` | ASGI server for local development and Render (`uv run python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`). |
| **`sqlite3` (stdlib)** | Python standard library | Zero-server relational database. Connection helper enables `PRAGMA foreign_keys = ON` and `busy_timeout`, and uses `sqlite3.Row`. |
| **bcrypt** | `bcrypt>=4.2.0` | Salted password hashing (`hash_password`, `verify_password` in `app/core/security.py`). |
| **PyJWT** | `pyjwt>=2.10.0` | Signs and verifies HS256 JWTs carrying `sub`, `role`, and role-specific ID claims; expiry defaults to 60 minutes or 14 days with Remember Me. |
| **python-dotenv** | `python-dotenv>=1.0.1` | Loads `backend/.env` from an absolute path anchored to `BACKEND_DIR` so behaviour does not depend on the current working directory. |
| **pydantic-settings** | `pydantic-settings>=2.7.0` | `Settings(BaseSettings)` with typed environment variables and computed properties (`db_file`, `cors_origins_list`, `openai_key_status`, `uses_openai`). |
| **OpenAI SDK** | `openai>=1.60.0` in `pyproject.toml`; **pinned `3.73.0` in `backend/uv.lock`** | Real embeddings (`text-embedding-3-small`) and chat completions (`gpt-4o-mini` default). `app/core/openai_client.py` caches the client and maps 401/429/timeout/network/5xx to safe `OpenAIServiceError`. |
| **pypdf** | `pypdf>=5.1.0` | Extracts plain text from uploaded PDF documents in `app/rag/document_loader.py`. TXT files are read directly. |
| **ReportLab** | `reportlab>=5.1.3` | Generates PDF report exports (daily, revenue, patient). |
| **python-docx** | `python-docx>=1.2.0` | Generates DOCX report exports. |
| **python-multipart** | `python-multipart>=0.0.20` | Required by FastAPI for `UploadFile` / multipart document and report uploads. |
| **httpx** | `httpx>=0.28.0` | HTTP client dependency used by FastAPI `TestClient` in the test suite. |
| **pytest** (dev extra) | `pytest>=8.3.0` | Backend test suite in `backend/tests/` (`uv sync --extra dev`, `uv run python -m pytest -q`). |
| **uv** | External tool | Creates the backend virtual environment and installs from `backend/uv.lock`; also used to run CLI checks (`uv run python -m app.cli check-openai`). |

---

## 4. AI and RAG: Built in Plain Python

MediFlow implements its retrieval pipeline directly in `backend/app/rag/`:

- `document_loader.py` (TXT / PDF via `pypdf`, extension and 10 MB size validation)
- `text_chunker.py` (sentence-aware chunking, 900 characters with 150-character overlap by default)
- `embedding_service.py` (OpenAI embeddings when configured; deterministic SHA-256 hashing + trigram "hashing trick" vectors in offline mode)
- `vector_store.py` (embeddings saved as JSON text in `document_chunks.embedding_json`; Python cosine similarity)
- `retriever.py` (sanitises questions, hybrid score `0.6 × cosine + 0.4 × lexical`, `RAG_THRESHOLD = 0.22`, `RAG_TOP_K = 3`)
- `llm_service.py` (guarded system prompt, medical-advice refusal, OpenAI Chat Completions or offline extractive answer)
- `rag_pipeline.py` (orchestrates retrieval → answer → source list)

There is **no vector database, no embedding extension, and no agent framework**. Everything persistent is in the single SQLite file.

### OpenAI Key Status

`app/core/config.py` classifies `OPENAI_API_KEY` as `missing | placeholder | malformed | configured` and never logs or returns the key value. `get_openai_client()` returns `None` only in unconfigured offline mode; when a key is configured but the provider fails (`401`, `429`, timeout, network, `5xx`), the API returns a clear error instead of silently faking an offline answer.

**Current local status:** `backend/.env` has a placeholder key (status `placeholder`; `check-openai` exits 1), so the **real OpenAI success path is unverified**. Offline extractive mode is the verified local behaviour.

---

## 5. Hosting Targets

| Target | Configuration file | Role | Status |
|---|---|---|---|
| **Vercel** | `vercel.json` | Builds `frontend/` with Vite 6, publishes `frontend/dist`, rewrites SPA routes to `/index.html`; requires `VITE_API_URL` pointing to the Render backend. | Prepared on `dev/mediflow-deployment`; **not deployed** |
| **Render** | `render.yaml` | Python Web Service with `rootDir: backend`, `pip install uv && uv sync --no-dev`, Uvicorn on `$PORT`, `healthCheckPath: /api/health`, environment variables, and a 1 GB persistent disk mounted at `/opt/render/project/src/backend/data` for `mediflow.db`. | Prepared on `dev/mediflow-deployment`; **not deployed** |

Placeholder domains for documentation only (**fill after deployment**):

- Frontend: `https://<your-vercel-project>.vercel.app`
- Backend: `https://<your-render-service>.onrender.com`

`CORS_ORIGINS` on Render must be updated from the placeholder in `render.yaml` to the exact Vercel origin. `SECRET_KEY` is generated by Render (`generateValue: true`), and `OPENAI_API_KEY` is a manual secret (`sync: false`) or left unset for offline mode. `.env` files are excluded from Git via `.gitignore` and are never committed.

---

## 6. Explicitly NOT Used

These technologies are **intentionally absent** from the codebase:

| Not used | Why |
|---|---|
| **PostgreSQL** | SQLite keeps setup to a single file with no database server, credentials, or migrations service. |
| **psycopg / asyncpg** | No PostgreSQL driver is needed; the backend uses the standard-library `sqlite3` module. |
| **SQLAlchemy ORM** | Queries are written directly as parameterized SQL (`?` placeholders) for transparency and learning. |
| **MongoDB** | The data is relational (patients, doctors, departments, appointments with foreign keys and unique constraints). |
| **Firebase** | No Firebase SDK, Firestore, or hosted auth is present; auth is bcrypt + JWT in FastAPI. |
| **ChromaDB** | Document chunks and embeddings are stored in SQLite tables, not in a separate vector store. |
| **Pinecone** | No external vector database service or API key is required for retrieval. |
| **pgvector** | Similarity is computed in Python via cosine similarity on JSON-stored vectors; no PostgreSQL extension is installed. |

---

## 7. Reproducibility Notes

- Backend dependencies are locked in **`backend/uv.lock`** (OpenAI SDK resolved to `3.73.0`).
- Frontend dependencies are locked in **`frontend/package-lock.json`** and **root `package-lock.json`**.
- Local builds verified: `cd frontend && npm run build` (163 modules) and root `npm run build` (145 modules) — both PASS.
- Local backend verification: `96 passed, 3 skipped`.
