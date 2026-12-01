
import customtkinter as ctk
import requests

from database.lists import get_all_lists
from database.game_list import get_games_by_list, remove_game_from_list
from services.igdb_service import get_games_by_ids
from config import COLUMNS
from components.list_game_card import ListGameCard
from components.game_details import GameDetails


class ListPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.tabview = ctk.CTkTabview(
            self,
            segmented_button_selected_color="#50007E",
            segmented_button_selected_hover_color="#3A005C",
            segmented_button_unselected_hover_color="#2A0040",
            corner_radius=10
        )

        self.tabview.grid(row=0, column=0, sticky="nsew")

        self.render()

    def render(self):
        for tab in self.tabview._tab_dict.copy():
            self.tabview.delete(tab)

        lists = get_all_lists()

        if not lists:
            self.tabview.add("No lists yet")
            return

        for list_id, list_name in lists:
            self.tabview.add(list_name)

            frame = ctk.CTkScrollableFrame(
                self.tabview.tab(list_name)
            )
            frame.pack(fill="both", expand=True, padx=5, pady=5)

            for c in range(COLUMNS):
                frame.columnconfigure(c, weight=1)

            # 1. Busca os IDs dos jogos no SQLite
            game_ids = get_games_by_list(list_id)

            if not game_ids:
                ctk.CTkLabel(
                    frame,
                    text="No games yet",
                    text_color="gray"
                ).pack(pady=20)
                continue

            try:
                # 2. Busca os dados completos na IGDB
                games = get_games_by_ids(game_ids)

            except requests.RequestException:
                ctk.CTkLabel(
                    frame,
                    text="Could not load games. Check your internet connection.",
                    text_color="red"
                ).pack(pady=20)
                continue

            if not games:
                ctk.CTkLabel(
                    frame,
                    text="No games found",
                    text_color="gray"
                ).pack(pady=20)
                continue

            # 3. Formata os dados e cria os cards
            for i, raw_game in enumerate(games):
                game = self._format_game(raw_game)

                card = ListGameCard(
                    frame,
                    game,
                    show_game_details=self._show_game_details,
                    on_remove=lambda g=game, lid=list_id: self._remove_game(g, lid)
                )

                card.grid(
                    row=i // COLUMNS,
                    column=i % COLUMNS,
                    padx=8,
                    pady=8,
                    sticky="nsew"
                )

    def _format_game(self, game):
        return {
            "id": game["id"],
            "igdb_ID": game["id"],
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

    def _remove_game(self, game, list_id):
        remove_game_from_list(game["igdb_ID"], list_id)
        self.render()

    def _show_game_details(self, game):
        self.tabview.grid_forget()

        self.game_details = GameDetails(
            self,
            game,
            on_back=self._back_to_list
        )

        self.game_details.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=10,
            pady=10
        )

    def _back_to_list(self):
        self.game_details.grid_forget()
        self.tabview.grid(row=0, column=0, sticky="nsew")
