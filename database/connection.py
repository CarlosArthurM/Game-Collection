import sqlite3
from contextlib import contextmanager

DB = "database.db"


def create_connection():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    return con


@contextmanager
def get_connection():
    con = create_connection()

    try:
        with con:
            yield con
    finally:
        con.close()


def create_tables():
    with get_connection() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS game_list (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS game_list_item (
                fk_list INTEGER NOT NULL,
                game_id INTEGER NOT NULL,
                PRIMARY KEY (fk_list, game_id),
                FOREIGN KEY (fk_list) REFERENCES game_list(id) ON DELETE CASCADE
            )
        """)