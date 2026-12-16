-- SmartGrade AI — MySQL Schema
-- Run this script once to set up the database before starting the application.
--
-- Usage (MySQL CLI):
--   mysql -u root -p < schema.sql
-- Or paste each block into MySQL Workbench / phpMyAdmin.

-- ─────────────────────────────────────────
-- 1. Create and select the database
-- ─────────────────────────────────────────
CREATE DATABASE IF NOT EXISTS smartgradeai
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE smartgradeai;

-- ─────────────────────────────────────────
-- 2. users
--    Lecturer accounts are inserted manually by the administrator (see bottom).
--    Student accounts are created through the self-registration page.
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS user (
  id            INT            NOT NULL AUTO_INCREMENT,
  name          VARCHAR(100)   NOT NULL,
  username      VARCHAR(80)    NOT NULL,
  email         VARCHAR(120)   NOT NULL,
  password_hash VARCHAR(256)   NOT NULL,
  role          ENUM('lecturer','student') NOT NULL DEFAULT 'student',
  created_at    DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_user_username (username),
  UNIQUE KEY uq_user_email    (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────
-- 3. question_bank
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS question_bank (
  id               INT          NOT NULL AUTO_INCREMENT,
  chroma_id        VARCHAR(100),
  topic            VARCHAR(200) NOT NULL,
  subtopic         VARCHAR(200) NOT NULL,
  question_type    VARCHAR(20)  NOT NULL,
  question         TEXT         NOT NULL,
  reference_answer TEXT         NOT NULL,
  context          TEXT,
  created_at       DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_qb_chroma_id (chroma_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────
-- 4. assessments
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS assessment (
  id          INT          NOT NULL AUTO_INCREMENT,
  name        VARCHAR(200) NOT NULL,
  description TEXT,
  created_by  INT          NOT NULL,
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  CONSTRAINT fk_assessment_creator FOREIGN KEY (created_by) REFERENCES user (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────
-- 5. assessment_question  (junction: assessment ↔ question_bank)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS assessment_question (
  id                 INT   NOT NULL AUTO_INCREMENT,
  assessment_id      INT   NOT NULL,
  question_bank_id   INT   NOT NULL,
  max_marks          FLOAT NOT NULL DEFAULT 10,
  order_num          INT   NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  CONSTRAINT fk_aq_assessment FOREIGN KEY (assessment_id)    REFERENCES assessment   (id) ON DELETE CASCADE,
  CONSTRAINT fk_aq_question   FOREIGN KEY (question_bank_id) REFERENCES question_bank(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────
-- 6. submissions
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS submission (
  id               INT     NOT NULL AUTO_INCREMENT,
  assessment_id    INT     NOT NULL,
  student_id       INT     NOT NULL,
  total_score      FLOAT   NOT NULL DEFAULT 0,
  total_marks      FLOAT   NOT NULL DEFAULT 0,
  percentage       FLOAT   NOT NULL DEFAULT 0,
  overall_feedback TEXT,
  submitted_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  CONSTRAINT fk_sub_assessment FOREIGN KEY (assessment_id) REFERENCES assessment(id),
  CONSTRAINT fk_sub_student    FOREIGN KEY (student_id)    REFERENCES user(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────
-- 7. submission_answer  (one row per question per submission)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS submission_answer (
  id                     INT   NOT NULL AUTO_INCREMENT,
  submission_id          INT   NOT NULL,
  assessment_question_id INT   NOT NULL,
  student_answer         TEXT,
  similarity_score       FLOAT NOT NULL DEFAULT 0,
  marks_awarded          FLOAT NOT NULL DEFAULT 0,
  feedback               TEXT,
  PRIMARY KEY (id),
  CONSTRAINT fk_sa_submission FOREIGN KEY (submission_id)          REFERENCES submission         (id) ON DELETE CASCADE,
  CONSTRAINT fk_sa_aq         FOREIGN KEY (assessment_question_id) REFERENCES assessment_question(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────
-- 8. feedback_evaluation  (RAGAS evaluation store — not user-facing)
-- ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS feedback_evaluation (
  id                  INT          NOT NULL AUTO_INCREMENT,
  assessment_name     VARCHAR(200),
  topic               VARCHAR(200),
  subtopic            VARCHAR(200),
  question            TEXT,
  student_answer      TEXT,
  reference_answer    TEXT,
  retrieved_context   TEXT,
  explanation         TEXT,
  additional_learning TEXT,
  generated_feedback  TEXT,
  score               FLOAT,
  max_marks           FLOAT,
  timestamp           DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ─────────────────────────────────────────
-- 9. Add a lecturer account (administrator action)
--
--    STEP 1 — generate a password hash in Python:
--      python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YourPasswordHere'))"
--
--    STEP 2 — paste the printed hash below and uncomment the INSERT.
-- ─────────────────────────────────────────
-- INSERT INTO user (name, username, email, password_hash, role)
-- VALUES (
--   'Dr. Sarah Ahmed',
--   'dr_sarah',
--   'sarah@university.edu',
--   'pbkdf2:sha256:...',   -- paste your generated hash here
--   'lecturer'
-- );
