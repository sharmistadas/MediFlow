# MediFlow — Database Documentation

> **Educational disclaimer:** All patient, doctor, appointment, scan, report, payment, and chat records in this database are **fictional synthetic seed data** for learning and testing. No real patient health information (PHI) is stored.

MediFlow stores all persistent data in a **single SQLite database file**: `backend/data/mediflow.db`. The schema is applied idempotently at FastAPI startup from `database/database.sql` and `database/migrations_additive.sql`, then seeded from `database/seed_data.sql` and `backend/app/database/connection.py`. Verified locally: **19 tables, 19 indexes, 2 views, `PRAGMA integrity_check = ok`, 0 foreign-key violations**.

---

## 1. Physical Storage and Connection Management

Defined in `backend/app/core/config.py` and `backend/app/database/connection.py`:

| Setting | Default | Resolved path / meaning |
|---|---|---|
| `DB_PATH` | `data/mediflow.db` | `settings.db_file = (BACKEND_DIR / DB_PATH).resolve()` → `D:\MediFlow\backend\data\mediflow.db` |
| `SQL_DIR` | `../database` | `settings.sql_dir` → `D:\MediFlow\database` (contains `database.sql`, `migrations_additive.sql`, `seed_data.sql`) |
| `DOCS_DIR` | `../documents` | Seeded knowledge `.txt` reference files |
| `UPLOAD_DIR` | `uploads` | Uploaded RAG documents and report attachments under `backend/uploads/` |

SQLite has no `CREATE DATABASE`: the database *is* the file, created automatically by `sqlite3.connect`.

`get_connection()` opens `sqlite3.connect(settings.db_file, timeout=15, check_same_thread=False)` with:

- `PRAGMA foreign_keys = ON` — enforced on every connection (SQLite defaults this to OFF).
- `PRAGMA busy_timeout = 15000` — waits up to 15 s when another writer holds a lock.
- `conn.row_factory = sqlite3.Row` — dict-like rows.
- Context manager commits on success and rolls back on exception.

`get_db()` wraps `get_connection()` as the FastAPI dependency used by all routers.

**Initialization lifecycle** (`lifespan` in `backend/app/main.py`):
1. `settings.upload_dir.mkdir(parents=True, exist_ok=True)` and `settings.db_file.parent.mkdir(...)`.
2. `init_db()` → executes `database.sql`, then `migrations_additive.sql` (if present), then `_ensure_doctor_email_column(conn)`.
3. `seed_db()` → runs `seed_data.sql` when `patients` count is 0 (or `force=True`), fixes any `REPLACE` password-hash placeholder, then `_seed_role_accounts(conn)` idempotently, then `_ensure_doctor_email_column(conn)` again.
4. `bootstrap_embeddings()` → fills missing embeddings for seeded chunks (wrapped in `try/except` so startup never breaks).

All application SQL uses `?` parameter binding. Appointment booking and updates use `BEGIN IMMEDIATE` to serialize writers around the slot-conflict check.

---

## 2. Table Overview (19 Tables by Domain)

| Domain | Tables | Count |
|---|---|---|
| **Administration & reference** | `admins`, `departments`, `doctors` | 3 |
| **Core clinical & CRUD** | `patients`, `appointments` | 2 |
| **RAG knowledge & chat** | `documents`, `document_chunks`, `chat_sessions`, `chat_messages` | 4 |
| **Portal identity & schedules** | `staff`, `patient_accounts`, `doctor_accounts`, `doctor_availability` | 4 |
| **Clinical workflow** | `scanning_appointments`, `medical_reports`, `video_consultations`, `emergency_requests` | 4 |
| **Billing & communications** | `payments`, `notifications` | 2 |

Common column convention: `*_id INTEGER PRIMARY KEY AUTOINCREMENT`; timestamps `TEXT NOT NULL DEFAULT (datetime('now'))` (UTC `YYYY-MM-DD HH:MM:SS`), except `registration_date TEXT NOT NULL DEFAULT (date('now'))` and nullable `payments.paid_at TEXT`. Boolean-like flags are `INTEGER NOT NULL DEFAULT 1 CHECK (... IN (0, 1))`.

### 2.1 Administration & Reference

#### `admins` — administrator accounts (`database.sql`)
| Column | Type / Constraints |
|---|---|
| `admin_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `username` | `TEXT NOT NULL UNIQUE` |
| `full_name` | `TEXT NOT NULL` |
| `email` | `TEXT NOT NULL UNIQUE` |
| `password_hash` | `TEXT NOT NULL` (bcrypt) |
| `role` | `TEXT NOT NULL DEFAULT 'admin' CHECK (role IN ('admin', 'superadmin'))` |
| `is_active` | `INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))` |
| `created_at`, `updated_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

#### `departments` — hospital specialties (`database.sql`)
| Column | Type / Constraints |
|---|---|
| `department_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `name` | `TEXT NOT NULL UNIQUE` |
| `description` | `TEXT NOT NULL DEFAULT ''` |
| `created_at`, `updated_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

#### `doctors` — public reference / clearly labelled demo doctors (`database.sql` + additive column)
| Column | Type / Constraints |
|---|---|
| `doctor_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `full_name` | `TEXT NOT NULL` |
| `department_id` | `INTEGER NOT NULL` → `departments(department_id)` **ON DELETE RESTRICT** |
| `qualification` | `TEXT NOT NULL DEFAULT ''` |
| `experience_years` | `INTEGER NOT NULL DEFAULT 0 CHECK (experience_years >= 0)` |
| `contact` | `TEXT NOT NULL DEFAULT ''` |
| `availability_status` | `TEXT NOT NULL DEFAULT 'available' CHECK (availability_status IN ('available', 'busy', 'unavailable'))` |
| `is_demo` | `INTEGER NOT NULL DEFAULT 1 CHECK (is_demo IN (0, 1))` |
| `source_reference` | `TEXT NOT NULL DEFAULT ''` |
| `email` | `TEXT NOT NULL DEFAULT ''` — **additive migration** in `_ensure_doctor_email_column`, backfilled to `doctor<id>@mediflow.local` for ID-or-email login |
| `created_at`, `updated_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

### 2.2 Core Clinical & CRUD

#### `patients` — all rows are fictional demo data (`database.sql`)
| Column | Type / Constraints |
|---|---|
| `patient_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `full_name` | `TEXT NOT NULL` |
| `age` | `INTEGER NOT NULL CHECK (age BETWEEN 0 AND 120)` |
| `gender` | `TEXT NOT NULL CHECK (gender IN ('Male', 'Female', 'Other'))` |
| `phone` | `TEXT NOT NULL UNIQUE` |
| `email` | `TEXT NOT NULL UNIQUE` (service generates `patient.<digits>@mediflow.local` when blank) |
| `address` | `TEXT NOT NULL DEFAULT ''` |
| `city` | `TEXT NOT NULL DEFAULT 'Bhubaneswar'` |
| `registration_date` | `TEXT NOT NULL DEFAULT (date('now'))` |
| `created_at`, `updated_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

#### `appointments` — appointment slots (`database.sql`)
| Column | Type / Constraints |
|---|---|
| `appointment_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `patient_id` | `INTEGER NOT NULL` → `patients(patient_id)` **ON DELETE CASCADE** |
| `doctor_id` | `INTEGER NOT NULL` → `doctors(doctor_id)` **ON DELETE RESTRICT** |
| `department_id` | `INTEGER NOT NULL` → `departments(department_id)` **ON DELETE RESTRICT** |
| `appointment_date` | `TEXT NOT NULL` (`YYYY-MM-DD`) |
| `appointment_time` | `TEXT NOT NULL` (`HH:MM`) |
| `reason` | `TEXT NOT NULL DEFAULT ''` |
| `status` | `TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'confirmed', 'completed', 'cancelled'))` |
| `created_at`, `updated_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |
| **Composite UNIQUE** | `UNIQUE (doctor_id, appointment_date, appointment_time)` — prevents double booking; application also checks `status IN ('pending', 'confirmed')` conflicts inside `BEGIN IMMEDIATE` |

### 2.3 RAG Knowledge & Chat

#### `documents` — uploaded hospital knowledge files (`database.sql`)
| Column | Type / Constraints |
|---|---|
| `document_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `title` | `TEXT NOT NULL` |
| `original_filename` | `TEXT NOT NULL` |
| `stored_filename` | `TEXT NOT NULL UNIQUE` |
| `file_path` | `TEXT NOT NULL` |
| `file_type` | `TEXT NOT NULL CHECK (file_type IN ('pdf', 'txt'))` |
| `file_size_bytes` | `INTEGER NOT NULL DEFAULT 0 CHECK (file_size_bytes >= 0)` |
| `description` | `TEXT NOT NULL DEFAULT ''` |
| `processing_status` | `TEXT NOT NULL DEFAULT 'uploaded' CHECK (processing_status IN ('uploaded', 'processing', 'ready', 'failed'))` |
| `error_message` | `TEXT NOT NULL DEFAULT ''` |
| `uploaded_by` | `INTEGER` → `admins(admin_id)` **ON DELETE SET NULL** |
| `chunk_count` | `INTEGER NOT NULL DEFAULT 0` |
| `created_at`, `updated_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

#### `document_chunks` — RAG chunks with embeddings in SQL (`database.sql`)
| Column | Type / Constraints |
|---|---|
| `chunk_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `document_id` | `INTEGER NOT NULL` → `documents(document_id)` **ON DELETE CASCADE** |
| `chunk_index` | `INTEGER NOT NULL` |
| `content` | `TEXT NOT NULL` |
| `embedding_json` | `TEXT NOT NULL DEFAULT '[]'` — JSON float array; cosine similarity is computed in Python, no vector DB |
| `token_count` | `INTEGER NOT NULL DEFAULT 0` |
| `source_reference` | `TEXT NOT NULL DEFAULT ''` |
| `created_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |
| **Composite UNIQUE** | `UNIQUE (document_id, chunk_index)` |

#### `chat_sessions` — one conversation (`database.sql`)
| Column | Type / Constraints |
|---|---|
| `session_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `session_key` | `TEXT NOT NULL UNIQUE` |
| `visitor_label` | `TEXT NOT NULL DEFAULT 'Patient visitor'` |
| `created_at`, `updated_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

#### `chat_messages` — user and assistant turns (`database.sql`)
| Column | Type / Constraints |
|---|---|
| `message_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `session_id` | `INTEGER NOT NULL` → `chat_sessions(session_id)` **ON DELETE CASCADE** |
| `role` | `TEXT NOT NULL CHECK (role IN ('user', 'assistant'))` |
| `content` | `TEXT NOT NULL` |
| `sources_json` | `TEXT NOT NULL DEFAULT '[]'` |
| `created_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

### 2.4 Portal Identity & Schedules (`migrations_additive.sql`)

#### `staff` — employee portal accounts
| Column | Type / Constraints |
|---|---|
| `staff_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `username` | `TEXT NOT NULL UNIQUE` |
| `full_name` | `TEXT NOT NULL` |
| `email`, `phone` | `TEXT NOT NULL DEFAULT ''` |
| `password_hash` | `TEXT NOT NULL` (bcrypt) |
| `role` | `TEXT NOT NULL DEFAULT 'staff' CHECK (role IN ('staff', 'receptionist'))` |
| `is_active` | `INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))` |
| `created_at`, `updated_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

#### `patient_accounts` — patient portal login
| Column | Type / Constraints |
|---|---|
| `account_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `patient_id` | `INTEGER NOT NULL UNIQUE` → `patients(patient_id)` **ON DELETE CASCADE** |
| `patient_code` | `TEXT NOT NULL UNIQUE` (`PAT-0001` …) |
| `password_hash` | `TEXT NOT NULL` |
| `is_active` | `INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))` |
| `created_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

#### `doctor_accounts` — doctor portal login
| Column | Type / Constraints |
|---|---|
| `account_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `doctor_id` | `INTEGER NOT NULL UNIQUE` → `doctors(doctor_id)` **ON DELETE CASCADE** |
| `username` | `TEXT NOT NULL UNIQUE` (`doctor1` …) |
| `password_hash` | `TEXT NOT NULL` |
| `is_active` | `INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))` |
| `created_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

#### `doctor_availability` — weekly OPD slots
| Column | Type / Constraints |
|---|---|
| `availability_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `doctor_id` | `INTEGER NOT NULL` → `doctors(doctor_id)` **ON DELETE CASCADE** |
| `day_of_week`, `start_time`, `end_time` | `TEXT NOT NULL` |
| `slot_minutes` | `INTEGER NOT NULL DEFAULT 30` |
| `is_available` | `INTEGER NOT NULL DEFAULT 1 CHECK (is_available IN (0, 1))` |
| `note` | `TEXT NOT NULL DEFAULT ''` |
| `created_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

### 2.5 Clinical Workflow

#### `scanning_appointments` — radiology / lab bookings
| Column | Type / Constraints |
|---|---|
| `scan_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `patient_id` | `INTEGER NOT NULL` → `patients(patient_id)` **ON DELETE CASCADE** |
| `doctor_id` | `INTEGER` → `doctors(doctor_id)` **ON DELETE SET NULL** |
| `department_id` | `INTEGER` → `departments(department_id)` **ON DELETE SET NULL** |
| `scan_type`, `scan_date`, `scan_time` | `TEXT NOT NULL` |
| `status` | `TEXT NOT NULL DEFAULT 'Scheduled' CHECK (status IN ('Scheduled','Waiting','In Progress','Completed','Report Pending','Report Ready','Cancelled'))` |
| `notes` | `TEXT NOT NULL DEFAULT ''` |
| `created_at`, `updated_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

#### `medical_reports` — report metadata and file attachment path
| Column | Type / Constraints |
|---|---|
| `report_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `patient_id` | `INTEGER NOT NULL` → `patients(patient_id)` **ON DELETE CASCADE** |
| `doctor_id` | `INTEGER` → `doctors(doctor_id)` **ON DELETE SET NULL** |
| `scan_id` | `INTEGER` → `scanning_appointments(scan_id)` **ON DELETE SET NULL** |
| `title` | `TEXT NOT NULL` |
| `report_type` | `TEXT NOT NULL DEFAULT 'General'` |
| `file_name`, `file_path` | `TEXT NOT NULL DEFAULT ''` (uploaded to `backend/uploads/reports/`) |
| `status` | `TEXT NOT NULL DEFAULT 'Pending' CHECK (status IN ('Pending','Completed','Report Ready'))` |
| `notes` | `TEXT NOT NULL DEFAULT ''` |
| `created_by_role` | `TEXT NOT NULL DEFAULT 'staff'` |
| `created_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

#### `video_consultations` — Jitsi-style consultation records
| Column | Type / Constraints |
|---|---|
| `consultation_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `patient_id` | `INTEGER NOT NULL` → `patients(patient_id)` **ON DELETE CASCADE** |
| `doctor_id` | `INTEGER NOT NULL` → `doctors(doctor_id)` **ON DELETE CASCADE** |
| `appointment_id` | `INTEGER` → `appointments(appointment_id)` **ON DELETE SET NULL** |
| `scheduled_at`, `room_name`, `join_url` | `TEXT NOT NULL` |
| `status` | `TEXT NOT NULL DEFAULT 'Scheduled' CHECK (status IN ('Scheduled','Live','Completed','Cancelled'))` |
| `notes` | `TEXT NOT NULL DEFAULT ''` |
| `created_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

#### `emergency_requests` — emergency triage queue
| Column | Type / Constraints |
|---|---|
| `emergency_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `patient_id` | `INTEGER` → `patients(patient_id)` **ON DELETE SET NULL** |
| `requested_by_role` | `TEXT NOT NULL DEFAULT 'patient'` |
| `name`, `phone`, `details` | `TEXT NOT NULL DEFAULT ''` |
| `status` | `TEXT NOT NULL DEFAULT 'Requested' CHECK (status IN ('Requested','Assigned','In Progress','Resolved','Cancelled'))` |
| `assigned_doctor_id` | `INTEGER` → `doctors(doctor_id)` **ON DELETE SET NULL** |
| `created_at`, `updated_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

### 2.6 Billing & Communications

#### `payments` — billing and revenue ledger
| Column | Type / Constraints |
|---|---|
| `payment_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `patient_id` | `INTEGER NOT NULL` → `patients(patient_id)` **ON DELETE CASCADE** |
| `appointment_id` | `INTEGER` → `appointments(appointment_id)` **ON DELETE SET NULL** |
| `scan_id` | `INTEGER` → `scanning_appointments(scan_id)` **ON DELETE SET NULL** |
| `category` | `TEXT NOT NULL CHECK (category IN ('Registration','Booking','Consultation','Scanning','Other'))` |
| `amount` | `REAL NOT NULL DEFAULT 0` |
| `status` | `TEXT NOT NULL DEFAULT 'Pending' CHECK (status IN ('Pending','Completed','Cancelled','Refunded'))` |
| `payment_method` | `TEXT NOT NULL DEFAULT 'Cash'` |
| `notes` | `TEXT NOT NULL DEFAULT ''` |
| `paid_at` | `TEXT` (nullable; populated automatically for `Completed` payments) |
| `created_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

Only `status = 'Completed'` payments are counted as collected revenue in `/api/dashboard/stats`, `/api/portal/admin/stats`, and PDF/DOCX revenue exports.

#### `notifications` — role-targeted inbox
| Column | Type / Constraints |
|---|---|
| `notification_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| `recipient_role` | `TEXT NOT NULL` (e.g. `admin`, `staff`, `doctor`, `patient`, `all`) |
| `recipient_id` | `INTEGER` (nullable; polymorphic role ID, **no foreign key**) |
| `title`, `message` | `TEXT NOT NULL` |
| `type` | `TEXT NOT NULL DEFAULT 'info'` (e.g. `info`, `reminder`, `alert`) |
| `is_read` | `INTEGER NOT NULL DEFAULT 0 CHECK (is_read IN (0, 1))` |
| `created_at` | `TEXT NOT NULL DEFAULT (datetime('now'))` |

---

## 3. Foreign-Key Delete Rules Summary

| Child table.column | Parent | `ON DELETE` | Effect |
|---|---|---|---|
| `doctors.department_id` | `departments` | `RESTRICT` | Cannot delete a department with doctors |
| `appointments.patient_id` | `patients` | `CASCADE` | Deleting a patient removes their appointments |
| `appointments.doctor_id` | `doctors` | `RESTRICT` | Service returns `409` if doctor has appointments |
| `appointments.department_id` | `departments` | `RESTRICT` | Appointment keeps its department |
| `documents.uploaded_by` | `admins` | `SET NULL` | Document survives admin deletion |
| `document_chunks.document_id` | `documents` | `CASCADE` | Deleting a document removes its chunks |
| `chat_messages.session_id` | `chat_sessions` | `CASCADE` | Deleting a session removes its messages |
| `patient_accounts.patient_id` | `patients` | `CASCADE` | Account removed with patient |
| `doctor_accounts.doctor_id` | `doctors` | `CASCADE` | Account removed with doctor |
| `doctor_availability.doctor_id` | `doctors` | `CASCADE` | Slots removed with doctor |
| `scanning_appointments.patient_id` | `patients` | `CASCADE` | Scans removed with patient |
| `scanning_appointments.doctor_id` | `doctors` | `SET NULL` | Scan retains historical record |
| `scanning_appointments.department_id` | `departments` | `SET NULL` | Scan retains historical record |
| `medical_reports.patient_id` | `patients` | `CASCADE` | Reports removed with patient |
| `medical_reports.doctor_id` | `doctors` | `SET NULL` | Report metadata retained |
| `medical_reports.scan_id` | `scanning_appointments` | `SET NULL` | Report retained if scan deleted |
| `payments.patient_id` | `patients` | `CASCADE` | Ledger entries removed with patient |
| `payments.appointment_id` | `appointments` | `SET NULL` | Payment retained if appointment deleted |
| `payments.scan_id` | `scanning_appointments` | `SET NULL` | Payment retained if scan deleted |
| `emergency_requests.patient_id` | `patients` | `SET NULL` | Anonymous emergency case retained |
| `emergency_requests.assigned_doctor_id` | `doctors` | `SET NULL` | Case retained if doctor deleted |
| `video_consultations.patient_id` | `patients` | `CASCADE` | Consultation removed with patient |
| `video_consultations.doctor_id` | `doctors` | `CASCADE` | Consultation removed with doctor |
| `video_consultations.appointment_id` | `appointments` | `SET NULL` | Consultation retained if appointment deleted |

`staff` and `notifications` have no foreign keys.

---

## 4. Indexes (19) and Views (2)

### 4.1 Indexes from `database/database.sql` (11)

| Index | Table / Columns |
|---|---|
| `idx_patients_name` | `patients(full_name)` |
| `idx_patients_city` | `patients(city)` |
| `idx_doctors_dept` | `doctors(department_id)` |
| `idx_doctors_name` | `doctors(full_name)` |
| `idx_appointments_date` | `appointments(appointment_date)` |
| `idx_appointments_status` | `appointments(status)` |
| `idx_appointments_patient` | `appointments(patient_id)` |
| `idx_appointments_doctor` | `appointments(doctor_id)` |
| `idx_chunks_document` | `document_chunks(document_id)` |
| `idx_documents_status` | `documents(processing_status)` |
| `idx_messages_session` | `chat_messages(session_id)` |

### 4.2 Indexes from `database/migrations_additive.sql` (8)

| Index | Table / Columns |
|---|---|
| `idx_patient_accounts_code` | `patient_accounts(patient_code)` |
| `idx_doctor_accounts_username` | `doctor_accounts(username)` |
| `idx_scans_patient` | `scanning_appointments(patient_id)` |
| `idx_reports_patient` | `medical_reports(patient_id)` |
| `idx_payments_patient` | `payments(patient_id)` |
| `idx_payments_status` | `payments(status)` |
| `idx_emergency_status` | `emergency_requests(status)` |
| `idx_notifications_recipient` | `notifications(recipient_role, recipient_id)` |

Primary keys and `UNIQUE` columns are additionally backed by SQLite automatic indexes.

### 4.3 Views

| View | Definition / Purpose |
|---|---|
| `v_appointment_details` | `appointments a` JOIN `patients p`, `doctors d`, `departments dep`; exposes `appointment_id`, `appointment_date`, `appointment_time`, `status`, `patient_name`, `doctor_name`, `department_name` |
| `v_ready_chunks` | `document_chunks c` JOIN `documents d` WHERE `d.processing_status = 'ready'`; exposes `chunk_id`, `document_id`, `chunk_index`, `content`, `embedding_json`, `source_reference`, `document_title`. Used conceptually by RAG retrieval (the application runs the equivalent parameterized query directly). |

---

## 5. Entity-Relationship Diagram (Actual Schema)

```mermaid
erDiagram
    departments ||--o{ doctors : "ON DELETE RESTRICT"
    departments ||--o{ appointments : "ON DELETE RESTRICT"
    departments |o--o{ scanning_appointments : "ON DELETE SET NULL"
    patients ||--o{ appointments : "ON DELETE CASCADE"
    patients ||--o| patient_accounts : "ON DELETE CASCADE"
    patients ||--o{ scanning_appointments : "ON DELETE CASCADE"
    patients ||--o{ medical_reports : "ON DELETE CASCADE"
    patients ||--o{ payments : "ON DELETE CASCADE"
    patients |o--o{ emergency_requests : "ON DELETE SET NULL"
    patients ||--o{ video_consultations : "ON DELETE CASCADE"
    doctors ||--o{ appointments : "ON DELETE RESTRICT"
    doctors ||--o| doctor_accounts : "ON DELETE CASCADE"
    doctors ||--o{ doctor_availability : "ON DELETE CASCADE"
    doctors |o--o{ scanning_appointments : "ON DELETE SET NULL"
    doctors |o--o{ medical_reports : "ON DELETE SET NULL"
    doctors |o--o{ emergency_requests : "ON DELETE SET NULL"
    doctors ||--o{ video_consultations : "ON DELETE CASCADE"
    appointments |o--o{ payments : "ON DELETE SET NULL"
    appointments |o--o{ video_consultations : "ON DELETE SET NULL"
    scanning_appointments |o--o{ medical_reports : "ON DELETE SET NULL"
    scanning_appointments |o--o{ payments : "ON DELETE SET NULL"
    admins |o--o{ documents : "ON DELETE SET NULL"
    documents ||--o{ document_chunks : "ON DELETE CASCADE"
    chat_sessions ||--o{ chat_messages : "ON DELETE CASCADE"

    admins {
        int admin_id PK "AUTOINCREMENT"
        text username UK "NOT NULL"
        text full_name "NOT NULL"
        text email UK "NOT NULL"
        text password_hash "bcrypt"
        text role "admin|superadmin"
        int is_active "0|1"
        text created_at
        text updated_at
    }
    departments {
        int department_id PK "AUTOINCREMENT"
        text name UK "NOT NULL"
        text description
        text created_at
        text updated_at
    }
    doctors {
        int doctor_id PK "AUTOINCREMENT"
        text full_name "NOT NULL"
        int department_id FK "RESTRICT"
        text qualification
        int experience_years "CHECK >= 0"
        text contact
        text availability_status "available|busy|unavailable"
        int is_demo "0|1"
        text source_reference
        text email "additive column"
        text created_at
        text updated_at
    }
    patients {
        int patient_id PK "AUTOINCREMENT"
        text full_name "NOT NULL"
        int age "CHECK 0..120"
        text gender "Male|Female|Other"
        text phone UK "NOT NULL"
        text email UK "NOT NULL"
        text address
        text city
        text registration_date
        text created_at
        text updated_at
    }
    appointments {
        int appointment_id PK "AUTOINCREMENT"
        int patient_id FK "CASCADE"
        int doctor_id FK "RESTRICT"
        int department_id FK "RESTRICT"
        text appointment_date "NOT NULL"
        text appointment_time "NOT NULL"
        text reason
        text status "pending|confirmed|completed|cancelled"
        text created_at
        text updated_at
    }
    documents {
        int document_id PK "AUTOINCREMENT"
        text title "NOT NULL"
        text original_filename "NOT NULL"
        text stored_filename UK "NOT NULL"
        text file_path "NOT NULL"
        text file_type "pdf|txt"
        int file_size_bytes "CHECK >= 0"
        text description
        text processing_status "uploaded|processing|ready|failed"
        text error_message
        int uploaded_by FK "SET NULL"
        int chunk_count
        text created_at
        text updated_at
    }
    document_chunks {
        int chunk_id PK "AUTOINCREMENT"
        int document_id FK "CASCADE"
        int chunk_index "UNIQUE with document_id"
        text content "NOT NULL"
        text embedding_json "JSON TEXT"
        int token_count
        text source_reference
        text created_at
    }
    chat_sessions {
        int session_id PK "AUTOINCREMENT"
        text session_key UK "NOT NULL"
        text visitor_label
        text created_at
        text updated_at
    }
    chat_messages {
        int message_id PK "AUTOINCREMENT"
        int session_id FK "CASCADE"
        text role "user|assistant"
        text content "NOT NULL"
        text sources_json "JSON TEXT"
        text created_at
    }
    staff {
        int staff_id PK "AUTOINCREMENT"
        text username UK "NOT NULL"
        text full_name "NOT NULL"
        text email
        text phone
        text password_hash "bcrypt"
        text role "staff|receptionist"
        int is_active "0|1"
        text created_at
        text updated_at
    }
    patient_accounts {
        int account_id PK "AUTOINCREMENT"
        int patient_id UK FK "CASCADE"
        text patient_code UK "PAT-####"
        text password_hash "bcrypt"
        int is_active "0|1"
        text created_at
    }
    doctor_accounts {
        int account_id PK "AUTOINCREMENT"
        int doctor_id UK FK "CASCADE"
        text username UK "NOT NULL"
        text password_hash "bcrypt"
        int is_active "0|1"
        text created_at
    }
    doctor_availability {
        int availability_id PK "AUTOINCREMENT"
        int doctor_id FK "CASCADE"
        text day_of_week "NOT NULL"
        text start_time "NOT NULL"
        text end_time "NOT NULL"
        int slot_minutes
        int is_available "0|1"
        text note
        text created_at
    }
    scanning_appointments {
        int scan_id PK "AUTOINCREMENT"
        int patient_id FK "CASCADE"
        int doctor_id FK "SET NULL"
        int department_id FK "SET NULL"
        text scan_type "NOT NULL"
        text scan_date "NOT NULL"
        text scan_time "NOT NULL"
        text status "Scheduled|Waiting|In Progress|Completed|Report Pending|Report Ready|Cancelled"
        text notes
        text created_at
        text updated_at
    }
    medical_reports {
        int report_id PK "AUTOINCREMENT"
        int patient_id FK "CASCADE"
        int doctor_id FK "SET NULL"
        int scan_id FK "SET NULL"
        text title "NOT NULL"
        text report_type
        text file_name
        text file_path
        text status "Pending|Completed|Report Ready"
        text notes
        text created_by_role
        text created_at
    }
    payments {
        int payment_id PK "AUTOINCREMENT"
        int patient_id FK "CASCADE"
        int appointment_id FK "SET NULL"
        int scan_id FK "SET NULL"
        text category "Registration|Booking|Consultation|Scanning|Other"
        real amount
        text status "Pending|Completed|Cancelled|Refunded"
        text payment_method
        text notes
        text paid_at "nullable"
        text created_at
    }
    emergency_requests {
        int emergency_id PK "AUTOINCREMENT"
        int patient_id FK "SET NULL"
        text requested_by_role
        text name
        text phone
        text details
        text status "Requested|Assigned|In Progress|Resolved|Cancelled"
        int assigned_doctor_id FK "SET NULL"
        text created_at
        text updated_at
    }
    notifications {
        int notification_id PK "AUTOINCREMENT"
        text recipient_role "NOT NULL"
        int recipient_id "polymorphic, no FK"
        text title "NOT NULL"
        text message "NOT NULL"
        text type
        int is_read "0|1"
        text created_at
    }
    video_consultations {
        int consultation_id PK "AUTOINCREMENT"
        int patient_id FK "CASCADE"
        int doctor_id FK "CASCADE"
        int appointment_id FK "SET NULL"
        text scheduled_at "NOT NULL"
        text room_name "NOT NULL"
        text join_url "NOT NULL"
        text status "Scheduled|Live|Completed|Cancelled"
        text notes
        text created_at
    }
```

---

## 6. Migrations and Seeding

### 6.1 `database/database.sql` (base schema)
Creates **9 tables**, **11 indexes**, and **2 views**: `admins`, `departments`, `doctors`, `patients`, `appointments`, `documents`, `document_chunks`, `chat_sessions`, `chat_messages`. Starts with `PRAGMA foreign_keys = ON;` and uses `CREATE TABLE IF NOT EXISTS` / `CREATE INDEX IF NOT EXISTS` / `CREATE VIEW IF NOT EXISTS` throughout, so re-running is safe.

### 6.2 `database/migrations_additive.sql` (portal extensions)
Non-destructive additive migration creating **10 tables** and **8 indexes**: `staff`, `patient_accounts`, `doctor_accounts`, `doctor_availability`, `scanning_appointments`, `medical_reports`, `payments`, `emergency_requests`, `notifications`, `video_consultations`. Executed automatically by `init_db()` whenever the file exists.

### 6.3 `backend/app/database/connection.py` (in-Python additive migrations)
- `_ensure_doctor_email_column`: checks `PRAGMA table_info(doctors)`; if `email` is absent, runs `ALTER TABLE doctors ADD COLUMN email TEXT NOT NULL DEFAULT ''`, then backfills `doctor<doctor_id>@mediflow.local` for rows with empty email.
- `seed_db()`: runs `seed_data.sql` only when `patients` is empty or `force=True`, then patches the admin hash if it still contains `%REPLACE%` (bcrypt hash of the demo `admin123`).
- `_seed_role_accounts()`: idempotent `INSERT OR IGNORE` for `staff`, `doctor_accounts`, and `patient_accounts`, plus count-guarded sample rows for `doctor_availability`, `scanning_appointments`, `payments`, `emergency_requests`, `notifications`, and `video_consultations`.

### 6.4 `database/seed_data.sql` (synthetic dataset)
All inserts use `INSERT OR IGNORE`. Data is explicitly fictional and labelled as educational:

| Source | Contents |
|---|---|
| `seed_data.sql` | 1 admin (`admin`, bcrypt hash, `admin@mediflow.local`), 14 departments, 15 fictional doctors (`is_demo = 1`, `source_reference = 'Synthetic educational record'`), 30 fictional patients, 50 appointments (unique doctor/date/time), 5 hospital knowledge documents, 15 document chunks (with `embedding_json = '[]'` backfilled at startup), 1 chat session (`sample-session-001`) + 12 chat messages |
| `_seed_role_accounts` | 1 staff account (`staff` / `staff123`), 15 `doctor_accounts` (`doctor1`…`doctor15` / `doctor123`), 30 `patient_accounts` (`PAT-0001`…`PAT-0030` / `patient123`), 45 `doctor_availability` rows (3 per doctor), 5 scanning appointments, 6 payments (Completed / Pending / Cancelled), 1 emergency request, 4 notifications, 1 video consultation |

Demo login IDs: `ADM-0001` / `admin123`, `DOC-0001` / `doctor123`, `EMP-0001` / `staff123`, `PAT-0001` / `patient123`.

### 6.5 Schema Diagnostics
`GET /api/health` returns `tables` (`tables_found`, `missing_tables`, `foreign_key_violations`, `integrity_ok`) from `backend/app/database/schema_check.py` and `seed` counts (including `all_doctors_synthetic`) from `backend/app/database/seed_check.py`.

---

## 7. Backup and Restore

SQLite is a single file plus sidecar journal/WAL files. Back up the database with SQLite's online backup API (consistent even while the server is running) and keep `backend/uploads/` (uploaded knowledge files and report attachments) separately.

### 7.1 Online Backup (Python, recommended)

```powershell
# From D:\MediFlow\backend
python -c "import sqlite3, pathlib; src = sqlite3.connect('data/mediflow.db'); dst = sqlite3.connect('data/mediflow.backup.db'); src.backup(dst); dst.close(); src.close(); print('backup ok')"
```

If `sqlite3` CLI is installed, an alternative is:

```powershell
sqlite3 "D:\MediFlow\backend\data\mediflow.db" ".backup D:\MediFlow\backend\data\mediflow.backup.db"
```

Copy both `mediflow.db` and `uploads/` to off-machine storage (e.g. dated archive). Never commit `.db` or `.env` files to Git. For Render deployments with a persistent disk, download the SQLite file through the Render Shell or use the disk snapshot/backup feature of your plan.

### 7.2 Restore

1. Stop the backend process so no connection holds a write lock.
2. Copy the backup over `backend/data/mediflow.db` (optionally keeping the original as `mediflow.pre-restore.db`).
3. Restore `backend/uploads/` if report/document attachments were backed up.
4. Verify integrity before restarting:

```powershell
python -c "import sqlite3; c = sqlite3.connect('data/mediflow.db'); c.execute('PRAGMA foreign_keys = ON'); print('integrity:', c.execute('PRAGMA integrity_check').fetchone()[0]); print('fk_violations:', len(c.execute('PRAGMA foreign_key_check').fetchall())); print('tables:', c.execute(\"SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'\").fetchone()[0])"
```

5. Start the backend and confirm `GET /api/health` returns `integrity_ok: true` and `foreign_key_violations: 0`. Startup `init_db()` / `seed_db()` will only add missing tables/columns and will not overwrite existing patient rows.

---

## 8. Sample SQL Queries

Additional runnable examples are in `database/sample_queries.sql`. Run them in DB Browser for SQLite or via Python `sqlite3` (with `PRAGMA foreign_keys = ON;` enabled).

```sql
-- 1) Dashboard aggregate counts (matches GET /api/dashboard/stats)
SELECT
  (SELECT COUNT(*) FROM patients) AS total_patients,
  (SELECT COUNT(*) FROM doctors) AS total_doctors,
  (SELECT COUNT(*) FROM appointments) AS total_appointments,
  (SELECT COUNT(*) FROM appointments WHERE status='confirmed') AS confirmed_appointments,
  (SELECT COUNT(*) FROM appointments WHERE appointment_date=date('now')) AS today_appointments;

-- 2) Joined appointment details via the view
SELECT * FROM v_appointment_details
WHERE status = 'confirmed'
ORDER BY appointment_date, appointment_time;

-- 3) Department-wise doctor and appointment counts
SELECT dep.name AS department,
       COUNT(DISTINCT d.doctor_id) AS doctors,
       COUNT(a.appointment_id) AS appointments
FROM departments dep
LEFT JOIN doctors d ON d.department_id = dep.department_id
LEFT JOIN appointments a ON a.department_id = dep.department_id
GROUP BY dep.department_id, dep.name
ORDER BY appointments DESC, dep.name;

-- 4) Duplicate appointment-slot audit (should return zero rows)
SELECT doctor_id, appointment_date, appointment_time, COUNT(*) AS duplicates
FROM appointments
GROUP BY doctor_id, appointment_date, appointment_time
HAVING COUNT(*) > 1;

-- 5) Only collected revenue (Completed payments only)
SELECT category, COUNT(*) AS payments, SUM(amount) AS collected_inr
FROM payments
WHERE status = 'Completed'
GROUP BY category
ORDER BY collected_inr DESC;

-- 6) Active emergency queue with assignee
SELECT e.emergency_id, e.status, e.name, e.phone, e.details,
       d.full_name AS assigned_doctor
FROM emergency_requests e
LEFT JOIN doctors d ON d.doctor_id = e.assigned_doctor_id
WHERE e.status IN ('Requested', 'Assigned', 'In Progress')
ORDER BY e.emergency_id DESC;

-- 7) RAG-ready chunks (identical filter to v_ready_chunks)
SELECT c.chunk_id, c.source_reference, d.title AS document_title, c.content
FROM document_chunks c
JOIN documents d ON d.document_id = c.document_id
WHERE d.processing_status = 'ready'
ORDER BY c.chunk_id;

-- 8) Chat history for one session in chronological order
SELECT m.role, m.content, m.sources_json, m.created_at
FROM chat_messages m
JOIN chat_sessions s ON s.session_id = m.session_id
WHERE s.session_key = ?
ORDER BY m.message_id ASC;

-- 9) Referential integrity and foreign-key audit
PRAGMA integrity_check;
PRAGMA foreign_key_check;

-- 10) Demo-data audit (all patients fictional; all doctors flagged is_demo)
SELECT 'patients' AS table_name, COUNT(*) AS rows, COUNT(*) AS fictional_rows FROM patients
UNION ALL
SELECT 'doctors', COUNT(*), SUM(CASE WHEN is_demo = 1 THEN 1 ELSE 0 END) FROM doctors;
```

> **Never** use `?` placeholders from application code with string-formatted values; every Python query binds parameters via `conn.execute(sql, params)`.

---

## 9. Cross-References

- [`API_DOCUMENTATION.md`](API_DOCUMENTATION.md) — endpoints backed by these tables.
- [`DEPLOYMENT_GUIDE.md`](DEPLOYMENT_GUIDE.md) — persistent disk and `SQL_DIR`/`DB_PATH` wiring on Render.
- [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md) — `database is locked`, startup seeding, and schema diagnostics.
