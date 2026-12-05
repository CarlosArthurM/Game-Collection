import requests
from packaging.version import Version
from version import CURRENT_VERSION

def get_latest_version():
    try:
        response = requests.get("https://api.github.com/repos/CarlosArthurM/Game-Collection/releases", timeout=10)
        release = response.json()
        latest = release[0]
    except Exception as err:
        raise ('Ocorreu um erro: ' + err)
    return {
        "version": latest["tag_name"].lstrip("v"),
        "description": latest["body"],
        "url": latest["html_url"]
    }


def check_for_updates():
    latest = get_latest_version()

    current = Version(CURRENT_VERSION)
    available = Version(latest["version"])

    if available > current:
        return latest