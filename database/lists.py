from database.connection import create_connection


def get_all_lists():
    with create_connection() as con:
        return con.execute(
            "SELECT id, name FROM game_list"
        ).fetchall()


def add_list(name):
    with create_connection() as con:
        con.execute(
            "INSERT INTO game_list (name) VALUES (?)",
            (name,)
        )


def remove_list(list_id):
    with create_connection() as con:
        con.execute(
            "DELETE FROM game_list WHERE id = ?",
            (list_id,)
        )


def rename_list(list_id, new_name):
    with create_connection() as con:
        con.execute(
            "UPDATE game_list SET name = ? WHERE id = ?",
            (new_name, list_id)
        )
