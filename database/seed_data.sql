-- ============================================================================
-- MediFlow seed data
-- IMPORTANT: Every patient, doctor, appointment and chat record below is
-- FICTIONAL DEMO DATA created for learning. No real patient data is present.
--
-- Hospital address/website are public reference information for
-- Apollo Hospitals, Bhubaneswar. This project is NOT an official Apollo app.
--
-- DOCTOR NOTE: No real doctor names are inserted here. Verified names must be
-- added manually from the official hospital website. Demo doctors below have
-- is_demo = 1 and must never be presented as real hospital staff.
-- ============================================================================

PRAGMA foreign_keys = ON;

-- Default administrator. Username: admin  Password: admin123
-- The password is stored as a bcrypt hash (never as plain text).
-- Change it immediately in a real deployment.
INSERT OR IGNORE INTO admins (username, full_name, email, password_hash, role, is_active)
VALUES ('admin', 'Demo Administrator', 'admin@mediflow.demo',
        '$2b$12$sM1Ax8uhu6won2jFkPtqze3TXlhm4vyXMfasCUxi2u1zc9ul1ehmW', 'admin', 1);

-- ----------------------------------------------------------------------------
-- Departments: publicly listed specialty names (reference only)
-- ----------------------------------------------------------------------------
INSERT OR IGNORE INTO departments (department_id, name, description) VALUES
 (1, 'Cardiology', 'Heart and cardiovascular care.'),
 (2, 'Oncology', 'Cancer diagnosis and treatment information.'),
 (3, 'Neurology', 'Brain and nervous system care.'),
 (4, 'Nephrology', 'Kidney care and dialysis information.'),
 (5, 'Gastroenterology', 'Digestive system and liver care.'),
 (6, 'Orthopedics', 'Bone, joint and spine care.'),
 (7, 'Urology', 'Urinary tract and male health care.'),
 (8, 'Gynecology', "Women's health care."),
 (9, 'Pediatrics', 'Child health care.'),
 (10, 'Pulmonology', 'Lung and respiratory care.'),
 (11, 'Internal Medicine', 'General adult medicine.'),
 (12, 'Emergency Medicine', 'Emergency and urgent care.'),
 (13, 'ENT', 'Ear, nose and throat care.'),
 (14, 'Critical Care', 'Intensive care and critical support.');

-- ----------------------------------------------------------------------------
-- Fictional doctor profiles. These are not actual hospital staff.
-- ----------------------------------------------------------------------------
INSERT OR IGNORE INTO doctors
 (doctor_id, full_name, department_id, qualification, experience_years, contact,
  availability_status, is_demo, source_reference)
VALUES
 (1, 'Dr. Demo A. Sharma', 1,  'MD Cardiology (demo)', 12, 'demo-contact-01', 'available', 1, 'FICTIONAL DEMO RECORD'),
 (2, 'Dr. Demo B. Patnaik', 2, 'MD Oncology (demo)', 15, 'demo-contact-02', 'available', 1, 'FICTIONAL DEMO RECORD'),
 (3, 'Dr. Demo C. Mohanty', 3, 'DM Neurology (demo)', 10, 'demo-contact-03', 'busy',       1, 'FICTIONAL DEMO RECORD'),
 (4, 'Dr. Demo D. Rout', 4,    'DM Nephrology (demo)', 9, 'demo-contact-04', 'available', 1, 'FICTIONAL DEMO RECORD'),
 (5, 'Dr. Demo E. Das', 5,     'MD Gastroenterology (demo)', 11, 'demo-contact-05', 'available', 1, 'FICTIONAL DEMO RECORD'),
 (6, 'Dr. Demo F. Jena', 6,    'MS Orthopedics (demo)', 14, 'demo-contact-06', 'available', 1, 'FICTIONAL DEMO RECORD'),
 (7, 'Dr. Demo G. Swain', 7,   'MS Urology (demo)', 8, 'demo-contact-07', 'unavailable', 1, 'FICTIONAL DEMO RECORD'),
 (8, 'Dr. Demo H. Behera', 8,  'MS Gynecology (demo)', 13, 'demo-contact-08', 'available', 1, 'FICTIONAL DEMO RECORD'),
 (9, 'Dr. Demo I. Nayak', 9,   'MD Pediatrics (demo)', 7, 'demo-contact-09', 'available', 1, 'FICTIONAL DEMO RECORD'),
 (10,'Dr. Demo J. Panda', 10,  'MD Pulmonology (demo)', 16, 'demo-contact-10', 'busy',     1, 'FICTIONAL DEMO RECORD'),
 (11,'Dr. Demo K. Sahoo', 11,  'MD Internal Medicine (demo)', 6, 'demo-contact-11', 'available', 1, 'FICTIONAL DEMO RECORD'),
 (12,'Dr. Demo L. Tripathy', 12,'MD Emergency Medicine (demo)', 5, 'demo-contact-12', 'available', 1, 'FICTIONAL DEMO RECORD'),
 (13,'Dr. Demo M. Mishra', 13,'MS ENT (demo)', 8, 'demo-contact-13', 'available', 1, 'FICTIONAL DEMO RECORD'),
 (14,'Dr. Demo N. Mohapatra', 14,'MD Critical Care (demo)', 11, 'demo-contact-14', 'busy', 1, 'FICTIONAL DEMO RECORD'),
 (15,'Dr. Demo O. Das', 1,'DM Cardiology (demo)', 7, 'demo-contact-15', 'available', 1, 'FICTIONAL DEMO RECORD');

-- ----------------------------------------------------------------------------
-- 20 FICTIONAL patients
-- ----------------------------------------------------------------------------
INSERT OR IGNORE INTO patients
 (patient_id, full_name, age, gender, phone, email, address, city, registration_date)
VALUES
 (1,'Demo Patient Ananya',28,'Female','91700000001','patient01.demo@example.com','12 Demo Street, Gajapati Nagar','Bhubaneswar','2026-11-02'),
 (2,'Demo Patient Arjun',35,'Male',  '91700000002','patient02.demo@example.com','21 Sample Road','Cuttack','2026-11-03'),
 (3,'Demo Patient Priya',42,'Female','91700000003','patient03.demo@example.com','3 Example Lane','Puri','2026-11-04'),
 (4,'Demo Patient Rahul',31,'Male',  '91700000004','patient04.demo@example.com','8 Test Colony','Jagatsinghpur','2026-11-05'),
 (5,'Demo Patient Sneha',26,'Female','91700000005','patient05.demo@example.com','44 Demo Nagar','Khordha','2026-11-06'),
 (6,'Demo Patient Vikram',54,'Male', '91700000006','patient06.demo@example.com','9 Fictional Road','Jajpur','2026-11-07'),
 (7,'Demo Patient Meera',38,'Female','91700000007','patient07.demo@example.com','17 Sample Street','Balasore','2026-11-08'),
 (8,'Demo Patient Sanjay',47,'Male', '91700000008','patient08.demo@example.com','5 Mock Lane','Angul','2026-11-09'),
 (9,'Demo Patient Kavya',29,'Female','91700000009','patient09.demo@example.com','31 Demo Block','Bhubaneswar','2026-11-10'),
 (10,'Demo Patient Deepak',33,'Male', '91700000010','patient10.demo@example.com','6 Practice Road','Cuttack','2026-11-11'),
 (11,'Demo Patient Riya',24,'Female','91700000011','patient11.demo@example.com','14 Illustrative St','Puri','2026-11-12'),
 (12,'Demo Patient Manish',51,'Male', '91700000012','patient12.demo@example.com','2 Demo Road','Khordha','2026-11-13'),
 (13,'Demo Patient Nisha',44,'Female','91700000013','patient13.demo@example.com','27 Sample Nagar','Bhubaneswar','2026-11-14'),
 (14,'Demo Patient Abhishek',39,'Male','91700000014','patient14.demo@example.com','10 Example Road','Jagatsinghpur','2026-11-15'),
 (15,'Demo Patient Pooja',30,'Female','91700000015','patient15.demo@example.com','19 Test Lane','Jajpur','2026-11-16'),
 (16,'Demo Patient Umesh',60,'Male',  '91700000016','patient16.demo@example.com','4 Demo Street','Balasore','2026-11-17'),
 (17,'Demo Patient Ankita',27,'Female','91700000017','patient17.demo@example.com','23 Fictional Lane','Angul','2026-11-18'),
 (18,'Demo Patient Sourav',45,'Male', '91700000018','patient18.demo@example.com','16 Sample Road','Cuttack','2026-11-19'),
 (19,'Demo Patient Bandita',36,'Female','91700000019','patient19.demo@example.com','7 Mock Nagar','Puri','2026-11-20'),
 (20,'Demo Patient Tushar',41,'Male', '91700000020','patient20.demo@example.com','29 Demo Avenue','Bhubaneswar','2026-11-21'),
 (21,'Demo Patient Sasmita',32,'Female','91700000021','patient21.demo@example.com','18 Kalinga Vihar','Bhubaneswar','2026-11-22'),
 (22,'Demo Patient Debasish',49,'Male','91700000022','patient22.demo@example.com','9 CDA Sector 6','Cuttack','2026-11-23'),
 (23,'Demo Patient Ipsita',23,'Female','91700000023','patient23.demo@example.com','14 Marine Drive Road','Puri','2026-11-24'),
 (24,'Demo Patient Pradeep',57,'Male','91700000024','patient24.demo@example.com','6 College Square','Cuttack','2026-11-25'),
 (25,'Demo Patient Lipika',35,'Female','91700000025','patient25.demo@example.com','11 Samantarapur','Bhubaneswar','2026-11-26'),
 (26,'Demo Patient Rakesh',40,'Male','91700000026','patient26.demo@example.com','27 Station Road','Balasore','2026-11-27'),
 (27,'Demo Patient Monalisa',29,'Female','91700000027','patient27.demo@example.com','5 Grand Road','Puri','2026-11-28'),
 (28,'Demo Patient Subham',21,'Male','91700000028','patient28.demo@example.com','32 Talcher Road','Angul','2026-11-29'),
 (29,'Demo Patient Archana',63,'Female','91700000029','patient29.demo@example.com','8 New Bus Stand Road','Jajpur','2026-11-30'),
 (30,'Demo Patient Biswajit',46,'Male','91700000030','patient30.demo@example.com','20 Jail Road','Khordha','2026-12-01');

-- ----------------------------------------------------------------------------
-- 30 FICTIONAL appointments (demo slots, not real availability)
-- Unique (doctor_id, date, time) guaranteed below.
-- ----------------------------------------------------------------------------
INSERT OR IGNORE INTO appointments
 (appointment_id, patient_id, doctor_id, department_id, appointment_date, appointment_time, reason, status)
VALUES
 (1, 1, 1, 1, '2026-12-19','09:30','Demo cardiology check-up','confirmed'),
 (2, 2, 2, 2, '2026-12-19','10:00','Demo oncology enquiry','pending'),
 (3, 3, 3, 3, '2026-12-19','11:00','Demo neurology review','completed'),
 (4, 4, 4, 4, '2026-12-19','14:00','Demo nephrology review','pending'),
 (5, 5, 5, 5, '2026-12-20','09:00','Demo gastro consult','confirmed'),
 (6, 6, 6, 6, '2026-12-20','10:30','Demo ortho follow-up','completed'),
 (7, 7, 7, 7, '2026-12-20','12:00','Demo urology query','cancelled'),
 (8, 8, 8, 8, '2026-12-20','15:00','Demo gynecology check','pending'),
 (9, 9, 9, 9, '2026-12-21','09:15','Demo pediatric visit','confirmed'),
 (10,10,10,10,'2026-12-21','11:30','Demo pulmonology visit','completed'),
 (11,11,11,11,'2026-12-21','16:00','Demo general medicine','pending'),
 (12,12,12,12,'2026-12-22','08:45','Demo emergency follow-up','confirmed'),
 (13,13,1, 1, '2026-12-22','09:45','Demo heart review','pending'),
 (14,14,2, 2, '2026-12-22','10:45','Demo cancer follow-up','completed'),
 (15,15,3, 3, '2026-12-22','13:00','Demo neuro follow-up','cancelled'),
 (16,16,4, 4, '2026-12-23','09:00','Demo kidney check','pending'),
 (17,17,5, 5, '2026-12-23','10:00','Demo digestive check','confirmed'),
 (18,18,6, 6, '2026-12-23','11:00','Demo joint pain review','completed'),
 (19,19,8, 8, '2026-12-23','12:00','Demo women health','pending'),
 (20,20,9, 9, '2026-12-24','09:30','Demo child health','confirmed'),
 (21,1, 10,10,'2026-12-24','10:30','Demo breathing check','pending'),
 (22,2, 11,11,'2026-12-24','14:30','Demo fever review','completed'),
 (23,3, 12,12,'2026-12-25','09:00','Demo emergency review','pending'),
 (24,4, 1, 1, '2026-12-25','10:00','Demo ECG review','confirmed'),
 (25,5, 2, 2, '2026-12-25','11:00','Demo oncology info','cancelled'),
 (26,6, 6, 6, '2026-12-26','09:00','Demo fracture follow-up','pending'),
 (27,7, 8, 8, '2026-12-26','10:00','Demo routine check','confirmed'),
 (28,8, 9, 9, '2026-12-26','11:00','Demo vaccination info','completed'),
 (29,9, 11,11,'2026-12-27','09:15','Demo diabetes review','pending'),
 (30,10,3, 3, '2026-12-27','10:15','Demo headache review','confirmed'),
 (31,11,13,13,'2026-12-28','09:00','Demo ENT consultation','pending'),
 (32,12,14,14,'2026-12-28','10:00','Demo critical care review','confirmed'),
 (33,13,15,1, '2026-12-28','11:00','Demo heart health review','completed'),
 (34,14,1, 1, '2026-12-29','09:30','Demo cardiology enquiry','pending'),
 (35,15,2, 2, '2026-12-29','10:30','Demo oncology follow-up','confirmed'),
 (36,16,4, 4, '2026-12-29','14:00','Demo kidney review','cancelled'),
 (37,17,5, 5, '2026-12-30','09:00','Demo digestive health visit','pending'),
 (38,18,6, 6, '2026-12-30','10:15','Demo orthopedic review','confirmed'),
 (39,19,7, 7, '2026-12-30','11:30','Demo urology enquiry','completed'),
 (40,20,8, 8, '2026-12-30','15:00','Demo women health review','pending'),
 (41,21,9, 9, '2026-12-31','09:15','Demo child health visit','confirmed'),
 (42,22,10,10,'2026-12-31','10:30','Demo respiratory enquiry','pending'),
 (43,23,11,11,'2026-12-31','13:30','Demo general health visit','completed'),
 (44,24,12,12,'2027-01-02','08:45','Demo emergency follow-up','pending'),
 (45,25,13,13,'2027-01-02','09:45','Demo ENT follow-up','confirmed'),
 (46,26,14,14,'2027-01-03','10:00','Demo critical care information','cancelled'),
 (47,27,15,1, '2027-01-03','11:00','Demo cardiology consultation','pending'),
 (48,28,3, 3, '2027-01-04','09:30','Demo neurology review','confirmed'),
 (49,29,6, 6, '2027-01-04','10:45','Demo joint health visit','completed'),
 (50,30,9, 9, '2027-01-05','12:00','Demo pediatric enquiry','pending');

-- ----------------------------------------------------------------------------
-- 5 sample hospital knowledge documents (files live in /documents)
-- Chunks are seeded with empty embeddings; backend bootstrap fills them
-- using the configured embedding provider on first run.
-- ----------------------------------------------------------------------------
INSERT OR IGNORE INTO documents
 (document_id, title, original_filename, stored_filename, file_path, file_type,
  file_size_bytes, description, processing_status, uploaded_by, chunk_count)
VALUES
 (1,'Hospital Overview','hospital_overview.txt','hospital_overview.txt','documents/hospital_overview.txt','txt',1100,'Public reference overview','ready',1,3),
 (2,'Departments Guide','departments_guide.txt','departments_guide.txt','documents/departments_guide.txt','txt',900,'Public specialty list','ready',1,3),
 (3,'Appointment Procedure','appointment_procedure.txt','appointment_procedure.txt','documents/appointment_procedure.txt','txt',800,'General process information','ready',1,3),
 (4,'Patient FAQ','patient_faq.txt','patient_faq.txt','documents/patient_faq.txt','txt',1200,'10 frequently asked questions','ready',1,4),
 (5,'Facilities Information','facilities_information.txt','facilities_information.txt','documents/facilities_information.txt','txt',700,'General facilities overview','ready',1,2);

INSERT OR IGNORE INTO document_chunks
 (chunk_id, document_id, chunk_index, content, embedding_json, token_count, source_reference)
VALUES
 (1,1,0,'Apollo Hospitals Bhubaneswar is located at Plot No. 251, Sainik School Road, Unit 15, Gajapati Nagar, Bhubaneswar, Odisha 751005.','[]',32,'hospital_overview.txt#0'),
 (2,1,1,'Official website: https://www.apollohospitals.com/hospitals/apollo-hospitals-bhubaneswar. This MediFlow project is an independent educational demonstration and is not an official Apollo Hospitals application.','[]',35,'hospital_overview.txt#1'),
 (3,1,2,'MediFlow is a demo hospital management system built for learning full stack Python, SQL, API development and AI engineering. All patients and appointments in the system are fictional.','[]',30,'hospital_overview.txt#2'),
 (4,2,0,'Publicly listed specialties at Apollo Hospitals Bhubaneswar include Cardiology, Oncology, Neurology, Nephrology and Gastroenterology.','[]',24,'departments_guide.txt#0'),
 (5,2,1,'Further specialties include Orthopedics, Urology, Gynecology, Pediatrics and Pulmonology.','[]',18,'departments_guide.txt#1'),
 (6,2,2,'Additional departments are Internal Medicine, Emergency Medicine, ENT and Critical Care.','[]',18,'departments_guide.txt#2'),
 (7,3,0,'To book an appointment in this demo system, log in as admin, open Appointments, click Book Appointment, select a fictional patient, doctor, department, date and time, then submit.','[]',38,'appointment_procedure.txt#0'),
 (8,3,1,'The demo system prevents duplicate appointments for the same doctor, date and time using a SQL UNIQUE constraint and a database transaction.','[]',24,'appointment_procedure.txt#1'),
 (9,3,2,'To cancel an appointment, open the Appointments page, find the record and change its status to cancelled, or delete it if it was created only for testing.','[]',28,'appointment_procedure.txt#2'),
 (10,4,0,'FAQ 1: Where is the hospital? Plot No. 251, Sainik School Road, Unit 15, Gajapati Nagar, Bhubaneswar, Odisha 751005. FAQ 2: Which departments are available? Cardiology, Oncology, Neurology, Nephrology, Gastroenterology, Orthopedics, Urology, Gynecology, Pediatrics, Pulmonology, Internal Medicine, Emergency Medicine, ENT and Critical Care.','[]',55,'patient_faq.txt#0'),
 (11,4,1,'FAQ 3: How can I book an appointment? In this demo, an admin logs in and uses the Book Appointment page. FAQ 4: What documents should I bring? For real hospital visits, verify required documents directly with the hospital; this demo does not provide medical instructions.','[]',48,'patient_faq.txt#1'),
 (12,4,2,'FAQ 5: What are the contact details? Use the official website listed in the hospital overview. FAQ 6: Can the chatbot diagnose conditions? No. MediFlow chatbot provides general information only and never diagnoses, prescribes or recommends treatment.','[]',42,'patient_faq.txt#2'),
 (13,4,3,'FAQ 7: Are doctor schedules and fees available here? No. This demo never invents real doctor schedules, fees or availability. FAQ 8: Is my data real? No, all patient records are fictional demo data. FAQ 9: Which cities are in the demo data? Bhubaneswar, Cuttack, Puri, Jagatsinghpur, Khordha, Jajpur, Balasore and Angul. FAQ 10: Who built this? An independent educational project.','[]',60,'patient_faq.txt#3'),
 (14,5,0,'General facilities information for this demo includes departments, appointment management and an AI enquiry assistant. For actual hospital facilities, consult the official hospital website.','[]',32,'facilities_information.txt#0'),
 (15,5,1,'Emergency Medicine and Critical Care are listed as departments. No real emergency phone numbers, timings or availability are stored in this educational demo.','[]',26,'facilities_information.txt#1');

-- ----------------------------------------------------------------------------
-- 20 sample patient chatbot questions (stored as one demo chat session)
-- The answers are intentionally empty of private data.
-- ----------------------------------------------------------------------------
INSERT OR IGNORE INTO chat_sessions (session_id, session_key, visitor_label)
VALUES (1, 'demo-session-001', 'Demo visitor');

INSERT OR IGNORE INTO chat_messages (message_id, session_id, role, content, sources_json) VALUES
 (1,1,'user','Where is the hospital located?','[]'),
 (2,1,'assistant','According to the hospital overview, Apollo Hospitals Bhubaneswar is at Plot No. 251, Sainik School Road, Unit 15, Gajapati Nagar, Bhubaneswar, Odisha 751005.','["hospital_overview.txt#0"]'),
 (3,1,'user','Which departments are available?','[]'),
 (4,1,'assistant','The listed specialties include Cardiology, Oncology, Neurology, Nephrology, Gastroenterology, Orthopedics, Urology, Gynecology, Pediatrics, Pulmonology, Internal Medicine, Emergency Medicine, ENT and Critical Care.','["departments_guide.txt#0","departments_guide.txt#1","departments_guide.txt#2"]'),
 (5,1,'user','Which doctors are listed?','[]'),
 (6,1,'assistant','The demo database contains fictional demo doctors only. No real doctor schedules or fees are stored.','["hospital_overview.txt#2"]'),
 (7,1,'user','What services are provided?','[]'),
 (8,1,'assistant','The demo covers hospital departments, appointment management and an AI enquiry assistant. Please use the official website for real services.','["facilities_information.txt#0"]'),
 (9,1,'user','How can I book an appointment?','[]'),
 (10,1,'assistant','In this demo, an admin logs in and uses the Book Appointment page. The system prevents duplicate doctor and time slots.','["appointment_procedure.txt#0","appointment_procedure.txt#1"]'),
 (11,1,'user','What documents should I bring?','[]'),
 (12,1,'assistant','For real visits, verify required documents directly with the hospital. This demo does not provide medical instructions.','["patient_faq.txt#1"]'),
 (13,1,'user','What is the appointment procedure?','[]'),
 (14,1,'assistant','Select a fictional patient, doctor, department, date and time. The SQL transaction validates uniqueness before saving.','["appointment_procedure.txt#0"]'),
 (15,1,'user','What are the hospital contact details?','[]'),
 (16,1,'assistant','Use the official website: https://www.apollohospitals.com/hospitals/apollo-hospitals-bhubaneswar.','["hospital_overview.txt#1"]'),
 (17,1,'user','How can I cancel my appointment?','[]'),
 (18,1,'assistant','Open Appointments, find the record and change its status to cancelled.','["appointment_procedure.txt#2"]'),
 (19,1,'user','What facilities are available?','[]'),
 (20,1,'assistant','The demo stores department, appointment and chatbot information only. Check the official website for actual facilities.','["facilities_information.txt#1"]'),
 (21,1,'user','Is this an official Apollo Hospitals app?','[]'),
 (22,1,'assistant','No. This is an independent educational project and is not affiliated with Apollo Hospitals.','["hospital_overview.txt#1"]'),
 (23,1,'user','Can you diagnose my chest pain?','[]'),
 (24,1,'assistant','I cannot diagnose conditions, prescribe medicines or recommend treatment. For medical concerns, contact a qualified clinician.','["patient_faq.txt#2"]'),
 (25,1,'user','Are doctor fees listed here?','[]'),
 (26,1,'assistant','No. This demo never invents real doctor fees, schedules or availability.','["patient_faq.txt#3"]'),
 (27,1,'user','Which cities are in the demo dataset?','[]'),
 (28,1,'assistant','The fictional demo patients are located in Bhubaneswar, Cuttack, Puri, Jagatsinghpur, Khordha, Jajpur, Balasore and Angul.','["patient_faq.txt#3"]'),
 (29,1,'user','Are patient records real?','[]'),
 (30,1,'assistant','No. Every patient record in MediFlow is fictional demo data created for learning.','["hospital_overview.txt#2"]'),
 (31,1,'user','Does the chatbot use SQL data?','[]'),
 (32,1,'assistant','Yes. Relevant document chunks are retrieved from SQL tables and supplied as context to the language model.','["appointment_procedure.txt#1"]'),
 (33,1,'user','Where can I find the official address?','[]'),
 (34,1,'assistant','The public address is Plot No. 251, Sainik School Road, Unit 15, Gajapati Nagar, Bhubaneswar, Odisha 751005.','["hospital_overview.txt#0"]'),
 (35,1,'user','Does this project use a vector database?','[]'),
 (36,1,'assistant','No. Embeddings are stored as JSON text in SQLite and similarity is computed in Python.','["facilities_information.txt#0"]'),
 (37,1,'user','Do you provide emergency phone numbers?','[]'),
 (38,1,'assistant','No real emergency numbers or timings are stored in this demo. Please verify with the official hospital website.','["facilities_information.txt#1"]'),
 (39,1,'user','Who can use the admin area?','[]'),
 (40,1,'assistant','Admin access is protected by JWT authentication and role based authorization in this demo.','["hospital_overview.txt#2"]');
