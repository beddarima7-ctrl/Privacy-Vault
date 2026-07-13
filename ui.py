import customtkinter as ctk
from login import LoginFrame


class App(ctk.CTk):

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("🔒 Privacy Vault - Secure Notes")
        self.geometry("900x700")
        self.minsize(900, 700)
        self.resizable(False, False)

        # أيقونة التطبيق
        try:
            self.iconbitmap("assets/logo.ico")
        except:
            pass

        self.show_splash_screen()

    # =====================================================
    # SPLASH SCREEN
    # =====================================================

    def show_splash_screen(self):

        splash = ctk.CTkFrame(self, fg_color="#1e1b4b")
        splash.pack(fill="both", expand=True)

        ctk.CTkLabel(
            splash,
            text="🔒",
            font=("Segoe UI", 60)
        ).pack(pady=(220, 10))

        ctk.CTkLabel(
            splash,
            text="Privacy Vault",
            font=("Segoe UI", 30, "bold"),
            text_color="white"
        ).pack(pady=5)

        ctk.CTkLabel(
            splash,
            text="Loading...",
            font=("Segoe UI", 14),
            text_color="#A78BFA"
        ).pack(pady=10)

        self.after(2000, lambda: self.finish_splash(splash))

    def finish_splash(self, splash):

        splash.destroy()

        LoginFrame(self)