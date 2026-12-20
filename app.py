import customtkinter as ctk
from setuptools import command

from database.connection import create_tables
from pages.home import Home
from pages.search_page import SearchPage
from pages.list_page import ListPage
from components.sidebar import SideBar
from token_manager import ensure_token
from components.list_manager_dialog import ListManagerDialog

token = ensure_token()
ctk.set_appearance_mode("Dark")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry("1120x720")
        self.resizable(False, False)
        self.title("Game Collection")

        create_tables()

        self.sidebar = SideBar(self)
        self.sidebar.pack(side="left", fill="y", padx=10, pady=10)

        self.home = Home(self)
        self.search_page = SearchPage(self)
        self.list_page = ListPage(self)
        self.pages = [self.home, self.search_page, self.list_page]

        self.sidebar.btn_explore.configure(command=lambda: self.redirect_page(self.search_page))
        self.sidebar.btn_ManageList.configure(command=lambda: ListManagerDialog(self, on_close=self.list_page.render))
        self.sidebar.btn_list.configure(command=lambda: (self.list_page.render(), self.redirect_page(self.list_page)))

        self.redirect_page(self.home)

    def redirect_page(self, page):
        for p in self.pages:
            p.pack_forget()
        page.pack(fill="both", expand=True, padx=(0,10), pady=10)

app = App()
app.mainloop()
