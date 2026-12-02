import sqlite3

DB = "database.db"

def create_connection():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    return con

def create_tables():

    sql_create_table_game_list = """
        CREATE TABLE IF NOT EXISTS game_list (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    """

    sql_create_table_game_list_item = """
        CREATE TABLE IF NOT EXISTS game_list_item (
            fk_list INTEGER NOT NULL,
            game_id INTEGER NOT NULL,

            PRIMARY KEY (fk_list, game_id),

            FOREIGN KEY (fk_list)
                REFERENCES game_list(id)
                ON DELETE CASCADE
        )
    """

    with create_connection() as con:
        con.execute(sql_create_table_game_list)
        con.execute(sql_create_table_game_list_item)