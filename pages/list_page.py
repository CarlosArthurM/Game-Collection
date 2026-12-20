import customtkinter as ctk

from config import COLUMNS
from components.list_game_card import ListGameCard
from components.game_details import GameDetails
from services.list_service import get_lists, get_list_games, remove_game, ListServiceError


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

        lists = get_lists()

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

            try:
                games = get_list_games(list_id)
            except ListServiceError:
                ctk.CTkLabel(
                    frame,
                    text="Could not load games. Check your internet connection.",
                    text_color="red").pack(pady=20)
                continue

            if not games:
                ctk.CTkLabel(
                    frame,
                    text="No games yet",
                    text_color="gray"
                ).pack(pady=20)
                continue

            self._render_games(frame, games, list_id)


    def _render_games(self, frame, games, list_id):
        for i, game in enumerate(games):
            card = ListGameCard(frame, game, show_game_details=self._show_game_details, on_remove=lambda g=game, lid=list_id : self._remove_game(g, lid))

            card.grid(
                row = i // COLUMNS,
                column= i % COLUMNS,
                padx=8,
                pady=8,
                sticky="nsew"
            )

    def _remove_game(self,game, list_id):
        remove_game(game['game_id'], list_id)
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
