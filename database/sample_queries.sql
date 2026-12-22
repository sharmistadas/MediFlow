-- ============================================================================
-- MediFlow - sample SQL queries (SQLite compatible)
-- Run in DB Browser for SQLite or via Python sqlite3.
-- ============================================================================

PRAGMA foreign_keys = ON;

-- ---------- Basic SELECT / ORDER BY ----------
SELECT patient_id, full_name, age, city, registration_date
FROM patients
ORDER BY registration_date DESC;

-- ---------- WHERE + LIKE search ----------
SELECT doctor_id, full_name, qualification
FROM doctors
WHERE full_name LIKE '%demo%' OR qualification LIKE '%cardio%'
ORDER BY full_name;

-- ---------- INSERT (parameterized in application code!) ----------
-- In Python always use: conn.execute("INSERT INTO departments (name, description) VALUES (?, ?)", (name, desc))
INSERT OR IGNORE INTO departments (name, description)
VALUES ('Demo Training Department', 'Temporary department used in SQL lessons.');

-- ---------- UPDATE with transaction ----------
BEGIN TRANSACTION;
UPDATE patients
SET address = '1 Demo Learning Road', updated_at = datetime('now')
WHERE patient_id = 1;
COMMIT;

-- ---------- DELETE (safe, wrapped in transaction) ----------
BEGIN TRANSACTION;
DELETE FROM departments WHERE name = 'Demo Training Department';
COMMIT;

-- ---------- INNER JOIN: appointments with names ----------
SELECT a.appointment_id, p.full_name AS patient, d.full_name AS doctor,
       dep.name AS department, a.appointment_date, a.appointment_time, a.status
FROM appointments a
INNER JOIN patients p       ON p.patient_id = a.patient_id
INNER JOIN doctors d        ON d.doctor_id = a.doctor_id
INNER JOIN departments dep  ON dep.department_id = a.department_id
ORDER BY a.appointment_date, a.appointment_time;

-- ---------- LEFT JOIN: departments with or without doctors ----------
SELECT dep.name AS department, COUNT(d.doctor_id) AS doctor_count
FROM departments dep
LEFT JOIN doctors d ON d.department_id = dep.department_id
GROUP BY dep.department_id, dep.name
ORDER BY doctor_count DESC, dep.name;

-- ---------- GROUP BY + aggregate functions ----------
SELECT status, COUNT(*) AS total
FROM appointments
GROUP BY status
ORDER BY total DESC;

-- ---------- HAVING ----------
SELECT dep.name AS department, COUNT(a.appointment_id) AS appointment_count
FROM departments dep
JOIN doctors d ON d.department_id = dep.department_id
JOIN appointments a ON a.doctor_id = d.doctor_id
GROUP BY dep.department_id, dep.name
HAVING COUNT(a.appointment_id) >= 2
ORDER BY appointment_count DESC;

-- ---------- Subquery ----------
SELECT full_name, age
FROM patients
WHERE age > (SELECT AVG(age) FROM patients)
ORDER BY age DESC;

-- ---------- Dashboard statistics ----------
SELECT
 (SELECT COUNT(*) FROM patients)                                   AS total_patients,
 (SELECT COUNT(*) FROM doctors)                                    AS total_doctors,
 (SELECT COUNT(*) FROM departments)                                AS total_departments,
 (SELECT COUNT(*) FROM appointments)                               AS total_appointments,
 (SELECT COUNT(*) FROM appointments WHERE appointment_date = date('now')) AS today_appointments,
 (SELECT COUNT(*) FROM appointments WHERE status = 'pending')      AS pending_appointments,
 (SELECT COUNT(*) FROM appointments WHERE status = 'completed')    AS completed_appointments,
 (SELECT COUNT(*) FROM appointments WHERE status = 'cancelled')    AS cancelled_appointments;

-- ---------- Recent registrations ----------
SELECT patient_id, full_name, city, registration_date
FROM patients
ORDER BY registration_date DESC, patient_id DESC
LIMIT 5;

-- ---------- Recent appointments ----------
SELECT appointment_id, appointment_date, appointment_time, status
FROM appointments
ORDER BY appointment_date DESC, appointment_id DESC
LIMIT 5;

-- ---------- Appointment conflict check (used by booking transaction) ----------
SELECT COUNT(*) AS conflict_count
FROM appointments
WHERE doctor_id = ? AND appointment_date = ? AND appointment_time = ?
  AND status IN ('pending', 'confirmed');

-- ---------- Duplicate slot test using GROUP BY + HAVING ----------
SELECT doctor_id, appointment_date, appointment_time, COUNT(*) AS duplicates
FROM appointments
GROUP BY doctor_id, appointment_date, appointment_time
HAVING COUNT(*) > 1;

-- ---------- Document retrieval ----------
SELECT document_id, title, processing_status, chunk_count
FROM documents
ORDER BY created_at DESC;

-- ---------- RAG retrieval query (with embeddings loaded into Python) ----------
-- SQL returns only ready chunks; Python computes cosine similarity from
-- embedding_json and applies top-K + threshold.
SELECT c.chunk_id, c.document_id, c.content, c.embedding_json,
       c.source_reference, d.title AS document_title
FROM document_chunks c
INNER JOIN documents d ON d.document_id = c.document_id
WHERE d.processing_status = 'ready';

-- ---------- Chat history for a session ----------
SELECT m.role, m.content, m.sources_json, m.created_at
FROM chat_messages m
JOIN chat_sessions s ON s.session_id = m.session_id
WHERE s.session_key = ?
ORDER BY m.message_id ASC;

-- ---------- Doctor filter by department ----------
SELECT d.doctor_id, d.full_name, d.qualification, d.availability_status, d.is_demo
FROM doctors d
WHERE d.department_id = ?
ORDER BY d.full_name;

-- ---------- Department-wise doctor counts (subquery in SELECT) ----------
SELECT dep.name,
       (SELECT COUNT(*) FROM doctors d WHERE d.department_id = dep.department_id) AS doctors
FROM departments dep
ORDER BY dep.name;

-- ---------- Demo-data audit ----------
SELECT 'patients' AS table_name, COUNT(*) AS rows,
       COUNT(*) AS fictional_rows FROM patients
UNION ALL
SELECT 'doctors', COUNT(*), SUM(CASE WHEN is_demo = 1 THEN 1 ELSE 0 END) FROM doctors;
