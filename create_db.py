import sqlite3

conn = sqlite3.connect("tasks.db")

conn.execute("""
CREATE TABLE progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user TEXT,
    subject TEXT
)
""")

conn.close()
print("DB Ready ✅")