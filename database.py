"""
database.py - SQLite database helper for CampusFind.

This file:
  1. Opens a connection to the SQLite database file (campusfind.db).
  2. Creates the three tables: users, items, claims.
  3. Inserts demo accounts and demo lost/found items.

Run "python database.py" to delete and rebuild the database with fresh demo data.
"""

import os
import sqlite3
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "campusfind.db")

CATEGORIES = [
    "ID Cards & Documents",
    "Electronics",
    "Wallets & Purses",
    "Keys",
    "Bags",
    "Books & Stationery",
    "Accessories",
    "Others",
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    student_id    TEXT    NOT NULL UNIQUE,
    email         TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    role          TEXT    NOT NULL DEFAULT 'student',   -- 'student' or 'admin'
    created_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    type        TEXT    NOT NULL,                       -- 'lost' or 'found'
    name        TEXT    NOT NULL,
    category    TEXT    NOT NULL,
    description TEXT    NOT NULL,
    location    TEXT    NOT NULL,
    date        TEXT    NOT NULL,                       -- YYYY-MM-DD
    image       TEXT,                                   -- path inside /static
    status      TEXT    NOT NULL DEFAULT 'open',        -- 'open', 'claimed', 'returned'
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

CREATE TABLE IF NOT EXISTS claims (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id     INTEGER NOT NULL,
    user_id     INTEGER NOT NULL,
    explanation TEXT    NOT NULL,
    status      TEXT    NOT NULL DEFAULT 'pending',     -- 'pending', 'approved', 'rejected'
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (item_id) REFERENCES items (id),
    FOREIGN KEY (user_id) REFERENCES users (id)
);
"""


def get_connection():
    """Open a new database connection. Rows behave like dictionaries."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()
    conn.close()


def days_ago(n):
    return (date.today() - timedelta(days=n)).isoformat()


def seed_demo_data():
    """Insert demo users, items and claims (only if the users table is empty)."""
    conn = get_connection()
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
        conn.close()
        return

    users = [
        # name, student_id, email, password, role
        ("CampusFind Admin", "ADMIN-001", "admin@campusfind.test", "Admin123!", "admin"),
        ("Demo Student", "21224103999", "student@campusfind.test", "Student123!", "student"),
        ("Rahim Uddin", "21224103101", "rahim@campusfind.test", "Student123!", "student"),
        ("Nusrat Jahan", "21224103102", "nusrat@campusfind.test", "Student123!", "student"),
    ]
    for name, sid, email, password, role in users:
        conn.execute(
            "INSERT INTO users (name, student_id, email, password_hash, role) VALUES (?, ?, ?, ?, ?)",
            (name, sid, email, generate_password_hash(password), role),
        )

    # user ids: 1 = admin, 2 = demo student, 3 = Rahim, 4 = Nusrat
    items = [
        # user, type, name, category, description, location, days ago, image, status
        (2, "lost", "Student ID Card", "ID Cards & Documents",
         "BUBT student ID card with a blue lanyard. Name printed on the card is 'Demo Student'.",
         "Central Library", 3, "images/items/id-card.jpg", "open"),
        (3, "found", "Student ID Card with blue lanyard", "ID Cards & Documents",
         "Found a BUBT ID card with a blue lanyard near the library reading room tables.",
         "Central Library, 2nd Floor", 2, "images/items/id-card.jpg", "open"),
        (4, "lost", "Black iPhone", "Electronics",
         "Black iPhone with a cracked screen protector and a transparent cover.",
         "Cafeteria", 4, "images/items/phone.jpg", "open"),
        (3, "found", "Black Mobile Phone", "Electronics",
         "Black smartphone in a transparent cover, found on a cafeteria table after lunch.",
         "Cafeteria", 3, "images/items/phone.jpg", "open"),
        (2, "lost", "Brown Leather Wallet", "Wallets & Purses",
         "Brown leather wallet containing some cash, a bank card and a library card.",
         "Auditorium", 6, "images/items/wallet-lost.jpg", "open"),
        (4, "found", "Leather Wallet", "Wallets & Purses",
         "Tan leather wallet with a stamped pattern, found under a seat in the auditorium after the seminar.",
         "Auditorium, Row F", 5, "images/items/wallet-found.jpg", "open"),
        (3, "found", "Bunch of Keys", "Keys",
         "Three keys on a blue lanyard with a small key tag.",
         "Parking Area", 1, "images/items/keys.jpg", "open"),
        (4, "lost", "Blue Backpack", "Bags",
         "Blue backpack with black straps and a laptop sleeve. Contains notebooks and a pencil box.",
         "Academic Building 2, Room 305", 7, "images/items/backpack.jpg", "open"),
        (2, "found", "Casio Scientific Calculator", "Books & Stationery",
         "Casio fx-991ES Plus calculator left on a desk after the exam.",
         "Exam Hall, Room 405", 2, "images/items/calculator-found.jpg", "open"),
        (3, "lost", "Scientific Calculator", "Books & Stationery",
         "Casio calculator with my initials 'RU' scratched on the back.",
         "Room 405", 3, "images/items/calculator-lost.jpg", "open"),
        (4, "lost", "Green Notebook", "Books & Stationery",
         "A5 notebook with green sticky-note tabs and Data Structures class notes.",
         "Computer Lab 3", 8, "images/items/notebook.jpg", "open"),
        (3, "found", "Wireless Earphones", "Electronics",
         "White wireless earbuds in a charging case.",
         "Gymnasium", 2, "images/items/earphones-found.jpg", "open"),
        (2, "lost", "White Earphones", "Electronics",
         "White wireless earphones with charging case, lost during sports practice.",
         "Gymnasium", 3, "images/items/earphones-lost.jpg", "open"),
        (4, "found", "Black Umbrella", "Accessories",
         "Large black folding umbrella found at the main gate.",
         "Main Gate", 10, "images/items/umbrella.jpg", "returned"),
        (3, "found", "Water Bottle", "Others",
         "Blue steel water bottle with university sticker.",
         "Playground", 4, "images/items/bottle.jpg", "claimed"),
        (2, "found", "USB Flash Drive", "Electronics",
         "32GB silver USB pen drive found plugged into a lab computer.",
         "Computer Lab 1", 1, "images/items/usb.jpg", "open"),
    ]
    for u, t, name, cat, desc, loc, ago, img, status in items:
        conn.execute(
            """INSERT INTO items (user_id, type, name, category, description, location, date, image, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (u, t, name, cat, desc, loc, days_ago(ago), img, status),
        )

    claims = [
        # item_id, user_id, explanation, status
        (2, 2, "This is my ID card. My name 'Demo Student' and student ID 21224103999 are printed on it. "
               "I lost it in the library on the same day.", "pending"),
        (4, 4, "This is my iPhone. The lock screen wallpaper is a picture of a cat and "
               "the screen protector is cracked on the top-left corner.", "pending"),
        (15, 4, "My blue bottle has a BUBT sticker and a small dent at the bottom.", "approved"),
        (14, 2, "It is my umbrella, it has a wooden handle.", "approved"),
    ]
    for item_id, user_id, text, status in claims:
        conn.execute(
            "INSERT INTO claims (item_id, user_id, explanation, status) VALUES (?, ?, ?, ?)",
            (item_id, user_id, text, status),
        )

    conn.commit()
    conn.close()


def init_db():
    """Create the tables and demo data if they do not exist yet."""
    create_tables()
    seed_demo_data()


if __name__ == "__main__":
    # Fresh start: remove the old database and build a new one.
    if os.path.exists(DATABASE_PATH):
        os.remove(DATABASE_PATH)
    init_db()
    print("Database created at", DATABASE_PATH)
