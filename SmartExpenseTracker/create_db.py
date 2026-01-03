import sqlite3

conn = sqlite3.connect("expense.db")

conn.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    amount INTEGER
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS budget (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    month TEXT UNIQUE,
    amount INTEGER
)
""")

conn.execute("""
INSERT OR IGNORE INTO users (username, password)
VALUES ('admin', 'admin123')
""")

conn.commit()
conn.close()

print("Database created successfully")
