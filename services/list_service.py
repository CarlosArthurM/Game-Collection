from database.lists import get_all_lists
from database.game_list import get_games_by_list, remove_game_from_list
from services.igdb_service import get_games_by_ids
import requests


class ListServiceError(Exception):
    pass

def get_lists():
    return get_all_lists()

def get_list_games(list_id):
    game_ids = get_games_by_list(list_id)

    if not game_ids:
        return []

    try:
        games = get_games_by_ids(game_ids)

    except requests.RequestException as error:
        raise ListServiceError(
            "Could not load games. Check your internet connection."
        )from error

    return [_format_game(game) for game in games]


def remove_game(game_id, list_id):
    remove_game_from_list(game_id, list_id)

def _format_game(game):
    return {
        "id": game["id"],
        "game_id": game["id"],
        "name": game.get("name", "Unknown"),
        "cover": game.get("cover", {}).get("url", "").replace(
            "t_thumb", "t_cover_big"
        ),
        "rating": round(game.get("rating", 0) / 20, 1),
        "platforms": [
            {
                "name": p["name"],
                "logo": p.get("platform_logo", {}).get("url", "").replace(
                    "t_thumb", "t_logo_med"
                )
            }
            for p in game.get("platforms", [])
        ],
        "genres": ", ".join(
            genre["name"] for genre in game.get("genres", [])
        ),
        "summary": game.get("summary", "")
    }