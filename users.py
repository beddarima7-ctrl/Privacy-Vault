import json
import os

from encryption import encrypt, decrypt

USERS_FILE = "data/users.json"


def load_users():

    if not os.path.exists(USERS_FILE):

        os.makedirs(os.path.dirname(USERS_FILE), exist_ok=True)

        with open(USERS_FILE, "w", encoding="utf-8") as file:
            json.dump({}, file, indent=4)

    with open(USERS_FILE, "r", encoding="utf-8") as file:

        try:
            return json.load(file)
        except:
            return {}


def save_users(users):

    os.makedirs(os.path.dirname(USERS_FILE), exist_ok=True)

    with open(USERS_FILE, "w", encoding="utf-8") as file:
        json.dump(users, file, indent=4)


def register_user(username, password):

    username = username.strip()
    password = password.strip()

    if username == "" or password == "":
        return False, "Please fill all fields."

    users = load_users()

    if username in users:
        return False, "Username already exists."

    users[username] = encrypt(password)

    save_users(users)

    return True, "Account created successfully."


def login_user(username, password):

    users = load_users()

    if username not in users:
        return False

    saved_password = decrypt(users[username])

    return saved_password == password


def change_password(username, old_password, new_password):

    old_password = old_password.strip()
    new_password = new_password.strip()

    if old_password == "" or new_password == "":
        return False, "Please fill all fields."

    users = load_users()

    if username not in users:
        return False, "User not found."

    saved_password = decrypt(users[username])

    if saved_password != old_password:
        return False, "Current password is incorrect."

    users[username] = encrypt(new_password)

    save_users(users)

    return True, "Password changed successfully."