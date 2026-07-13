def save_note(name, note):
    with open("data/notes.txt", "a", encoding="utf-8") as file:
        file.write(f"{name}: {note}\n")
        file.write("-" * 40 + "\n")


def load_notes():
    try:
        with open("data/notes.txt", "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return ""


def delete_notes():
    with open("data/notes.txt", "w", encoding="utf-8"):
        pass