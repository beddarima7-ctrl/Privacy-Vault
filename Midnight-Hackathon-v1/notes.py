import customtkinter as ctk
from storage import save_note, load_notes, delete_notes


class NotesFrame(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master)

        self.pack(fill="both", expand=True, padx=20, pady=20)

        title = ctk.CTkLabel(
            self,
            text="🔒 Privacy Vault",
            font=("Arial", 24, "bold")
        )
        title.pack(pady=20)

        self.name_entry = ctk.CTkEntry(
            self,
            placeholder_text="Your Name",
            width=350
        )
        self.name_entry.pack(pady=10)

        self.note_box = ctk.CTkTextbox(
            self,
            width=450,
            height=180
        )
        self.note_box.pack(pady=10)

        self.save_button = ctk.CTkButton(
            self,
            text="💾 Save Note",
            command=self.save
        )
        self.save_button.pack(pady=5)

        self.view_button = ctk.CTkButton(
            self,
            text="📖 View Notes",
            command=self.view
        )
        self.view_button.pack(pady=5)

        self.delete_button = ctk.CTkButton(
            self,
            text="🗑 Delete Notes",
            fg_color="red",
            hover_color="darkred",
            command=self.delete
        )
        self.delete_button.pack(pady=5)

        self.output = ctk.CTkTextbox(
            self,
            width=450,
            height=180
        )
        self.output.pack(pady=20)

    def save(self):
        name = self.name_entry.get().strip()
        note = self.note_box.get("1.0", "end").strip()

        self.output.delete("1.0", "end")

        if not name:
            self.output.insert("1.0", "⚠ Please enter your name.")
            return

        if not note:
            self.output.insert("1.0", "⚠ Please write a note.")
            return

        save_note(name, note)

        self.note_box.delete("1.0", "end")

        self.output.insert("1.0", "✅ Note saved successfully!")

    def view(self):
        self.output.delete("1.0", "end")

        notes = load_notes()

        if notes == "":
            self.output.insert("1.0", "No notes found.")
        else:
            self.output.insert("1.0", notes)

    def delete(self):
        delete_notes()

        self.output.delete("1.0", "end")

        self.output.insert("1.0", "🗑 All notes deleted.")