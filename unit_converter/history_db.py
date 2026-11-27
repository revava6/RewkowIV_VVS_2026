import sqlite3
from contextlib import contextmanager
from pathlib import Path


class HistoryDB:
    def __init__(self, path=Path(__file__).with_name("history.sqlite3")):
        self.path = path
        with self._cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversions (
                    id INTEGER PRIMARY KEY,
                    category_id INTEGER NOT NULL REFERENCES categories(id),
                    input_value REAL NOT NULL,
                    source_unit TEXT NOT NULL,
                    target_unit TEXT NOT NULL,
                    precision INTEGER NOT NULL CHECK (precision BETWEEN 0 AND 6),
                    result REAL NOT NULL
                )
            """)

    @contextmanager
    def _cursor(self):
        connection = sqlite3.connect(self.path)
        try:
            cursor = connection.cursor()
            try:
                cursor.execute("PRAGMA foreign_keys = ON")
                with connection:
                    yield cursor
            finally:
                cursor.close()
        finally:
            connection.close()

    def add(self, category, value, source_unit, target_unit, precision, result):
        with self._cursor() as cursor:
            cursor.execute(
                "INSERT OR IGNORE INTO categories (name) VALUES (?)", (category,)
            )
            cursor.execute(
                "SELECT id FROM categories WHERE name = ?", (category,)
            )
            category_id = cursor.fetchone()[0]
            cursor.execute("""
                INSERT INTO conversions
                    (category_id, input_value, source_unit, target_unit, precision, result)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (category_id, value, source_unit, target_unit, precision, result))

    def load(self):
        with self._cursor() as cursor:
            cursor.execute("""
                SELECT categories.name, input_value, source_unit, target_unit,
                       precision, result
                FROM conversions
                JOIN categories ON conversions.category_id = categories.id
                ORDER BY conversions.id DESC
            """)
            return cursor.fetchall()

    def clear(self):
        with self._cursor() as cursor:
            cursor.execute("DELETE FROM conversions")
