
import threading

import customtkinter as ctk
import requests

from PIL import Image
from io import BytesIO

from .list_selector_dialog import ListSelectorDialog

from database.game_list import add_game_to_list

from services.igdb_service import get_game_by_id


class GameDetails(ctk.CTkFrame):

    def __init__(self, parent, game, on_back):
        super().__init__(parent)

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self.full_game_data = None
        self.cover_image = None

        # Frame left
        self.frame_left = ctk.CTkFrame(
            self,
            width=250,
            fg_color="#1A1A2E"
        )

        self.frame_left.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=10,
            pady=10
        )

        self.frame_left.grid_propagate(False)

        self.cover_label = ctk.CTkLabel(
            self.frame_left,
            text="Loading...",
            width=230,
            height=320
        )

        self.cover_label.pack(
            padx=10,
            pady=(10, 5)
        )

        self.btn_add = ctk.CTkButton(
            self.frame_left,
            text="+ Add to list",
            fg_color="#50007E",
            hover_color="#370057",
            command=lambda: self._open_add_to_list(game),
            state="disabled"
        )

        self.btn_add.pack(
            padx=10,
            pady=5,
            fill="x"
        )

        # Frame right
        self.frame_right = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.frame_right.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(0, 10),
            pady=10
        )

        self.frame_right.columnconfigure(0, weight=1)

        # Name
        self.frame_name = ctk.CTkFrame(
            self.frame_right,
            fg_color="#1A1A2E",
            corner_radius=8
        )

        self.frame_name.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            self.frame_name,
            text="NAME",
            font=("Arial", 10),
            text_color="#7777AA"
        ).pack(anchor="w", padx=12, pady=(8, 0))

        self.label_name = ctk.CTkLabel(
            self.frame_name,
            text="...",
            font=("Arial", 18, "bold")
        )

        self.label_name.pack(anchor="w", padx=12, pady=(2, 8))

        # Rating
        self.frame_rating = ctk.CTkFrame(
            self.frame_right,
            fg_color="#1A1A2E",
            corner_radius=8
        )

        self.frame_rating.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            self.frame_rating,
            text="RATING",
            font=("Arial", 10),
            text_color="#7777AA"
        ).pack(anchor="w", padx=12, pady=(8, 0))

        self.label_rating = ctk.CTkLabel(
            self.frame_rating,
            text="...",
            font=("Arial", 15)
        )

        self.label_rating.pack(anchor="w", padx=12, pady=(2, 8))

        # Platforms
        self.frame_platforms = ctk.CTkFrame(
            self.frame_right,
            fg_color="#1A1A2E",
            corner_radius=8
        )

        self.frame_platforms.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            self.frame_platforms,
            text="PLATFORMS",
            font=("Arial", 10),
            text_color="#7777AA"
        ).pack(anchor="w", padx=12, pady=(8, 0))

        self.label_platforms = ctk.CTkLabel(
            self.frame_platforms,
            text="...",
            font=("Arial", 13),
            wraplength=400,
            justify="left"
        )

        self.label_platforms.pack(anchor="w", padx=12, pady=(2, 8))

        # Genres
        self.frame_genres = ctk.CTkFrame(
            self.frame_right,
            fg_color="#1A1A2E",
            corner_radius=8
        )

        self.frame_genres.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            self.frame_genres,
            text="GENRES",
            font=("Arial", 10),
            text_color="#7777AA"
        ).pack(anchor="w", padx=12, pady=(8, 0))

        self.label_genres = ctk.CTkLabel(
            self.frame_genres,
            text="...",
            font=("Arial", 13),
            wraplength=400,
            justify="left"
        )

        self.label_genres.pack(anchor="w", padx=12, pady=(2, 8))

        # Summary
        self.frame_summary = ctk.CTkScrollableFrame(
            self.frame_right,
            fg_color="#1A1A2E",
            corner_radius=8
        )

        self.frame_summary.pack(fill="both", expand=True)

        ctk.CTkLabel(
            self.frame_summary,
            text="SUMMARY",
            font=("Arial", 10),
            text_color="#7777AA"
        ).pack(anchor="w", padx=12, pady=(8, 0))

        self.label_summary = ctk.CTkLabel(
            self.frame_summary,
            text="...",
            font=("Arial", 12),
            wraplength=500,
            justify="left"
        )

        self.label_summary.pack(anchor="n", padx=12, pady=(2, 8))

        # Navigation
        self.on_back = on_back

        self.btn_back = ctk.CTkButton(
            self,
            text="← Back",
            command=self._back,
            fg_color="#50007E",
            hover_color="#370057"
        )

        self.btn_back.grid(
            row=1,
            column=0,
            columnspan=2,
            padx=10,
            pady=(0, 10)
        )

        # Load game data
        game_id = game.get("igdb_ID", game.get("id"))

        if game_id is None:
            self._show_error("Invalid game ID.")
            return

        threading.Thread(
            target=self._search_thread,
            args=(game_id,),
            daemon=True
        ).start()

        # Load initial cover, if available
        cover = game.get("cover")

        if isinstance(cover, dict):
            cover = cover.get("url")

        if cover:
            threading.Thread(
                target=self._load_cover,
                args=(cover,),
                daemon=True
            ).start()

    def _back(self):
        self.pack_forget()
        self.on_back()

    # Search game on IGDB
    def _search_thread(self, id_game):

        try:
            game = get_game_by_id(id_game)

            if not game:
                self.after(
                    0,
                    lambda: self._show_error("Game not found.")
                )
                return

            self.after(
                0,
                lambda: self._show_result(game)
            )

        except requests.RequestException as error:
            self.after(
                0,
                lambda msg=str(error): self._show_error(
                    f"Connection error: {msg}"
                )
            )

        except (ValueError, KeyError) as error:
            self.after(
                0,
                lambda msg=str(error): self._show_error(
                    f"Invalid API response: {msg}"
                )
            )

        except Exception as error:
            self.after(
                0,
                lambda msg=str(error): self._show_error(
                    f"Unexpected error: {msg}"
                )
            )

    # Display game data
    def _show_result(self, game):

        self.label_name.configure(
            text=game.get("name", "—")
        )

        rating = game.get("rating")

        rating_text = (
            f"⭐ {round(rating / 20, 1)}"
            if rating is not None
            else "No rating"
        )

        self.label_rating.configure(text=rating_text)

        self.label_platforms.configure(
            text=", ".join(
                p["name"] for p in game.get("platforms", [])
            ) or "No platforms available"
        )

        self.label_genres.configure(
            text=", ".join(
                g["name"] for g in game.get("genres", [])
            ) or "No genres available"
        )

        self.label_summary.configure(
            text=game.get("summary") or "No summary available."
        )

        cover = game.get("cover", {})

        cover_url = (
            cover.get("url", "")
            if isinstance(cover, dict)
            else ""
        )

        if cover_url:
            cover_url = cover_url.replace(
                "t_thumb",
                "t_cover_big"
            )

            threading.Thread(
                target=self._load_cover,
                args=(cover_url,),
                daemon=True
            ).start()

        # Store only the IGDB ID and API data in memory.
        # Nothing is inserted into a local games table.
        self.full_game_data = {
            "igdb_ID": game["id"],
            "name": game.get("name", ""),
            "cover": cover_url,
            "rating": round(rating / 20, 1) if rating is not None else 0,
            "platforms": game.get("platforms", []),
            "genres": game.get("genres", []),
            "summary": game.get("summary", "")
        }

        self.btn_add.configure(state="normal")

    # Load cover image
    def _load_cover(self, url):

        try:
            if url.startswith("//"):
                url = f"https:{url}"

            response = requests.get(url, timeout=20)
            response.raise_for_status()

            img = Image.open(
                BytesIO(response.content)
            ).convert("RGB")

            img = img.resize((230, 320))

            self.after(
                0,
                lambda: self._display_cover(img)
            )

        except Exception:
            try:
                self.after(
                    0,
                    lambda: self.cover_label.configure(
                        image=None,
                        text="No cover"
                    )
                )
            except Exception:
                pass

    def _display_cover(self, img):

        self.cover_image = ctk.CTkImage(
            light_image=img,
            dark_image=img,
            size=(230, 320)
        )

        self.cover_label.configure(
            image=self.cover_image,
            text=""
        )

    # Open list selector
    def _open_add_to_list(self, game):

        if not self.full_game_data:
            return

        ListSelectorDialog(
            self,
            self.full_game_data,
            self._add_to_list
        )

    # Add game to list
    def _add_to_list(self, game, list_id):

        game_id = game["igdb_ID"]

        added = add_game_to_list(
            game_id,
            list_id
        )

        self._show_alert(added)

    # Show error
    def _show_error(self, message):

        self.label_name.configure(text="Error")
        self.label_summary.configure(text=message)
        self.btn_add.configure(state="disabled")

    # Show alert
    def _show_alert(self, success: bool):

        message = (
            "Game added successfully!"
            if success
            else "Game already in this list!"
        )

        color = (
            "#1A6B1A"
            if success
            else "#8B0000"
        )

        alert = ctk.CTkLabel(
            self,
            text=message,
            fg_color=color,
            corner_radius=8
        )

        alert.grid(
            row=0,
            column=0,
            columnspan=2,
            padx=10,
            pady=(0, 5),
            sticky="ew"
        )

        self.after(2000, alert.destroy)
