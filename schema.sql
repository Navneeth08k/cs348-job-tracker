-- Job Application Tracker: database schema (SQLite)
-- Running this file drops and recreates every table.

DROP TABLE IF EXISTS ApplicationTags;
DROP TABLE IF EXISTS Applications;
DROP TABLE IF EXISTS Tags;
DROP TABLE IF EXISTS Statuses;
DROP TABLE IF EXISTS Companies;

-- Companies the user applies to (fills the Company dropdown).
CREATE TABLE Companies (
    company_id INTEGER PRIMARY KEY,
    name       TEXT    NOT NULL UNIQUE,
    industry   TEXT,
    location   TEXT
);

-- Stages an application can be in (fills the Status dropdown).
-- is_response = 1 means the company replied (used for the response rate).
CREATE TABLE Statuses (
    status_id   INTEGER PRIMARY KEY,
    name        TEXT    NOT NULL UNIQUE,
    sort_order  INTEGER NOT NULL,
    is_response INTEGER NOT NULL CHECK (is_response IN (0, 1))
);

-- Labels like "Referral" or "Backend" (fills the Tags checkboxes).
CREATE TABLE Tags (
    tag_id INTEGER PRIMARY KEY,
    name   TEXT    NOT NULL UNIQUE
);

-- Main table: one row per job application.
CREATE TABLE Applications (
    application_id INTEGER PRIMARY KEY,
    company_id     INTEGER NOT NULL,
    status_id      INTEGER NOT NULL,
    position_title TEXT    NOT NULL,
    date_applied   TEXT    NOT NULL,              -- 'YYYY-MM-DD'
    salary         INTEGER CHECK (salary >= 0),   -- USD per year, NULL if unknown
    notes          TEXT,
    FOREIGN KEY (company_id) REFERENCES Companies(company_id),
    FOREIGN KEY (status_id)  REFERENCES Statuses(status_id)
);

-- Supporting many-to-many table: which tags are on which application.
-- Deleting an application deletes its tag rows (ON DELETE CASCADE).
CREATE TABLE ApplicationTags (
    application_id INTEGER NOT NULL,
    tag_id         INTEGER NOT NULL,
    PRIMARY KEY (application_id, tag_id),
    FOREIGN KEY (application_id) REFERENCES Applications(application_id) ON DELETE CASCADE,
    FOREIGN KEY (tag_id)         REFERENCES Tags(tag_id)
);

-- Indexes for the report filters and the joins they need.
-- (The UNIQUE columns and the ApplicationTags primary key already get indexes automatically.)
CREATE INDEX idx_applications_date    ON Applications(date_applied);  -- report date range, list ordered by date
CREATE INDEX idx_applications_company ON Applications(company_id);    -- report company filter, join to Companies
CREATE INDEX idx_applications_status  ON Applications(status_id);     -- report status filter, join to Statuses
CREATE INDEX idx_applicationtags_tag  ON ApplicationTags(tag_id);     -- report tag filter
