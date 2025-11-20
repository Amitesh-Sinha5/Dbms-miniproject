-- SQL schema for the BookCircle application.
-- Add your tables, views, and seed data here.

CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    added_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
