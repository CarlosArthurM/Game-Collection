import sqlite3

from database.connection import create_connection


def get_games_by_list(list_id):
    with create_connection() as con:
        return con.execute(
            """
            SELECT game_id
            FROM game_list_item
            WHERE fk_list = ?
            """,
            (list_id,)
        ).fetchall()


def add_game_to_list(game_id, list_id) -> bool:
    try:
        with create_connection() as con:
            con.execute(
                """
                INSERT INTO game_list_item (fk_list, game_id)
                VALUES (?, ?)
                """,
                (list_id, game_id)
            )

        return True

    except sqlite3.IntegrityError:
        return False


def remove_game_from_list(game_id, list_id):
    with create_connection() as con:
        con.execute(
            """
            DELETE FROM game_list_item
            WHERE game_id = ? AND fk_list = ?
            """,
            (game_id, list_id)
        )


def game_exists_in_list(game_id, list_id) -> bool:
    with create_connection() as con:
        result = con.execute(
            """
            SELECT 1
            FROM game_list_item
            WHERE game_id = ? AND fk_list = ?
            """,
            (game_id, list_id)
        ).fetchone()

        return result is not None
