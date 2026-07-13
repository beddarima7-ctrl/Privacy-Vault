import json
import os
from datetime import datetime

from encryption import encrypt, decrypt

NOTES_FILE = "data/notes.json"


# =====================================================
# LOW LEVEL DATABASE HELPERS
# =====================================================

def load_database():

    if not os.path.exists(NOTES_FILE):

        os.makedirs(os.path.dirname(NOTES_FILE), exist_ok=True)

        with open(NOTES_FILE, "w", encoding="utf-8") as file:
            json.dump([], file, indent=4)

    with open(NOTES_FILE, "r", encoding="utf-8") as file:
        try:
            return json.load(file)
        except:
            return []


def save_database(data):

    with open(NOTES_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def _next_id(data):

    if not data:
        return 1

    return max(item["id"] for item in data) + 1


def _format_note(item):

    pin = "📌 " if item.get("pinned") else ""
    star = "⭐ " if item.get("favorite") else ""
    category = item.get("category", "General")
    header = f"{pin}{star}ID {item['id']} | {category} | {item['date']}"

    if item.get("lock_password"):
        return f"{header}\n🔒 [Locked note — use 'Unlock Note' with its password to view]"

    image_line = f"\n🖼 Image: {item['image']}" if item.get("image") else ""
    reminder_line = f"\n⏰ Reminder: {item['reminder']}" if item.get("reminder") else ""

    return (
        f"{header}\n"
        f"{decrypt(item['note'])}{image_line}{reminder_line}"
    )


# =====================================================
# SAVE
# =====================================================

def save_note(username, note, category="General", image=None, reminder=None):

    data = load_database()

    data.append({
        "id": _next_id(data),
        "user": username,
        "note": encrypt(note),
        "category": category,
        "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "favorite": False,
        "pinned": False,
        "image": image,
        "reminder": reminder,
        "deleted": False,
        "lock_password": None
    })

    save_database(data)


# =====================================================
# IMAGE ATTACHMENT
# =====================================================

def get_note_image(username, note_id):

    data = load_database()

    for item in data:
        if item["user"] == username and item["id"] == note_id:
            return item.get("image")

    return None


# =====================================================
# NOTE LOCK
# =====================================================

def is_locked(username, note_id):

    data = load_database()

    for item in data:
        if item["user"] == username and item["id"] == note_id:
            return bool(item.get("lock_password"))

    return False


def lock_note(username, note_id, password):

    if not password:
        return False, "Password cannot be empty."

    data = load_database()

    for item in data:
        if item["user"] == username and item["id"] == note_id:
            item["lock_password"] = encrypt(password)
            save_database(data)
            return True, "🔒 Note locked."

    return False, "Note not found."


def unlock_note(username, note_id, password):

    data = load_database()

    for item in data:
        if item["user"] == username and item["id"] == note_id:

            if not item.get("lock_password"):
                return False, "This note is not locked."

            saved_password = decrypt(item["lock_password"])

            if saved_password != password:
                return False, "❌ Incorrect password."

            return True, decrypt(item["note"])

    return False, "Note not found."


def remove_lock(username, note_id, password):

    data = load_database()

    for item in data:
        if item["user"] == username and item["id"] == note_id:

            if not item.get("lock_password"):
                return False, "This note is not locked."

            saved_password = decrypt(item["lock_password"])

            if saved_password != password:
                return False, "❌ Incorrect password."

            item["lock_password"] = None
            save_database(data)
            return True, "🔓 Note unlocked permanently."

    return False, "Note not found."


# =====================================================
# LOAD / VIEW
# =====================================================

def load_notes(username):

    data = load_database()

    user_notes = [
        item for item in data
        if item["user"] == username and not item.get("deleted")
    ]

    if not user_notes:
        return "No notes yet."

    user_notes.sort(key=lambda item: not item.get("pinned", False))

    return "\n\n".join(_format_note(item) for item in user_notes)


def load_favorites(username):

    data = load_database()

    favorites = [
        item for item in data
        if item["user"] == username and item.get("favorite") and not item.get("deleted")
    ]

    if not favorites:
        return "No favorites yet."

    return "\n\n".join(_format_note(item) for item in favorites)


# =====================================================
# UPDATE
# =====================================================

def update_note(username, note_id, new_note):

    data = load_database()

    for item in data:
        if item["user"] == username and item["id"] == note_id:
            item["note"] = encrypt(new_note)
            save_database(data)
            return True

    return False


# =====================================================
# FAVORITE
# =====================================================

def toggle_favorite(username, note_id):

    data = load_database()

    for item in data:
        if item["user"] == username and item["id"] == note_id:
            item["favorite"] = not item.get("favorite", False)
            save_database(data)
            return True

    return False


def toggle_pin(username, note_id):

    data = load_database()

    for item in data:
        if item["user"] == username and item["id"] == note_id:
            item["pinned"] = not item.get("pinned", False)
            save_database(data)
            return True

    return False


# =====================================================
# DELETE
# =====================================================

def delete_note(username, note_id):

    data = load_database()

    for item in data:
        if item["user"] == username and item["id"] == note_id and not item.get("deleted"):
            item["deleted"] = True
            item["deleted_at"] = datetime.now().strftime("%d/%m/%Y %H:%M")
            save_database(data)
            return True

    return False


def restore_note(username, note_id):

    data = load_database()

    for item in data:
        if item["user"] == username and item["id"] == note_id and item.get("deleted"):
            item["deleted"] = False
            item.pop("deleted_at", None)
            save_database(data)
            return True

    return False


def load_trash(username):

    data = load_database()

    trashed = [
        item for item in data
        if item["user"] == username and item.get("deleted")
    ]

    if not trashed:
        return "🗑 Trash is empty."

    lines = []

    for item in trashed:
        category = item.get("category", "General")
        lines.append(
            f"ID {item['id']} | {category} | deleted {item.get('deleted_at', '')}\n"
            f"{decrypt(item['note'])}"
        )

    return "\n\n".join(lines)


def empty_trash(username):

    data = load_database()

    data = [
        item for item in data
        if not (item["user"] == username and item.get("deleted"))
    ]

    save_database(data)


def delete_notes(username):

    data = load_database()

    data = [item for item in data if item["user"] != username]

    save_database(data)


# =====================================================
# STATISTICS
# =====================================================

def get_statistics(username):

    data = load_database()

    user_notes = [
        item for item in data
        if item["user"] == username and not item.get("deleted")
    ]

    total = len(user_notes)
    favorites = sum(1 for item in user_notes if item.get("favorite"))

    if user_notes:
        last_date = user_notes[-1]["date"]
    else:
        last_date = "No notes"

    return {
        "total": total,
        "favorites": favorites,
        "last_date": last_date
    }