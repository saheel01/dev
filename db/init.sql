-- DATA tier schema (Postgres).
-- The app also auto-creates this table via SQLAlchemy; this file is the raw-SQL
-- reference and is used to initialize the Postgres container in later days
-- (mounted into /docker-entrypoint-initdb.d).

CREATE TABLE IF NOT EXISTS entries (
    id         SERIAL PRIMARY KEY,
    name       VARCHAR(80)  NOT NULL,
    message    VARCHAR(280) NOT NULL,
    created_at TIMESTAMPTZ  DEFAULT now()
);

INSERT INTO entries (name, message)
SELECT 'Instructor', 'Welcome to the DevOps bootcamp guestbook!'
WHERE NOT EXISTS (SELECT 1 FROM entries);
