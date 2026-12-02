
from dotenv import load_dotenv
import os
import sys
from pathlib import Path


# Localiza a pasta do executável ou do projeto
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).resolve().parent


# Carrega o .env externo
load_dotenv(BASE_DIR / ".env")


ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
CLIENT_ID = os.getenv("CLIENT_ID")

BASE_URL = "https://api.igdb.com/v4"

COLUMNS = 3
