import customtkinter as ctk
from login import LoginFrame


class App(ctk.CTk):

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("🔒 Privacy Vault - Secure Notes")
        self.geometry("700x700")
        self.minsize(900, 700)
        self.resizable(False, False)

        # أيقونة التطبيق
        try:
            self.iconbitmap("assets/icon.ico")
        except:
            pass

        LoginFrame(self)