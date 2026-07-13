import customtkinter as ctk
import tkinter as tk
from PIL import Image
from tkinter import messagebox, colorchooser, filedialog
from gradient_utils import make_gradient_image
from drawing_tool import DrawingWindow
import os
import shutil
import uuid
from datetime import datetime
from storage import (
    save_note,
    load_notes,
    delete_notes,
    delete_note,
    update_note,
    toggle_favorite,
    toggle_pin,
    load_favorites,
    get_statistics,
    get_note_image,
    restore_note,
    load_trash,
    empty_trash,
    is_locked,
    lock_note,
    unlock_note,
    remove_lock
)
from users import change_password

from search import search_notes
from export_pdf import export_notes

theme = "dark"


class NotesFrame(ctk.CTkFrame):

    def __init__(self, master, username):
        super().__init__(master)

        self.master = master
        self.username = username

        self.current_text_color = "#FFFFFF"

        self.attached_image = None

        self.sound_enabled = True

        self._notified_reminders = set()

        self.pack(fill="both", expand=True)

        # ================= MAIN =================

        main = ctk.CTkFrame(self)
        main.pack(fill="both", expand=True)

        # ================= SIDEBAR =================

        sidebar = ctk.CTkFrame(
            main,
            width=190,
            corner_radius=0
        )
        sidebar.pack(side="left", fill="y")

        self.sidebar_gradient = make_gradient_image(
            190, 700, "#1e1b4b", "#4c1d95", radius=0
        )

        sidebar_bg = ctk.CTkLabel(sidebar, image=self.sidebar_gradient, text="")
        sidebar_bg.place(x=0, y=0, relwidth=1, relheight=1)
        sidebar_bg.lower()

        ctk.CTkLabel(
            sidebar,
            text="🔒 Privacy Vault",
            font=("Segoe UI", 22, "bold"),
            text_color="white"
        ).pack(pady=(30, 25))

        ctk.CTkButton(
            sidebar,
            text="📖 View",
            width=150,
            fg_color="#4F46E5",
            hover_color="#4338CA",
            command=self.view
        ).pack(pady=6)

        ctk.CTkButton(
            sidebar,
            text="⭐ Favorites",
            width=150,
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            command=self.show_favorites
        ).pack(pady=6)

        ctk.CTkButton(
            sidebar,
            text="📄 Export PDF",
            width=150,
            fg_color="#8B5CF6",
            hover_color="#7C3AED",
            command=self.export_pdf
        ).pack(pady=6)

        ctk.CTkButton(
            sidebar,
            text="🌙 Dark / Light",
            width=150,
            fg_color="#6366F1",
            hover_color="#4F46E5",
            command=self.change_theme
        ).pack(pady=6)

        ctk.CTkButton(
            sidebar,
            text="🎨 Drawing Board",
            width=150,
            fg_color="#0EA5E9",
            hover_color="#0284C7",
            command=self.open_drawing_board
        ).pack(pady=6)

        ctk.CTkButton(
            sidebar,
            text="🗑️ Trash",
            width=150,
            fg_color="#78716C",
            hover_color="#57534E",
            command=self.show_trash
        ).pack(pady=6)

        self.sound_button = ctk.CTkButton(
            sidebar,
            text="🔊 Sound: On",
            width=150,
            fg_color="#0EA5E9",
            hover_color="#0284C7",
            command=self.toggle_sound
        )
        self.sound_button.pack(pady=6)

        ctk.CTkButton(
            sidebar,
            text="🔑 Change Password",
            width=150,
            fg_color="#4338CA",
            hover_color="#372E9E",
            command=self.open_change_password
        ).pack(pady=6)

        ctk.CTkButton(
            sidebar,
            text="🗑 Delete All",
            width=150,
            fg_color="#DB2777",
            hover_color="#BE185D",
            command=self.delete_all
        ).pack(pady=6)

        ctk.CTkButton(
            sidebar,
            text="🚪 Logout",
            width=150,
            fg_color="#4338CA",
            hover_color="#372E9E",
            command=self.logout
        ).pack(pady=(40, 10))

        # ================= RIGHT PANEL =================

        right = ctk.CTkScrollableFrame(main)
        right.pack(
            side="left",
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        # ================= LOGO =================

        try:
            logo_image = Image.open("assets/logo.png")

        except FileNotFoundError:
            logo_image = Image.new("RGBA", (130, 130), (76, 29, 149, 255))

        logo = ctk.CTkImage(
            light_image=logo_image,
            dark_image=logo_image,
            size=(130, 130)
        )

        logo_label = ctk.CTkLabel(
            right,
            image=logo,
            text=""
        )

        logo_label.pack(pady=(10, 5))

        # ================= TITLE =================

        title = ctk.CTkLabel(
            right,
            text=f"Welcome, {username}",
            font=("Segoe UI", 36, "bold")
        )

        title.pack(pady=10)

        ctk.CTkLabel(
            right,
            text="🔐 Your secure place for private notes",
            font=("Segoe UI", 16),
            text_color="gray"
        ).pack(pady=(0, 20))

        # ================= DASHBOARD =================

        stats = get_statistics(self.username)

        dashboard = ctk.CTkFrame(
            right,
            fg_color="transparent"
        )

        dashboard.pack(fill="x", pady=(5, 20))

        dashboard.grid_columnconfigure((0, 1, 2), weight=1)

        # ---- Total Notes card ----

        notes_card = ctk.CTkFrame(
            dashboard,
            fg_color="transparent",
            width=145,
            height=125,
            corner_radius=15
        )
        notes_card.grid(row=0, column=0, padx=8, sticky="nsew")
        notes_card.grid_propagate(False)

        self.notes_card_gradient = make_gradient_image(
            145, 125, "#312e81", "#5b21b6", radius=15
        )

        notes_bg = ctk.CTkLabel(notes_card, image=self.notes_card_gradient, text="")
        notes_bg.place(x=0, y=0, relwidth=1, relheight=1)
        notes_bg.lower()

        ctk.CTkLabel(
            notes_card,
            text="📝",
            font=("Segoe UI", 26),
            text_color="white"
        ).pack(pady=(18, 0))

        self.total_notes_value = ctk.CTkLabel(
            notes_card,
            text=str(stats['total']),
            font=("Segoe UI", 26, "bold"),
            text_color="white"
        )
        self.total_notes_value.pack()

        ctk.CTkLabel(
            notes_card,
            text="Total Notes",
            font=("Segoe UI", 12),
            text_color="#D1D5DB"
        ).pack(pady=(0, 18))

        # ---- Favorites card ----

        favorites_card = ctk.CTkFrame(
            dashboard,
            fg_color="transparent",
            width=145,
            height=125,
            corner_radius=15
        )
        favorites_card.grid(row=0, column=1, padx=8, sticky="nsew")
        favorites_card.grid_propagate(False)

        self.favorites_card_gradient = make_gradient_image(
            145, 125, "#4c1d95", "#7c3aed", radius=15
        )

        favorites_bg = ctk.CTkLabel(favorites_card, image=self.favorites_card_gradient, text="")
        favorites_bg.place(x=0, y=0, relwidth=1, relheight=1)
        favorites_bg.lower()

        ctk.CTkLabel(
            favorites_card,
            text="⭐",
            font=("Segoe UI", 26),
            text_color="white"
        ).pack(pady=(18, 0))

        self.favorites_value = ctk.CTkLabel(
            favorites_card,
            text=str(stats['favorites']),
            font=("Segoe UI", 26, "bold"),
            text_color="white"
        )
        self.favorites_value.pack()

        ctk.CTkLabel(
            favorites_card,
            text="Favorites",
            font=("Segoe UI", 12),
            text_color="#D1D5DB"
        ).pack(pady=(0, 18))

        # ---- Last Note card ----

        last_note_card = ctk.CTkFrame(
            dashboard,
            fg_color="transparent",
            width=145,
            height=125,
            corner_radius=15
        )
        last_note_card.grid(row=0, column=2, padx=8, sticky="nsew")
        last_note_card.grid_propagate(False)

        self.last_note_card_gradient = make_gradient_image(
            145, 125, "#5b21b6", "#9333ea", radius=15
        )

        last_note_bg = ctk.CTkLabel(last_note_card, image=self.last_note_card_gradient, text="")
        last_note_bg.place(x=0, y=0, relwidth=1, relheight=1)
        last_note_bg.lower()

        ctk.CTkLabel(
            last_note_card,
            text="📅",
            font=("Segoe UI", 26),
            text_color="white"
        ).pack(pady=(18, 0))

        self.last_note_value = ctk.CTkLabel(
            last_note_card,
            text=str(stats['last_date']),
            font=("Segoe UI", 26, "bold"),
            text_color="white"
        )
        self.last_note_value.pack()

        ctk.CTkLabel(
            last_note_card,
            text="Last Note",
            font=("Segoe UI", 12),
            text_color="#D1D5DB"
        ).pack(pady=(0, 18))

        # ================= SEARCH =================

        search_frame = ctk.CTkFrame(right)
        search_frame.pack(fill="x", pady=10)

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Search your notes...",
            width=350
        )

        self.search_entry.pack(
            side="left",
            padx=10,
            pady=10
        )

        ctk.CTkButton(
            search_frame,
            text="🔍 Search",
            command=self.search,
            fg_color="#6366F1",
            hover_color="#4F46E5",
            corner_radius=10
        ).pack(side="left", padx=5)

        # ================= NOTE =================

        # ================= NOTE AREA =================

        note_frame = ctk.CTkFrame(
            right,
            corner_radius=15
        )

        note_frame.pack(
            fill="x",
            pady=10
        )

        ctk.CTkLabel(
            note_frame,
            text="📝 Write a secure note",
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 5))

        self.note_box = ctk.CTkTextbox(
            note_frame,
            height=170,
            corner_radius=10
        )

        self.note_box.pack(
            fill="x",
            padx=15,
            pady=(0, 15)
        )

        # ================= CATEGORY =================

        self.category_menu = ctk.CTkOptionMenu(
            right,
            values=[
                "General",
                "Study",
                "Work",
                "Personal",
                "Ideas"
            ]
        )

        self.category_menu.set("General")
        self.category_menu.pack(pady=(0, 10))

        # ================= WORD COUNTER =================

        self.counter = ctk.CTkLabel(
            right,
            text="Words: 0    Characters: 0",
            font=("Segoe UI", 12)
        )

        self.counter.pack(pady=(0, 10))

        self.note_box.bind(
            "<KeyRelease>",
            self.update_counter
        )        
        # ================= BUTTONS =================

        buttons = ctk.CTkFrame(right)
        buttons.pack(pady=10)

        ctk.CTkButton(
            buttons,
            text="💾 Save",
            command=self.save,
            fg_color="#4F46E5",
            hover_color="#4338CA",
            corner_radius=10,
            height=40
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="📖 View",
            command=self.view,
            fg_color="#6366F1",
            hover_color="#4F46E5",
            corner_radius=10,
            height=40
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="📄 Export PDF",
            command=self.export_pdf,
            fg_color="#8B5CF6",
            hover_color="#7C3AED",
            corner_radius=10,
            height=40
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="🎨 Text Color",
            command=self.choose_text_color,
            fg_color="#F59E0B",
            hover_color="#D97706",
            corner_radius=10,
            height=40
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons,
            text="🖼 Insert Image",
            command=self.insert_image,
            fg_color="#EC4899",
            hover_color="#DB2777",
            corner_radius=10,
            height=40
        ).pack(side="left", padx=5)

        self.attached_image_label = ctk.CTkLabel(
            right,
            text="",
            font=("Segoe UI", 12),
            text_color="#D1D5DB"
        )
        self.attached_image_label.pack(pady=(0, 5))

        # ================= REMINDER =================

        reminder_frame = ctk.CTkFrame(right)
        reminder_frame.pack(pady=(0, 10))

        ctk.CTkLabel(
            reminder_frame,
            text="⏰ Reminder (optional):"
        ).pack(side="left", padx=(5, 5))

        self.reminder_entry = ctk.CTkEntry(
            reminder_frame,
            placeholder_text="dd/mm/yyyy HH:MM",
            width=180
        )
        self.reminder_entry.pack(side="left", padx=5)

        # ================= UPDATE =================

        update = ctk.CTkFrame(right)
        update.pack(pady=10)

        self.note_id_entry = ctk.CTkEntry(
            update,
            placeholder_text="Note ID",
            width=90
        )
        self.note_id_entry.pack(side="left", padx=5)

        self.new_note_entry = ctk.CTkEntry(
            update,
            placeholder_text="New Note",
            width=300
        )
        self.new_note_entry.pack(side="left", padx=5)

        ctk.CTkButton(
            update,
            text="✏ Update",
            command=self.update,
            fg_color="#4F46E5",
            hover_color="#4338CA",
            corner_radius=10
        ).pack(side="left", padx=5)

        # ================= FAVORITE =================

        favorite = ctk.CTkFrame(right)
        favorite.pack(pady=10)

        self.favorite_id_entry = ctk.CTkEntry(
            favorite,
            placeholder_text="Note ID",
            width=90
        )
        self.favorite_id_entry.pack(side="left", padx=5)

        ctk.CTkButton(
            favorite,
            text="⭐ Favorite",
            command=self.favorite,
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            corner_radius=10
        ).pack(side="left", padx=5)

        # ================= PIN =================

        pin_frame = ctk.CTkFrame(right)
        pin_frame.pack(pady=10)

        self.pin_id_entry = ctk.CTkEntry(
            pin_frame,
            placeholder_text="Note ID",
            width=90
        )
        self.pin_id_entry.pack(side="left", padx=5)

        ctk.CTkButton(
            pin_frame,
            text="📌 Pin / Unpin",
            command=self.pin,
            fg_color="#F59E0B",
            hover_color="#D97706",
            corner_radius=10
        ).pack(side="left", padx=5)

        # ================= RESTORE =================

        restore_frame = ctk.CTkFrame(right)
        restore_frame.pack(pady=10)

        self.restore_id_entry = ctk.CTkEntry(
            restore_frame,
            placeholder_text="Note ID",
            width=90
        )
        self.restore_id_entry.pack(side="left", padx=5)

        ctk.CTkButton(
            restore_frame,
            text="♻️ Restore from Trash",
            command=self.restore,
            fg_color="#78716C",
            hover_color="#57534E",
            corner_radius=10
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            restore_frame,
            text="🔥 Empty Trash",
            command=self.empty_trash_action,
            fg_color="#DB2777",
            hover_color="#BE185D",
            corner_radius=10
        ).pack(side="left", padx=5)

        # ================= LOCK NOTE =================

        lock_frame = ctk.CTkFrame(right)
        lock_frame.pack(pady=10)

        self.lock_id_entry = ctk.CTkEntry(
            lock_frame,
            placeholder_text="Note ID",
            width=80
        )
        self.lock_id_entry.pack(side="left", padx=5)

        self.lock_password_entry = ctk.CTkEntry(
            lock_frame,
            placeholder_text="Note password",
            show="*",
            width=130
        )
        self.lock_password_entry.pack(side="left", padx=5)

        ctk.CTkButton(
            lock_frame,
            text="🔒 Lock",
            command=self.lock_selected_note,
            fg_color="#4338CA",
            hover_color="#372E9E",
            corner_radius=10,
            width=70
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            lock_frame,
            text="🔓 Unlock",
            command=self.unlock_selected_note,
            fg_color="#6366F1",
            hover_color="#4F46E5",
            corner_radius=10,
            width=80
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            lock_frame,
            text="🗝️ Remove Lock",
            command=self.remove_selected_lock,
            fg_color="#78716C",
            hover_color="#57534E",
            corner_radius=10,
            width=110
        ).pack(side="left", padx=5)

        # ================= DELETE =================

        delete = ctk.CTkFrame(right)
        delete.pack(pady=10)

        self.delete_id_entry = ctk.CTkEntry(
            delete,
            placeholder_text="Note ID",
            width=90
        )
        self.delete_id_entry.pack(side="left", padx=5)

        ctk.CTkButton(
            delete,
            text="🗑 Delete Note",
            fg_color="#DB2777",
            hover_color="#BE185D",
            corner_radius=10,
            command=self.delete_one
        ).pack(side="left", padx=5)

        # ================= VIEW IMAGE =================

        view_image_frame = ctk.CTkFrame(right)
        view_image_frame.pack(pady=10)

        self.view_image_id_entry = ctk.CTkEntry(
            view_image_frame,
            placeholder_text="Note ID",
            width=90
        )
        self.view_image_id_entry.pack(side="left", padx=5)

        ctk.CTkButton(
            view_image_frame,
            text="🖼 View Image",
            fg_color="#EC4899",
            hover_color="#DB2777",
            corner_radius=10,
            command=self.view_image
        ).pack(side="left", padx=5)

        # ================= OUTPUT =================

        self.output = ctk.CTkTextbox(
            right,
            width=650,
            height=220
        )

        self.output.pack(
            fill="both",
            expand=True,
            pady=15
        )

        # ================= STATUS BAR =================

        self.status = ctk.CTkLabel(
            self,
            text="🟢 Ready",
            height=30,
            anchor="w",
            padx=15,
            font=("Segoe UI", 13)
        )

        self.status.pack(
            side="bottom",
            fill="x"
        )

        # ================= FOOTER =================

        footer = ctk.CTkLabel(
            self,
            text="Privacy Vault © 2026 | Built for Midnight Hackathon",
            font=("Segoe UI", 11),
            text_color="gray"
        )

        footer.pack(
            side="bottom",
            pady=(0, 5)
        )

        # Start the periodic reminder check loop
        self.after(2000, self.check_reminders)

        # Start the autosave loop (checks every 30 seconds)
        self.after(30000, self.autosave)

        self.create_menu()
        self.bind_shortcuts()

    # =====================================================
    # REFRESH STATISTICS
    # =====================================================

    def refresh_statistics(self):

        stats = get_statistics(self.username)

        self.total_notes_value.configure(text=str(stats['total']))
        self.favorites_value.configure(text=str(stats['favorites']))
        self.last_note_value.configure(text=str(stats['last_date']))

    # =====================================================
    # SET STATUS
    # =====================================================

    def set_status(self, message):

        self.status.configure(text=message)

    # =====================================================
    # WORD COUNTER
    # =====================================================

    def update_counter(self, event=None):

        text = self.note_box.get("1.0", "end-1c")

        words = len(text.split())
        characters = len(text)

        self.counter.configure(
            text=f"Words: {words}    Characters: {characters}"
        )

    # =====================================================
    # SAVE
    # =====================================================

    def save(self):

        note = self.note_box.get("1.0", "end").strip()

        self.output.delete("1.0", "end")

        if note == "":
            self.output.insert("1.0", "Please write a note.")
            return

        reminder_text = self.reminder_entry.get().strip()

        if reminder_text != "":
            try:
                datetime.strptime(reminder_text, "%d/%m/%Y %H:%M")
            except ValueError:
                self.output.insert(
                    "1.0",
                    "❌ Invalid reminder format. Use dd/mm/yyyy HH:MM."
                )
                self.set_status("❌ Invalid reminder format")
                return
        else:
            reminder_text = None

        save_note(
            self.username,
            note,
            self.category_menu.get(),
            self.attached_image,
            reminder_text
        )

        self.note_box.delete("1.0", "end")

        self.attached_image = None
        self.attached_image_label.configure(text="")

        self.reminder_entry.delete(0, "end")

        self.refresh_statistics()

        self.update_counter()

        self.output.insert(
            "1.0",
            "✅ Note saved successfully!"
        )

        self.set_status("✅ Note saved successfully")

        self.play_sound()

    # =====================================================
    # VIEW
    # =====================================================

    def view(self):

        self.output.delete("1.0", "end")

        self.output.insert(
            "1.0",
            load_notes(self.username)
        )

        self.set_status("📖 Notes loaded")

    # =====================================================
    # SEARCH
    # =====================================================

    def search(self):

        keyword = self.search_entry.get().strip()

        self.output.delete("1.0", "end")

        if keyword == "":
            self.output.insert(
                "1.0",
                "Please enter a keyword."
            )
            return

        results = search_notes(
            load_notes(self.username),
            keyword
        )

        if results.strip() == "" or results == "No notes yet.":
            self.output.insert(
                "1.0",
                f"🔍 No notes found for \"{keyword}\"."
            )
            self.set_status("🔍 No results found")
            return

        self.output.insert("1.0", results)

        self.set_status("🔍 Search completed")
    # =====================================================
    # UPDATE
    # =====================================================

    def update(self):

        self.output.delete("1.0", "end")

        try:
            note_id = int(self.note_id_entry.get())

        except ValueError:
            self.output.insert("1.0", "Invalid ID.")
            self.set_status("❌ Invalid ID")
            return

        new_note = self.new_note_entry.get().strip()

        if new_note == "":
            self.output.insert("1.0", "Please write the new note.")
            return

        success = update_note(
            self.username,
            note_id,
            new_note
        )

        if success:

            self.refresh_statistics()

            self.output.insert(
                "1.0",
                "✅ Note updated successfully!"
            )

            self.set_status("✅ Note updated successfully")

        else:

            self.output.insert(
                "1.0",
                "❌ Note not found."
            )

            self.set_status("❌ Note not found")

    # =====================================================
    # FAVORITE
    # =====================================================

    def favorite(self):

        self.output.delete("1.0", "end")

        try:
            note_id = int(self.favorite_id_entry.get())

        except ValueError:
            self.output.insert("1.0", "Invalid ID.")
            self.set_status("❌ Invalid ID")
            return

        success = toggle_favorite(
            self.username,
            note_id
        )

        if success:

            self.refresh_statistics()

            self.output.insert(
                "1.0",
                "⭐ Favorite updated."
            )

            self.set_status("⭐ Favorite updated")

            self.play_sound()

        else:

            self.output.insert(
                "1.0",
                "❌ Note not found."
            )

            self.set_status("❌ Note not found")

    # =====================================================
    # PIN
    # =====================================================

    def pin(self):

        self.output.delete("1.0", "end")

        try:
            note_id = int(self.pin_id_entry.get())

        except ValueError:
            self.output.insert("1.0", "Invalid ID.")
            self.set_status("❌ Invalid ID")
            return

        success = toggle_pin(
            self.username,
            note_id
        )

        if success:

            self.output.insert(
                "1.0",
                "📌 Pin status updated."
            )

            self.set_status("📌 Pin status updated")

            self.play_sound()

        else:

            self.output.insert(
                "1.0",
                "❌ Note not found."
            )

            self.set_status("❌ Note not found")

    # =====================================================
    # SHOW FAVORITES
    # =====================================================

    def show_favorites(self):

        self.output.delete("1.0", "end")

        self.output.insert(
            "1.0",
            load_favorites(self.username)
        )

        self.set_status("⭐ Favorites loaded")

    # =====================================================
    # DELETE ONE
    # =====================================================

    def delete_one(self):

        self.output.delete("1.0", "end")

        try:
            note_id = int(self.delete_id_entry.get())

        except ValueError:
            self.output.insert("1.0", "Invalid ID.")
            self.set_status("❌ Invalid ID")
            return

        success = delete_note(
            self.username,
            note_id
        )

        if success:

            self.refresh_statistics()

            self.output.insert(
                "1.0",
                "🗑 Note moved to Trash."
            )

            self.set_status("🗑 Note moved to Trash")

            self.play_sound()

        else:

            self.output.insert(
                "1.0",
                "❌ Note not found."
            )

            self.set_status("❌ Note not found")

    # =====================================================
    # DELETE ALL
    # =====================================================

    def delete_all(self):

        answer = messagebox.askyesno(
            "Delete All",
            "Are you sure you want to delete all your notes?"
        )

        if not answer:
            return

        delete_notes(self.username)

        self.refresh_statistics()

        self.output.delete("1.0", "end")
        self.output.insert(
            "1.0",
            "🗑 All notes deleted."
        )

        self.set_status("🗑 All notes deleted")

    # =====================================================
    # EXPORT PDF
    # =====================================================

    def export_pdf(self):

        file_name = export_notes(self.username)

        self.output.delete("1.0", "end")

        self.output.insert(
            "1.0",
            f"✅ PDF exported successfully!\n\nSaved as:\n{file_name}"
        )

        self.set_status("📄 PDF exported")

    # =====================================================
    # CHANGE THEME
    # =====================================================

    def change_theme(self):

        global theme

        if theme == "dark":
            ctk.set_appearance_mode("light")
            theme = "light"
        else:
            ctk.set_appearance_mode("dark")
            theme = "dark"

    # =====================================================
    # DRAWING BOARD
    # =====================================================

    def open_drawing_board(self):

        DrawingWindow(self)

        self.set_status("🎨 Drawing board opened")

    # =====================================================
    # MENU BAR
    # =====================================================

    def create_menu(self):

        menubar = tk.Menu(self.master)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="New Note", command=self.new_note, accelerator="Ctrl+N")
        file_menu.add_command(label="Export PDF", command=self.export_pdf, accelerator="Ctrl+E")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.master.destroy)
        menubar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(
            label="Search", command=lambda: self.search_entry.focus(), accelerator="Ctrl+F"
        )
        edit_menu.add_command(
            label="Delete Note", command=lambda: self.delete_id_entry.focus(), accelerator="Ctrl+D"
        )
        menubar.add_cascade(label="Edit", menu=edit_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.master.config(menu=menubar)

    # =====================================================
    # KEYBOARD SHORTCUTS
    # =====================================================

    def bind_shortcuts(self):

        self.master.bind_all("<Control-s>", lambda event: self.save())
        self.master.bind_all("<Control-f>", lambda event: self.search_entry.focus())
        self.master.bind_all("<Control-e>", lambda event: self.export_pdf())
        self.master.bind_all("<Control-d>", lambda event: self.delete_id_entry.focus())
        self.master.bind_all("<Control-n>", lambda event: self.new_note())

    # =====================================================
    # NEW NOTE
    # =====================================================

    def new_note(self):

        self.note_box.delete("1.0", "end")
        self.note_box.focus()

        self.set_status("📝 Ready for a new note")

    # =====================================================
    # ABOUT
    # =====================================================

    def show_about(self):

        window = ctk.CTkToplevel(self)
        window.title("About Privacy Vault")
        window.geometry("320x280")
        window.resizable(False, False)

        ctk.CTkLabel(
            window,
            text="🔒 Privacy Vault",
            font=("Segoe UI", 20, "bold")
        ).pack(pady=(25, 10))

        ctk.CTkLabel(window, text="Version 1.0").pack(pady=2)
        ctk.CTkLabel(window, text="Developed by Rima").pack(pady=2)
        ctk.CTkLabel(window, text="Midnight Hackathon 2026").pack(pady=2)

        ctk.CTkButton(
            window,
            text="Close",
            command=window.destroy
        ).pack(pady=20)

    # =====================================================
    # SOUND EFFECTS
    # =====================================================

    def play_sound(self):

        if self.sound_enabled:
            self.bell()

    def toggle_sound(self):

        self.sound_enabled = not self.sound_enabled

        if self.sound_enabled:
            self.sound_button.configure(text="🔊 Sound: On")
            self.set_status("🔊 Sound enabled")
        else:
            self.sound_button.configure(text="🔇 Sound: Off")
            self.set_status("🔇 Sound disabled")

    # =====================================================
    # TRASH
    # =====================================================

    def show_trash(self):

        self.output.delete("1.0", "end")

        self.output.insert(
            "1.0",
            load_trash(self.username)
        )

        self.set_status("🗑️ Trash loaded")

    def restore(self):

        self.output.delete("1.0", "end")

        try:
            note_id = int(self.restore_id_entry.get())

        except ValueError:
            self.output.insert("1.0", "Invalid ID.")
            self.set_status("❌ Invalid ID")
            return

        success = restore_note(
            self.username,
            note_id
        )

        if success:

            self.refresh_statistics()

            self.output.insert(
                "1.0",
                "♻️ Note restored."
            )

            self.set_status("♻️ Note restored")

        else:

            self.output.insert(
                "1.0",
                "❌ Note not found in Trash."
            )

            self.set_status("❌ Note not found in Trash")

    def empty_trash_action(self):

        answer = messagebox.askyesno(
            "Empty Trash",
            "This will permanently delete all notes in the Trash. Continue?"
        )

        if not answer:
            return

        empty_trash(self.username)

        self.output.delete("1.0", "end")
        self.output.insert("1.0", "🔥 Trash emptied permanently.")

        self.set_status("🔥 Trash emptied")

    # =====================================================
    # LOCK NOTE
    # =====================================================

    def _get_lock_note_id(self):

        try:
            return int(self.lock_id_entry.get())
        except ValueError:
            self.set_status("❌ Invalid ID")
            return None

    def lock_selected_note(self):

        note_id = self._get_lock_note_id()

        if note_id is None:
            return

        password = self.lock_password_entry.get().strip()

        success, message = lock_note(self.username, note_id, password)

        self.output.delete("1.0", "end")
        self.output.insert("1.0", message)

        self.set_status(message if success else f"❌ {message}")

        if success:
            self.lock_password_entry.delete(0, "end")
            self.play_sound()

    def unlock_selected_note(self):

        note_id = self._get_lock_note_id()

        if note_id is None:
            return

        password = self.lock_password_entry.get().strip()

        success, result = unlock_note(self.username, note_id, password)

        if not success:
            self.set_status(f"❌ {result}")
            return

        self.lock_password_entry.delete(0, "end")
        self.set_status("🔓 Note unlocked (temporary view)")

        viewer = ctk.CTkToplevel(self)
        viewer.title(f"🔓 Note {note_id} (unlocked)")
        viewer.geometry("420x320")

        textbox = ctk.CTkTextbox(viewer, width=380, height=260)
        textbox.pack(padx=15, pady=15, fill="both", expand=True)
        textbox.insert("1.0", result)
        textbox.configure(state="disabled")

    def remove_selected_lock(self):

        note_id = self._get_lock_note_id()

        if note_id is None:
            return

        password = self.lock_password_entry.get().strip()

        success, message = remove_lock(self.username, note_id, password)

        self.output.delete("1.0", "end")
        self.output.insert("1.0", message)

        self.set_status(message if success else f"❌ {message}")

        if success:
            self.lock_password_entry.delete(0, "end")
            self.play_sound()

    # =====================================================
    # CHANGE PASSWORD
    # =====================================================

    def open_change_password(self):

        window = ctk.CTkToplevel(self)
        window.title("🔑 Change Password")
        window.geometry("360x320")
        window.resizable(False, False)

        ctk.CTkLabel(
            window,
            text="🔑 Change Password",
            font=("Segoe UI", 18, "bold")
        ).pack(pady=(20, 15))

        old_entry = ctk.CTkEntry(
            window, placeholder_text="Current password", show="*", width=260
        )
        old_entry.pack(pady=8)

        new_entry = ctk.CTkEntry(
            window, placeholder_text="New password", show="*", width=260
        )
        new_entry.pack(pady=8)

        confirm_entry = ctk.CTkEntry(
            window, placeholder_text="Confirm new password", show="*", width=260
        )
        confirm_entry.pack(pady=8)

        message_label = ctk.CTkLabel(window, text="")
        message_label.pack(pady=10)

        def submit():

            old_password = old_entry.get()
            new_password = new_entry.get()
            confirm_password = confirm_entry.get()

            if new_password != confirm_password:
                message_label.configure(text="❌ New passwords do not match.")
                return

            success, message = change_password(
                self.username, old_password, new_password
            )

            if success:
                message_label.configure(text=f"✅ {message}")
                self.set_status("🔑 Password changed successfully")
                self.play_sound()
            else:
                message_label.configure(text=f"❌ {message}")

        ctk.CTkButton(
            window,
            text="Update Password",
            fg_color="#4338CA",
            hover_color="#372E9E",
            command=submit
        ).pack(pady=10)

    # =====================================================
    # REMINDER CHECKS
    # =====================================================

    def check_reminders(self):

        try:
            data_text = load_notes(self.username)
            now = datetime.now()

            for line in data_text.split("\n\n"):

                if "⏰ Reminder:" not in line or "ID " not in line:
                    continue

                try:
                    note_id = int(line.split("ID ")[1].split(" |")[0])
                    reminder_text = line.split("⏰ Reminder:")[1].strip()
                    reminder_time = datetime.strptime(
                        reminder_text, "%d/%m/%Y %H:%M"
                    )
                except (ValueError, IndexError):
                    continue

                if reminder_time <= now and note_id not in self._notified_reminders:
                    self._notified_reminders.add(note_id)
                    self.play_sound()
                    messagebox.showinfo(
                        "⏰ Reminder",
                        f"Reminder due for Note ID {note_id}!"
                    )

        except Exception:
            pass

        self.after(60000, self.check_reminders)

    # =====================================================
    # AUTO SAVE
    # =====================================================

    def autosave(self):

        note = self.note_box.get("1.0", "end").strip()

        if note != "":

            reminder_text = self.reminder_entry.get().strip()

            if reminder_text:
                try:
                    datetime.strptime(reminder_text, "%d/%m/%Y %H:%M")
                except ValueError:
                    reminder_text = None
            else:
                reminder_text = None

            save_note(
                self.username,
                note,
                self.category_menu.get(),
                self.attached_image,
                reminder_text
            )

            self.note_box.delete("1.0", "end")

            self.attached_image = None
            self.attached_image_label.configure(text="")

            self.reminder_entry.delete(0, "end")

            self.refresh_statistics()
            self.update_counter()

            self.set_status("💾 Saved automatically")
            self.play_sound()

        self.after(30000, self.autosave)

    # =====================================================
    # TEXT COLOR
    # =====================================================

    def choose_text_color(self):

        color = colorchooser.askcolor(title="Choose Text Color")

        if color[1]:

            self.current_text_color = color[1]

            self.note_box.configure(
                text_color=self.current_text_color
            )

            self.set_status("🎨 Text color updated")

    # =====================================================
    # INSERT IMAGE
    # =====================================================

    def insert_image(self):

        path = filedialog.askopenfilename(
            title="Choose an image to attach",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )

        if not path:
            return

        os.makedirs("data/images", exist_ok=True)

        extension = os.path.splitext(path)[1]
        new_filename = f"{uuid.uuid4().hex}{extension}"
        destination = os.path.join("data/images", new_filename)

        try:
            shutil.copy(path, destination)

        except Exception:
            self.set_status("❌ Could not attach image")
            return

        self.attached_image = destination

        self.attached_image_label.configure(
            text=f"🖼 Attached: {os.path.basename(path)} (will be saved with the next note)"
        )

        self.set_status("🖼 Image attached — now click Save")

    # =====================================================
    # VIEW IMAGE
    # =====================================================

    def view_image(self):

        try:
            note_id = int(self.view_image_id_entry.get())

        except ValueError:
            self.set_status("❌ Invalid ID")
            return

        if is_locked(self.username, note_id):
            self.set_status("🔒 This note is locked — unlock it first")
            return

        image_path = get_note_image(self.username, note_id)

        if not image_path or not os.path.exists(image_path):
            self.set_status("❌ No image found for this note")
            return

        viewer = ctk.CTkToplevel(self)
        viewer.title(f"🖼 Image — Note {note_id}")

        try:
            pil_image = Image.open(image_path)

        except Exception:
            self.set_status("❌ Could not open image")
            viewer.destroy()
            return

        max_size = 600
        width, height = pil_image.size

        if max(width, height) > max_size:
            scale = max_size / max(width, height)
            width, height = int(width * scale), int(height * scale)

        display_image = ctk.CTkImage(
            light_image=pil_image,
            dark_image=pil_image,
            size=(width, height)
        )

        label = ctk.CTkLabel(viewer, image=display_image, text="")
        label.image = display_image
        label.pack(padx=10, pady=10)

        self.set_status("🖼 Image opened")

    # =====================================================
    # LOGOUT
    # =====================================================

    def logout(self):

        from login import LoginFrame

        self.master.config(menu="")

        self.destroy()

        LoginFrame(self.master)