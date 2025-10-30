# auth.py
import sqlite3, hashlib

def create_user(username, password):
    conn = sqlite3.connect("data/db.sqlite3")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS users (username TEXT, password_hash TEXT)")
    hash_pw = hashlib.sha256(password.encode()).hexdigest()
    cursor.execute("INSERT INTO users VALUES (?, ?)", (username, hash_pw))
    conn.commit()
    conn.close()

def authenticate(username, password):
    conn = sqlite3.connect("data/db.sqlite3")
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM users WHERE username=?", (username,))
    row = cursor.fetchone()
    conn.close()
    if not row: return False
    return row[0] == hashlib.sha256(password.encode()).hexdigest()
