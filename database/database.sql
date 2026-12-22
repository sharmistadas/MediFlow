-- ============================================================================
-- MediFlow - Complete SQLite database schema
-- Database name (logical): mediflow_db
-- Physical file: backend/data/mediflow.db
-- ============================================================================
-- NOTE ABOUT "CREATE DATABASE"
-- SQLite does not implement CREATE DATABASE. A "database" in SQLite IS a
-- single file. Creating the file is equivalent. In the Python connection
-- module we run: sqlite3.connect("backend/data/mediflow.db") which creates
-- the file automatically if it does not exist.
-- In DB Browser for SQLite: Database > New Database > mediflow.db > Save.
-- In PowerShell you can also pre-create an empty file with:
--   New-Item -ItemType File -Force -Path "backend\data\mediflow.db"
-- ============================================================================

PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- 1. admins - administrators who can access the protected area
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS admins (
    admin_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    full_name     TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    role          TEXT    NOT NULL DEFAULT 'admin' CHECK (role IN ('admin', 'superadmin')),
    is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at    TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- ----------------------------------------------------------------------------
-- 2. departments - hospital specialties (public reference information)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS departments (
    department_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL UNIQUE,
    description   TEXT NOT NULL DEFAULT '',
    created_at    TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

-- ----------------------------------------------------------------------------
-- 3. doctors - real public reference doctors + clearly labelled demo doctors
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS doctors (
    doctor_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name         TEXT    NOT NULL,
    department_id     INTEGER NOT NULL,
    qualification     TEXT    NOT NULL DEFAULT '',
    experience_years  INTEGER NOT NULL DEFAULT 0 CHECK (experience_years >= 0),
    contact           TEXT    NOT NULL DEFAULT '',
    availability_status TEXT  NOT NULL DEFAULT 'available'
                       CHECK (availability_status IN ('available', 'busy', 'unavailable')),
    is_demo           INTEGER NOT NULL DEFAULT 1 CHECK (is_demo IN (0, 1)),
    source_reference  TEXT    NOT NULL DEFAULT '',
    created_at        TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at        TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (department_id) REFERENCES departments(department_id) ON DELETE RESTRICT
);

-- ----------------------------------------------------------------------------
-- 4. patients - ALL RECORDS ARE FICTIONAL DEMO DATA
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS patients (
    patient_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name        TEXT    NOT NULL,
    age              INTEGER NOT NULL CHECK (age BETWEEN 0 AND 120),
    gender           TEXT    NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    phone            TEXT    NOT NULL UNIQUE,
    email            TEXT    NOT NULL UNIQUE,
    address          TEXT    NOT NULL DEFAULT '',
    city             TEXT    NOT NULL DEFAULT 'Bhubaneswar',
    registration_date TEXT   NOT NULL DEFAULT (date('now')),
    created_at       TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at       TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- ----------------------------------------------------------------------------
-- 5. appointments - fictional demo slots
--    The UNIQUE constraint prevents duplicate booking for the same doctor
--    at the same date+time. Application code wraps booking in a transaction.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS appointments (
    appointment_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id      INTEGER NOT NULL,
    doctor_id       INTEGER NOT NULL,
    department_id   INTEGER NOT NULL,
    appointment_date TEXT   NOT NULL,
    appointment_time TEXT   NOT NULL,
    reason          TEXT    NOT NULL DEFAULT '',
    status          TEXT    NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending', 'confirmed', 'completed', 'cancelled')),
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (patient_id)    REFERENCES patients(patient_id)    ON DELETE CASCADE,
    FOREIGN KEY (doctor_id)     REFERENCES doctors(doctor_id)      ON DELETE RESTRICT,
    FOREIGN KEY (department_id) REFERENCES departments(department_id) ON DELETE RESTRICT,
    UNIQUE (doctor_id, appointment_date, appointment_time)
);

-- ----------------------------------------------------------------------------
-- 6. documents - uploaded hospital knowledge files (PDF / TXT)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS documents (
    document_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    title             TEXT    NOT NULL,
    original_filename TEXT    NOT NULL,
    stored_filename   TEXT    NOT NULL UNIQUE,
    file_path         TEXT    NOT NULL,
    file_type         TEXT    NOT NULL CHECK (file_type IN ('pdf', 'txt')),
    file_size_bytes   INTEGER NOT NULL DEFAULT 0 CHECK (file_size_bytes >= 0),
    description       TEXT    NOT NULL DEFAULT '',
    processing_status TEXT    NOT NULL DEFAULT 'uploaded'
                      CHECK (processing_status IN ('uploaded', 'processing', 'ready', 'failed')),
    error_message     TEXT    NOT NULL DEFAULT '',
    uploaded_by       INTEGER,
    chunk_count       INTEGER NOT NULL DEFAULT 0,
    created_at        TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at        TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (uploaded_by) REFERENCES admins(admin_id) ON DELETE SET NULL
);

-- ----------------------------------------------------------------------------
-- 7. document_chunks - RAG chunks. Embedding stored as JSON TEXT in SQL.
--    Similarity is calculated in Python; no vector database is used.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS document_chunks (
    chunk_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id     INTEGER NOT NULL,
    chunk_index     INTEGER NOT NULL,
    content         TEXT    NOT NULL,
    embedding_json  TEXT    NOT NULL DEFAULT '[]',
    token_count     INTEGER NOT NULL DEFAULT 0,
    source_reference TEXT   NOT NULL DEFAULT '',
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (document_id) REFERENCES documents(document_id) ON DELETE CASCADE,
    UNIQUE (document_id, chunk_index)
);

-- ----------------------------------------------------------------------------
-- 8. chat_sessions - one conversation
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS chat_sessions (
    session_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    session_key TEXT    NOT NULL UNIQUE,
    visitor_label TEXT  NOT NULL DEFAULT 'Patient visitor',
    created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at  TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- ----------------------------------------------------------------------------
-- 9. chat_messages - user and assistant turns with source references
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS chat_messages (
    message_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id     INTEGER NOT NULL,
    role           TEXT    NOT NULL CHECK (role IN ('user', 'assistant')),
    content        TEXT    NOT NULL,
    sources_json   TEXT    NOT NULL DEFAULT '[]',
    created_at     TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id) ON DELETE CASCADE
);

-- ----------------------------------------------------------------------------
-- Indexes for frequent filters / searches
-- ----------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_patients_name    ON patients(full_name);
CREATE INDEX IF NOT EXISTS idx_patients_city    ON patients(city);
CREATE INDEX IF NOT EXISTS idx_doctors_dept     ON doctors(department_id);
CREATE INDEX IF NOT EXISTS idx_doctors_name     ON doctors(full_name);
CREATE INDEX IF NOT EXISTS idx_appointments_date ON appointments(appointment_date);
CREATE INDEX IF NOT EXISTS idx_appointments_status ON appointments(status);
CREATE INDEX IF NOT EXISTS idx_appointments_patient ON appointments(patient_id);
CREATE INDEX IF NOT EXISTS idx_appointments_doctor ON appointments(doctor_id);
CREATE INDEX IF NOT EXISTS idx_chunks_document   ON document_chunks(document_id);
CREATE INDEX IF NOT EXISTS idx_documents_status  ON documents(processing_status);
CREATE INDEX IF NOT EXISTS idx_messages_session  ON chat_messages(session_id);

-- ----------------------------------------------------------------------------
-- Useful views used by dashboard / sample queries
-- ----------------------------------------------------------------------------
CREATE VIEW IF NOT EXISTS v_appointment_details AS
SELECT a.appointment_id,
       a.appointment_date,
       a.appointment_time,
       a.status,
       p.full_name AS patient_name,
       d.full_name AS doctor_name,
       dep.name    AS department_name
FROM appointments a
JOIN patients p       ON p.patient_id = a.patient_id
JOIN doctors d        ON d.doctor_id = a.doctor_id
JOIN departments dep  ON dep.department_id = a.department_id;

CREATE VIEW IF NOT EXISTS v_ready_chunks AS
SELECT c.chunk_id, c.document_id, c.chunk_index, c.content,
       c.embedding_json, c.source_reference,
       d.title AS document_title
FROM document_chunks c
JOIN documents d ON d.document_id = c.document_id
WHERE d.processing_status = 'ready';
