import customtkinter as ctk
import json
import os
from encryption import encrypt


USERS_FILE = "data/users.json"


class RegisterFrame(ctk.CTkFrame):

    def __init__(self, master, back_callback):
        super().__init__(master)

        self.master = master
        self.back_callback = back_callback

        self.pack(fill="both", expand=True)

        title = ctk.CTkLabel(
            self,
            text="📝 Create Account",
            font=("Arial", 28, "bold")
        )
        title.pack(pady=25)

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

        self.message = ctk.CTkLabel(self, text="")
        self.message.pack(pady=10)

        ctk.CTkButton(
            self,
            text="Create Account",
            command=self.register
        ).pack(pady=10)

        ctk.CTkButton(
            self,
            text="⬅ Back to Login",
            command=self.back
        ).pack(pady=5)

    def register(self):

        username = self.username.get().strip()
        password = self.password.get().strip()

        if username == "" or password == "":
            self.message.configure(text="Please fill all fields.")
            return

        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r", encoding="utf-8") as file:
                try:
                    users = json.load(file)
                except:
                    users = {}
        else:
            users = {}

        if username in users:
            self.message.configure(text="Username already exists.")
            return

        users[username] = encrypt(password)

        os.makedirs(os.path.dirname(USERS_FILE), exist_ok=True)

        with open(USERS_FILE, "w", encoding="utf-8") as file:
            json.dump(users, file, indent=4)

        self.message.configure(text="✅ Account created successfully!")

    def back(self):
        self.destroy()
        self.back_callback()