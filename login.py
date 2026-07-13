import customtkinter as ctk

from users import login_user
from notes import NotesFrame
from register import RegisterFrame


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
            width=320
        )
        self.username.pack(pady=10)

        self.password = ctk.CTkEntry(
            self,
            placeholder_text="Password",
            show="*",
            width=320
        )
        self.password.pack(pady=10)

        self.show_password = ctk.CTkCheckBox(
            self,
            text="Show Password",
            command=self.toggle_password
        )
        self.show_password.pack()

        self.message = ctk.CTkLabel(
            self,
            text=""
        )
        self.message.pack(pady=10)

        ctk.CTkButton(
            self,
            text="Login",
            command=self.login
        ).pack(pady=10)

        ctk.CTkButton(
            self,
            text="Create Account",
            command=self.open_register
        ).pack(pady=5)

    def toggle_password(self):

        if self.show_password.get():
            self.password.configure(show="")
        else:
            self.password.configure(show="*")

    def login(self):

        username = self.username.get().strip()
        password = self.password.get().strip()

        success = login_user(username, password)

        if not success:
            self.message.configure(
                text="Wrong username or password."
            )
            return

        self.destroy()

        NotesFrame(
            self.master,
            username
        )

    def open_register(self):

        self.destroy()

        RegisterFrame(
            self.master,
            self.back_to_login
        )

    def back_to_login(self):

        LoginFrame(self.master)