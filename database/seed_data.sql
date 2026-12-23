-- MediFlow seed data
-- Synthetic educational dataset for MediFlow.
-- All patient, doctor and appointment records below are FICTIONAL and generated
-- for educational/testing purposes only. They do not represent real individuals.
--
-- Hospital address/website are public reference information for
-- Apollo Hospitals, Bhubaneswar. This project is NOT an official Apollo app.
PRAGMA foreign_keys = ON;

INSERT OR IGNORE INTO admins (username, full_name, email, password_hash, role, is_active)
VALUES ('admin', 'MediFlow Administrator', 'admin@mediflow.local',
        '$2b$12$sM1Ax8uhu6won2jFkPtqze3TXlhm4vyXMfasCUxi2u1zc9ul1ehmW', 'admin', 1);

-- Departments (14)
INSERT OR IGNORE INTO departments (department_id, name, description) VALUES
 (1,'Cardiology','Heart and cardiovascular care.'),
 (2,'Oncology','Cancer screening, diagnosis and treatment information.'),
 (3,'Neurology','Brain, spine and nervous system care.'),
 (4,'Nephrology','Kidney care and dialysis-related information.'),
 (5,'Gastroenterology','Digestive system and liver care.'),
 (6,'Orthopedics','Bone, joint, spine and musculoskeletal care.'),
 (7,'Urology','Urinary tract and male health care.'),
 (8,'Gynecology','Women''s health and obstetrics services.'),
 (9,'Pediatrics','Child and adolescent health care.'),
 (10,'Pulmonology','Lung and respiratory care.'),
 (11,'Internal Medicine','General adult medicine and preventive care.'),
 (12,'Emergency Medicine','Emergency assessment and urgent care.'),
 (13,'ENT','Ear, nose and throat care.'),
 (14,'Critical Care','Intensive care and critical support services.');

-- Doctors (15 fictional)
INSERT OR IGNORE INTO doctors (doctor_id, full_name, department_id, qualification, experience_years, contact, availability_status, is_demo, source_reference) VALUES
 (1,'Dr. Sanjeev Kumar Mohanty',1,'MD, DM (Cardiology)',18,'9348201001','available',1,'Synthetic educational record'),
 (2,'Dr. Meera Krishnan Iyer',2,'MD, DM (Medical Oncology)',14,'9348201002','available',1,'Synthetic educational record'),
 (3,'Dr. Pranab Kumar Satpathy',3,'MD, DM (Neurology)',16,'9348201003','busy',1,'Synthetic educational record'),
 (4,'Dr. Rituparna Acharya',4,'MD, DM (Nephrology)',11,'9348201004','available',1,'Synthetic educational record'),
 (5,'Dr. Ashok Kumar Nanda',5,'MD, DM (Gastroenterology)',20,'9348201005','available',1,'Synthetic educational record'),
 (6,'Dr. Subrat Kumar Sahu',6,'MS (Orthopedics)',13,'9348201006','available',1,'Synthetic educational record'),
 (7,'Dr. Divya Ranjan Mishra',7,'MS, MCh (Urology)',9,'9348201007','available',1,'Synthetic educational record'),
 (8,'Dr. Sasmita Padhi',8,'MS (Obstetrics & Gynecology)',15,'9348201008','available',1,'Synthetic educational record'),
 (9,'Dr. Anil Kumar Behera',9,'MD (Pediatrics)',12,'9348201009','busy',1,'Synthetic educational record'),
 (10,'Dr. Neha Choudhury',10,'MD (Pulmonology)',10,'9348201010','available',1,'Synthetic educational record'),
 (11,'Dr. Rakesh Chandra Panda',11,'MD (Internal Medicine)',17,'9348201011','available',1,'Synthetic educational record'),
 (12,'Dr. Swarnalata Tripathy',12,'MD (Emergency Medicine)',8,'9348201012','available',1,'Synthetic educational record'),
 (13,'Dr. Amitabh Sekhar Das',13,'MS (ENT)',11,'9348201013','unavailable',1,'Synthetic educational record'),
 (14,'Dr. Jyotirmayee Rath',14,'MD (Anesthesiology & Critical Care)',13,'9348201014','available',1,'Synthetic educational record'),
 (15,'Dr. Manish Ranjan Patnaik',1,'MD (General Medicine), DM (Cardiology)',7,'9348201015','available',1,'Synthetic educational record');

-- Patients (30 fictional)
INSERT OR IGNORE INTO patients (patient_id, full_name, age, gender, phone, email, address, city, registration_date) VALUES
 (1,'Aarav Mohapatra',28,'Male','9348102001','aarav.mohapatra@example.com','Plot 12, Jayadev Vihar','Bhubaneswar','2026-10-02'),
 (2,'Ananya Mishra',34,'Female','9348102002','ananya.mishra@example.com','Nayapalli, Unit 8','Bhubaneswar','2026-10-03'),
 (3,'Rohan Dash',45,'Male','9348102003','rohan.dash@example.com','Badambadi Colony','Cuttack','2026-10-04'),
 (4,'Priyanka Sahoo',29,'Female','9348102004','priyanka.sahoo@example.com','Madhupatna','Cuttack','2026-10-05'),
 (5,'Satyajit Behera',52,'Male','9348102005','satyajit.behera@example.com','Buxi Bazaar','Cuttack','2026-10-06'),
 (6,'Swati Rout',23,'Female','9348102006','swati.rout@example.com','Khandagiri','Bhubaneswar','2026-10-07'),
 (7,'Manas Ranjan Nayak',39,'Male','9348102007','manas.nayak@example.com','VIP Road','Puri','2026-10-08'),
 (8,'Kavita Panda',31,'Female','9348102008','kavita.panda@example.com','Baliapanda','Puri','2026-10-09'),
 (9,'Debasis Jena',47,'Male','9348102009','debasis.jena@example.com','Tirtol Road','Jagatsinghpur','2026-10-10'),
 (10,'Lipsa Patra',26,'Female','9348102010','lipsa.patra@example.com','Markandapur','Jagatsinghpur','2026-10-11'),
 (11,'Bikash Swain',58,'Male','9348102011','bikash.swain@example.com','Jatni Main Road','Khordha','2026-10-12'),
 (12,'Sunita Mohanty',36,'Female','9348102012','sunita.mohanty@example.com','Tankapani Road','Khordha','2026-10-13'),
 (13,'Prakash Chandra Kar',61,'Male','9348102013','prakash.kar@example.com','Byasanagar','Jajpur','2026-10-14'),
 (14,'Rashmi Rekha Lenka',33,'Female','9348102014','rashmi.lenka@example.com','Vyasanagar','Jajpur','2026-10-15'),
 (15,'Sourav Kumar Barik',27,'Male','9348102015','sourav.barik@example.com','Remuna','Balasore','2026-10-16'),
 (16,'Mamata Tripathy',42,'Female','9348102016','mamata.tripathy@example.com','Sahadevkhunta','Balasore','2026-10-17'),
 (17,'Alok Pradhan',50,'Male','9348102017','alok.pradhan@example.com','Nalco Nagar','Angul','2026-10-18'),
 (18,'Pallavi Samal',24,'Female','9348102018','pallavi.samal@example.com','Hulurisingha','Angul','2026-10-19'),
 (19,'Chinmayee Biswal',38,'Female','9348102019','chinmayee.biswal@example.com','Patia','Bhubaneswar','2026-10-20'),
 (20,'Goutam Kumar Sethi',44,'Male','9348102020','goutam.sethi@example.com','Chandrasekharpur','Bhubaneswar','2026-10-21'),
 (21,'Smruti Ranjan Das',35,'Male','9348102021','smruti.das@example.com','Sailashree Vihar','Bhubaneswar','2026-10-22'),
 (22,'Ishita Nanda',22,'Female','9348102022','ishita.nanda@example.com','IRC Village','Bhubaneswar','2026-10-23'),
 (23,'Abinash Parida',49,'Male','9348102023','abinash.parida@example.com','College Square','Cuttack','2026-10-24'),
 (24,'Pooja Rani Hota',30,'Female','9348102024','pooja.hota@example.com','CDA Sector 7','Cuttack','2026-10-25'),
 (25,'Deepak Kumar Maharana',55,'Male','9348102025','deepak.maharana@example.com','Grand Road','Puri','2026-10-26'),
 (26,'Subhashree Acharya',28,'Female','9348102026','subhashree.acharya@example.com','Swargadwar','Puri','2026-10-27'),
 (27,'Rajesh Kumar Mallick',63,'Male','9348102027','rajesh.mallick@example.com','Paradeep Road','Jagatsinghpur','2026-10-28'),
 (28,'Namita Ojha',41,'Female','9348102028','namita.ojha@example.com','Banapur','Khordha','2026-10-29'),
 (29,'Himanshu Sekhar Bhoi',32,'Male','9348102029','himanshu.bhoi@example.com','Dharmasala','Jajpur','2026-10-30'),
 (30,'Sujata Priyadarshini',37,'Female','9348102030','sujata.priyadarshini@example.com','Fakir Mohan Nagar','Balasore','2026-10-31');

-- Appointments (50 fictional, unique doctor/date/time)
INSERT OR IGNORE INTO appointments (appointment_id, patient_id, doctor_id, department_id, appointment_date, appointment_time, reason, status) VALUES
 (1,1,1,1,'2026-12-18','09:00','Routine consultation','pending'),
 (2,2,2,2,'2026-12-18','09:30','Follow-up visit','confirmed'),
 (3,3,3,3,'2026-12-18','10:00','General check-up','completed'),
 (4,4,4,4,'2026-12-18','10:30','Report review','cancelled'),
 (5,5,5,5,'2026-12-18','11:00','Initial assessment','confirmed'),
 (6,6,6,6,'2026-12-18','11:30','Symptom discussion','pending'),
 (7,7,7,7,'2026-12-19','12:00','Preventive screening','completed'),
 (8,8,8,8,'2026-12-19','14:00','Post-treatment follow-up','confirmed'),
 (9,9,9,9,'2026-12-19','14:30','Second opinion','pending'),
 (10,10,10,10,'2026-12-19','15:00','Care plan review','completed'),
 (11,11,11,11,'2026-12-19','15:30','Routine consultation','pending'),
 (12,12,12,12,'2026-12-19','16:00','Follow-up visit','confirmed'),
 (13,13,13,13,'2026-12-20','09:00','General check-up','completed'),
 (14,14,14,14,'2026-12-20','09:30','Report review','cancelled'),
 (15,15,15,1,'2026-12-20','10:00','Initial assessment','confirmed'),
 (16,16,1,1,'2026-12-20','10:30','Symptom discussion','pending'),
 (17,17,2,2,'2026-12-20','11:00','Preventive screening','completed'),
 (18,18,3,3,'2026-12-20','11:30','Post-treatment follow-up','confirmed'),
 (19,19,4,4,'2026-12-21','12:00','Second opinion','pending'),
 (20,20,5,5,'2026-12-21','14:00','Care plan review','completed'),
 (21,21,6,6,'2026-12-21','14:30','Routine consultation','pending'),
 (22,22,7,7,'2026-12-21','15:00','Follow-up visit','confirmed'),
 (23,23,8,8,'2026-12-21','15:30','General check-up','completed'),
 (24,24,9,9,'2026-12-21','16:00','Report review','cancelled'),
 (25,25,10,10,'2026-12-22','09:00','Initial assessment','confirmed'),
 (26,26,11,11,'2026-12-22','09:30','Symptom discussion','pending'),
 (27,27,12,12,'2026-12-22','10:00','Preventive screening','completed'),
 (28,28,13,13,'2026-12-22','10:30','Post-treatment follow-up','confirmed'),
 (29,29,14,14,'2026-12-22','11:00','Second opinion','pending'),
 (30,30,15,1,'2026-12-22','11:30','Care plan review','completed'),
 (31,1,1,1,'2026-12-23','12:00','Routine consultation','pending'),
 (32,2,2,2,'2026-12-23','14:00','Follow-up visit','confirmed'),
 (33,3,3,3,'2026-12-23','14:30','General check-up','completed'),
 (34,4,4,4,'2026-12-23','15:00','Report review','cancelled'),
 (35,5,5,5,'2026-12-23','15:30','Initial assessment','confirmed'),
 (36,6,6,6,'2026-12-23','16:00','Symptom discussion','pending'),
 (37,7,7,7,'2026-12-24','09:00','Preventive screening','completed'),
 (38,8,8,8,'2026-12-24','09:30','Post-treatment follow-up','confirmed'),
 (39,9,9,9,'2026-12-24','10:00','Second opinion','pending'),
 (40,10,10,10,'2026-12-24','10:30','Care plan review','completed'),
 (41,11,11,11,'2026-12-24','11:00','Routine consultation','pending'),
 (42,12,12,12,'2026-12-24','11:30','Follow-up visit','confirmed'),
 (43,13,13,13,'2026-12-25','12:00','General check-up','completed'),
 (44,14,14,14,'2026-12-25','14:00','Report review','cancelled'),
 (45,15,15,1,'2026-12-25','14:30','Initial assessment','confirmed'),
 (46,16,1,1,'2026-12-25','15:00','Symptom discussion','pending'),
 (47,17,2,2,'2026-12-25','15:30','Preventive screening','completed'),
 (48,18,3,3,'2026-12-25','16:00','Post-treatment follow-up','confirmed'),
 (49,19,4,4,'2026-12-26','09:00','Second opinion','pending'),
 (50,20,5,5,'2026-12-26','09:30','Care plan review','completed');

-- Hospital knowledge documents (5)
INSERT OR IGNORE INTO documents
 (document_id, title, original_filename, stored_filename, file_path, file_type,
  file_size_bytes, description, processing_status, uploaded_by, chunk_count)
VALUES
 (1,'Hospital Overview','hospital_overview.txt','hospital_overview.txt','documents/hospital_overview.txt','txt',1200,'Public reference overview','ready',1,3),
 (2,'Departments Guide','departments_guide.txt','departments_guide.txt','documents/departments_guide.txt','txt',1100,'Specialty directory','ready',1,3),
 (3,'Appointment Procedure','appointment_procedure.txt','appointment_procedure.txt','documents/appointment_procedure.txt','txt',900,'Appointment guidance','ready',1,3),
 (4,'Patient FAQ','patient_faq.txt','patient_faq.txt','documents/patient_faq.txt','txt',1400,'Frequently asked questions','ready',1,4),
 (5,'Facilities Information','facilities_information.txt','facilities_information.txt','documents/facilities_information.txt','txt',900,'General facilities overview','ready',1,2);

INSERT OR IGNORE INTO document_chunks
 (chunk_id, document_id, chunk_index, content, embedding_json, token_count, source_reference)
VALUES
 (1,1,0,'Apollo Hospitals Bhubaneswar is located at Plot No. 251, Sainik School Road, Unit 15, Gajapati Nagar, Bhubaneswar, Odisha 751005.','[]',32,'hospital_overview.txt#0'),
 (2,1,1,'Official website: https://www.apollohospitals.com/hospitals/apollo-hospitals-bhubaneswar. MediFlow is an independent educational project and is not an official Apollo Hospitals application.','[]',34,'hospital_overview.txt#1'),
 (3,1,2,'MediFlow is a healthcare management demonstration for learning full-stack development. Patient, doctor and appointment records in this system are synthetic educational data.','[]',30,'hospital_overview.txt#2'),
 (4,2,0,'Publicly listed specialties include Cardiology, Oncology, Neurology, Nephrology and Gastroenterology.','[]',20,'departments_guide.txt#0'),
 (5,2,1,'Additional specialties include Orthopedics, Urology, Gynecology, Pediatrics and Pulmonology.','[]',18,'departments_guide.txt#1'),
 (6,2,2,'Other departments include Internal Medicine, Emergency Medicine, ENT and Critical Care. For the latest department details, verify with the official hospital website.','[]',30,'departments_guide.txt#2'),
 (7,3,0,'In MediFlow, an administrator can book an appointment by selecting a patient, doctor, department, date and time from the Appointments page.','[]',28,'appointment_procedure.txt#0'),
 (8,3,1,'The system prevents duplicate appointment slots for the same doctor, date and time using a SQL unique constraint and a database transaction.','[]',24,'appointment_procedure.txt#1'),
 (9,3,2,'To cancel an appointment, open Appointments and change the status to cancelled. For real hospital appointments, confirm the procedure with the hospital directly.','[]',28,'appointment_procedure.txt#2'),
 (10,4,0,'FAQ: Where is the hospital? Plot No. 251, Sainik School Road, Unit 15, Gajapati Nagar, Bhubaneswar, Odisha 751005. FAQ: Which departments are available? Cardiology, Oncology, Neurology, Nephrology, Gastroenterology, Orthopedics, Urology, Gynecology, Pediatrics, Pulmonology, Internal Medicine, Emergency Medicine, ENT and Critical Care.','[]',60,'patient_faq.txt#0'),
 (11,4,1,'FAQ: How can I book an appointment? In this demo, an administrator signs in and uses the Book Appointment page. For real appointments, use the official hospital channels. FAQ: What documents should I bring? Verify required documents directly with the hospital.','[]',48,'patient_faq.txt#1'),
 (12,4,2,'FAQ: Can the assistant diagnose conditions? No. The MediFlow assistant provides general information only and never diagnoses, prescribes or recommends treatment. FAQ: Are doctor schedules or fees shown? No. This project does not invent real schedules, fees or availability.','[]',48,'patient_faq.txt#2'),
 (13,4,3,'FAQ: Is this an official Apollo Hospitals app? No, it is an independent educational project. FAQ: Is patient data real? No, all patient and appointment records are synthetic educational data. FAQ: Which locations appear in sample records? Bhubaneswar, Cuttack, Puri, Jagatsinghpur, Khordha, Jajpur, Balasore and Angul.','[]',58,'patient_faq.txt#3'),
 (14,5,0,'General facilities information in this demo covers department listings, appointment management and an AI enquiry assistant. For actual hospital facilities and services, consult the official hospital website.','[]',34,'facilities_information.txt#0'),
 (15,5,1,'Emergency Medicine and Critical Care are listed as departments in the reference directory. No real emergency phone numbers, timings or live availability are stored in this educational project.','[]',30,'facilities_information.txt#1');

-- Sample chat session
INSERT OR IGNORE INTO chat_sessions (session_id, session_key, visitor_label)
VALUES (1, 'sample-session-001', 'Website visitor');

INSERT OR IGNORE INTO chat_messages (message_id, session_id, role, content, sources_json) VALUES
 (1,1,'user','Where is the hospital located?','[]'),
 (2,1,'assistant','Apollo Hospitals Bhubaneswar is located at Plot No. 251, Sainik School Road, Unit 15, Gajapati Nagar, Bhubaneswar, Odisha 751005.','["hospital_overview.txt#0"]'),
 (3,1,'user','Which departments are available?','[]'),
 (4,1,'assistant','The reference directory includes Cardiology, Oncology, Neurology, Nephrology, Gastroenterology, Orthopedics, Urology, Gynecology, Pediatrics, Pulmonology, Internal Medicine, Emergency Medicine, ENT and Critical Care.','["departments_guide.txt#0","departments_guide.txt#1","departments_guide.txt#2"]'),
 (5,1,'user','How can I book an appointment?','[]'),
 (6,1,'assistant','In MediFlow, an administrator signs in and uses the Book Appointment page to select a patient, doctor, department, date and time. For real hospital appointments, please use the official hospital channels.','["appointment_procedure.txt#0"]'),
 (7,1,'user','Can you diagnose my symptoms?','[]'),
 (8,1,'assistant','I cannot diagnose conditions, prescribe medicines, or recommend treatment. For medical concerns, please contact a qualified clinician or the hospital directly.','["patient_faq.txt#2"]'),
 (9,1,'user','What facilities are available?','[]'),
 (10,1,'assistant','This demo includes department listings, appointment management and an AI enquiry assistant. For actual facilities and services, please consult the official hospital website.','["facilities_information.txt#0"]'),
 (11,1,'user','Is this an official Apollo Hospitals app?','[]'),
 (12,1,'assistant','No. MediFlow is an independent educational project and is not affiliated with Apollo Hospitals.','["hospital_overview.txt#1"]');
