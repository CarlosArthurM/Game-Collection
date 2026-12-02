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
