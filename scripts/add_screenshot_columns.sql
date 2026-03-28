-- Run once if `execution_logs` already existed before screenshot columns were added.
-- Safe to run on a fresh DB that already has these columns only if your MySQL version supports IF NOT EXISTS for columns (MySQL 8.0.29+); otherwise run manually or ignore duplicate errors.

ALTER TABLE execution_logs
  ADD COLUMN screenshot_blob LONGBLOB NULL,
  ADD COLUMN screenshot_url VARCHAR(1024) NULL;
