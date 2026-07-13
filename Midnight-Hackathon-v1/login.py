import customtkinter as ctk
from notes import NotesFrame


class LoginFrame(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master)

        self.master = master

        self.pack(fill="both", expand=True)

        title = ctk.CTkLabel(
            self,
            text="🔒 Privacy Vault",
            font=("Arial", 28, "bold")
        )
        title.pack(pady=30)

        self.username = ctk.CTkEntry(
            self,
            placeholder_text="Username",
            width=300
        )
        self.username.pack(pady=10)

        self.password = ctk.CTkEntry(
            self,
            placeholder_text="Password",
            show="*",
            width=300
        )
        self.password.pack(pady=10)

        self.message = ctk.CTkLabel(
            self,
            text=""
        )
        self.message.pack(pady=10)

        login_button = ctk.CTkButton(
            self,
            text="Login",
            command=self.login
        )
        login_button.pack(pady=20)

    def login(self):

        user = self.username.get()
        password = self.password.get()

        if user == "rima" and password == "1234":

            self.destroy()

            NotesFrame(self.master)

        else:

            self.message.configure(
                text="❌ Wrong username or password."
            )