from cryptography.fernet import Fernet
import os

KEY_FILE = "data/secret.key"


def load_key():
    if not os.path.exists(KEY_FILE):
        os.makedirs(os.path.dirname(KEY_FILE), exist_ok=True)

        key = Fernet.generate_key()

        with open(KEY_FILE, "wb") as file:
            file.write(key)

    with open(KEY_FILE, "rb") as file:
        return file.read()


key = load_key()
cipher = Fernet(key)


def encrypt(text):
    return cipher.encrypt(text.encode()).decode()


def decrypt(text):
    return cipher.decrypt(text.encode()).decode()