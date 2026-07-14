-- Schéma D1 : inscriptions Dunamis HolyDays 2026
CREATE TABLE IF NOT EXISTS registrations (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  nom        TEXT NOT NULL,
  telephone  TEXT NOT NULL,
  event      TEXT NOT NULL,
  message    TEXT,
  ip         TEXT
);
CREATE INDEX IF NOT EXISTS idx_registrations_event      ON registrations(event);
CREATE INDEX IF NOT EXISTS idx_registrations_created_at ON registrations(created_at);
