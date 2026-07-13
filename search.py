def search_notes(notes, keyword):

    keyword = keyword.lower()

    result = []

    for note in notes.split("\n\n"):

        if keyword in note.lower():
            result.append(note)

    return "\n\n".join(result)