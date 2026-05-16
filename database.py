"""
Database helper module for Smart Timetable Optimization System.
Keeps all SQLite setup and common CRUD operations in one place.
"""

import sqlite3
from typing import Any, Dict, List, Optional


DB_NAME = "smart_timetable.db"


def get_connection() -> sqlite3.Connection:
    """Create and return a SQLite connection with dictionary-like rows."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    """Create all required tables if they do not exist, and migrate older DBs."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS teachers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            subject TEXT NOT NULL,
            year TEXT NOT NULL DEFAULT '2nd'
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            year TEXT NOT NULL DEFAULT '2nd',
            subject_type TEXT NOT NULL DEFAULT 'Theory',
            lectures_per_week INTEGER NOT NULL CHECK (lectures_per_week > 0),
            UNIQUE(name, year, subject_type)
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS classrooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_no TEXT NOT NULL UNIQUE,
            room_type TEXT NOT NULL DEFAULT 'Classroom'
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS timeslots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT NOT NULL,
            slot TEXT NOT NULL
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year TEXT NOT NULL,
            subject TEXT NOT NULL,
            subject_type TEXT NOT NULL,
            teacher TEXT NOT NULL,
            classroom TEXT NOT NULL,
            timeslot TEXT NOT NULL
        )
        """
    )

    # --- Lightweight migrations for existing databases (adds missing columns). ---
    def ensure_column(table: str, column: str, definition_sql: str) -> None:
        cursor.execute(f"PRAGMA table_info({table})")
        existing_cols = {row[1] for row in cursor.fetchall()}
        if column not in existing_cols:
            cursor.execute(f"ALTER TABLE {table} ADD COLUMN {definition_sql}")

    ensure_column("teachers", "year", "year TEXT NOT NULL DEFAULT '2nd'")
    ensure_column("subjects", "year", "year TEXT NOT NULL DEFAULT '2nd'")
    ensure_column("subjects", "subject_type", "subject_type TEXT NOT NULL DEFAULT 'Theory'")
    ensure_column("classrooms", "room_type", "room_type TEXT NOT NULL DEFAULT 'Classroom'")
    ensure_column("timetable", "year", "year TEXT NOT NULL DEFAULT '2nd'")
    ensure_column("timetable", "subject_type", "subject_type TEXT NOT NULL DEFAULT 'Theory'")

    conn.commit()
    conn.close()


def fetch_all(query: str, params: tuple = ()) -> List[Dict[str, Any]]:
    """Run a SELECT query and return all rows as dictionaries."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def execute_query(query: str, params: tuple = ()) -> None:
    """Run an INSERT/UPDATE/DELETE query."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    conn.commit()
    conn.close()


def fetch_one(query: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
    """Run a SELECT query and return one row as dictionary (or None)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params)
    row = cursor.fetchone()
    conn.close()
    return dict[str, Any](row) if row else None

