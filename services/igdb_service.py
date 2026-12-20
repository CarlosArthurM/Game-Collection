import requests

from config import BASE_URL, CLIENT_ID, ACCESS_TOKEN


def _get_headers():
    return {
        "Client-ID": CLIENT_ID,
        "Authorization": f"Bearer {ACCESS_TOKEN}"
    }


def get_game_by_id(game_id):
    response = requests.post(
        f"{BASE_URL}/games",
        headers=_get_headers(),
        data=f"""
            fields name, cover.url, rating,
            platforms.name, platforms.platform_logo.url,
            genres.name, summary;
            where id = {int(game_id)};
        """,
        timeout=20
    )

    response.raise_for_status()

    games = response.json()

    return games[0] if games else None


def get_games_by_ids(game_ids):
    if not game_ids:
        return []

    ids = [
        int(item[0] if isinstance(item, (tuple, list)) else item)
        for item in game_ids
    ]

    ids = list(dict.fromkeys(ids))

    ids_string = ", ".join(map(str, ids))

    response = requests.post(
        f"{BASE_URL}/games",
        headers=_get_headers(),
        data=f"""
            fields name, cover.url, rating,
            platforms.name, platforms.platform_logo.url,
            genres.name, summary;
            where id = ({ids_string});
        """,
        timeout=20
    )

    response.raise_for_status()

    return response.json()



def _get_platform_id(platform: str) -> str | None:
    match platform:
        case "PC":
            return "(6)"
        case "PlayStation":
            return "(7, 8, 9, 48, 167)"
        case "Xbox":
            return "(11, 12, 49, 169)"
        case "Nintendo":
            return "(130, 5, 41, 21, 4, 24, 20, 37)"
        case _:
            return None



def _format_games(games: list) -> list:
    return [
        {
            "igdb_ID" : game["id"],
            "name": game["name"],
            "cover": game.get("cover", {}).get("url", "").replace("t_thumb", "t_cover_big"),
            "rating": round(game.get("rating", 0) / 20, 1),
            "platforms": [
                {
                    "name": platform["name"]
                }
                for platform in game.get("platforms", [])
            ]
        }
        for game in games
    ]


def search_games(name: str, platform: str, offset: int = 0):
    platform_id = _get_platform_id(platform)

    platform_filter = f"& platforms = {platform_id}" if platform_id else ""

    response = requests.post(
        f"{BASE_URL}/games",
        headers=_get_headers(),
        data=f"""search "{name}";
        fields name, cover.url, rating, parent_game,
        game_type.type, platforms.name;
        where game_type = (0, 8, 9){platform_filter};
        limit 40;
        offset {offset};
""", timeout = 20)

    response.raise_for_status()

    games = response.json()

    return _format_games(games)
