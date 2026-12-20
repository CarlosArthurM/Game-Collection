
import threading
import customtkinter as ctk

from components.game_card import GameCard
from components.filter_search_field import FilterCombox
from components.search_field import SearchField
from components.game_details import GameDetails

from services.igdb_service import search_games
from utils.utils import destroy_widgets
from config import COLUMNS


class SearchPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent", corner_radius=10)

        self.current_page = 0
        self.current_name = ""
        self.current_platform = ""

        self.create_frame_top()

        self.frame_result = ctk.CTkScrollableFrame(self)
        self.frame_result.pack(padx=5, pady=5, fill="both", expand=True)

        self.create_frame_down()

        self._show_placeholder()

    def create_frame_top(self):
        self.frame_top = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_top.pack()

        self.search_field = SearchField(self.frame_top)
        self.search_field.bind("<Return>", lambda e: self.search_game())
        self.search_field.grid(row=0, column=0, padx=10)

        self.combox_filter = FilterCombox(self.frame_top)
        self.combox_filter.grid(row=0, column=1, padx=10)

    def create_frame_down(self):
        self.frame_pagination = ctk.CTkFrame(self, fg_color="transparent")

        self.btn_prev = ctk.CTkButton(
            self.frame_pagination,
            text="← Prev",
            fg_color="#50007E",
            hover_color="#370057",
            command=self._prev_page
        )
        self.btn_prev.pack(side="left", padx=5)

        self.btn_next = ctk.CTkButton(
            self.frame_pagination,
            text="Next →",
            fg_color="#50007E",
            hover_color="#370057",
            command=self._next_page
        )
        self.btn_next.pack(side="left", padx=5)

    def search_game(self):
        name = self.search_field.get()
        platform = self.combox_filter.get()

        if not name:
            return

        self.current_page = 0
        self.current_name = name
        self.current_platform = platform

        self.search_field.configure(state="disabled")

        thread = threading.Thread(
            target=self._search_thread,
            args=(name, platform, self.current_page),
            daemon=True
        )
        thread.start()

    def _search_thread(self, name: str, platform: str, page: int):
        offset = page * 40

        try:
            result = search_games(name, platform, offset)

            if not result:
                self.after(0, lambda: self._show_error("No results found..."))
                return

            self.after(0, lambda result=result: self._show_result(result))

        except Exception:
            self.after(
                0,
                lambda: self._show_error("Error while searching for games.")
            )

    def _show_error(self, message: str):
        destroy_widgets(self.frame_result)

        ctk.CTkLabel(
            self.frame_result,
            text=message,
            font=("Arial", 20, "bold"),
            text_color="#FF0000"
        ).pack(pady=300)

        self.search_field.configure(state="normal")

    def _show_placeholder(self):
        ctk.CTkLabel(
            self.frame_result,
            text="look for something...",
            font=("Arial", 20, "bold")
        ).pack(pady=300)

    def _show_result(self, result):
        destroy_widgets(self.frame_result)

        for i, game in enumerate(result):
            card = GameCard(
                self.frame_result,
                game,
                self.show_game_details
            )

            card.grid(
                row=i // COLUMNS,
                column=i % COLUMNS,
                padx=8,
                pady=8,
                sticky="nsew"
            )

        self.frame_pagination.pack(pady=(0, 10))

        self.btn_prev.configure(
            state="disabled" if self.current_page == 0 else "normal"
        )

        self.btn_next.configure(
            state="disabled" if len(result) < 40 else "normal"
        )

        self.search_field.configure(state="normal")

    def show_game_details(self, game):
        self.frame_top.pack_forget()
        self.frame_result.pack_forget()
        self.frame_pagination.pack_forget()

        self.game_details = GameDetails(
            self,
            game,
            on_back=self.back_to_search
        )
        self.game_details.pack(fill="both", expand=True, padx=10, pady=10)

    def back_to_search(self):
        self.frame_top.pack()
        self.frame_result.pack(padx=5, pady=5, fill="both", expand=True)
        self.frame_pagination.pack(pady=(0, 10))

    def _next_page(self):
        self.current_page += 1

        threading.Thread(
            target=self._search_thread,
            args=(
                self.current_name,
                self.current_platform,
                self.current_page
            ),
            daemon=True
        ).start()

    def _prev_page(self):
        if self.current_page <= 0:
            return

        self.current_page -= 1

        threading.Thread(
            target=self._search_thread,
            args=(
                self.current_name,
                self.current_platform,
                self.current_page
            ),
            daemon=True
        ).start()
