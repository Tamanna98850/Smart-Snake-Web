import sqlite3
import os

DB_PATH = os.path.join("Database", "game.db")

print("=" * 50)
print("SMART SNAKE DATABASE UPDATE")
print("=" * 50)

if not os.path.exists(DB_PATH):
    print("ERROR: Database not found:")
    print(DB_PATH)
    exit()

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# --------------------------------------------------
# CHECK GAMES TABLE
# --------------------------------------------------

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type='table'
    AND name='games'
""")

if cursor.fetchone() is None:

    print("games table not found. Creating it...")

    cursor.execute("""
        CREATE TABLE games (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT DEFAULT 'Player',
            score INTEGER DEFAULT 0,
            level INTEGER DEFAULT 1,
            food_eaten INTEGER DEFAULT 0,
            combo INTEGER DEFAULT 0,
            lives INTEGER DEFAULT 3,
            duration INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

else:

    print("games table found.")

# --------------------------------------------------
# GET CURRENT COLUMNS
# --------------------------------------------------

cursor.execute("PRAGMA table_info(games)")

columns = [row[1] for row in cursor.fetchall()]

print("\nCurrent columns:")
for column in columns:
    print(" -", column)

# --------------------------------------------------
# REQUIRED COLUMNS
# --------------------------------------------------

required_columns = {
    "player_name": "TEXT DEFAULT 'Player'",
    "score": "INTEGER DEFAULT 0",
    "level": "INTEGER DEFAULT 1",
    "food_eaten": "INTEGER DEFAULT 0",
    "combo": "INTEGER DEFAULT 0",
    "lives": "INTEGER DEFAULT 3",
    "duration": "INTEGER DEFAULT 0"
}

# --------------------------------------------------
# ADD MISSING COLUMNS
# --------------------------------------------------

for column, definition in required_columns.items():

    if column not in columns:

        print(f"\nAdding column: {column}")

        cursor.execute(
            f"ALTER TABLE games ADD COLUMN {column} {definition}"
        )

        print(f"{column} added successfully.")

    else:

        print(f"{column} already exists.")

# --------------------------------------------------
# SAVE
# --------------------------------------------------

connection.commit()

# --------------------------------------------------
# FINAL CHECK
# --------------------------------------------------

print("\n" + "=" * 50)
print("FINAL DATABASE COLUMNS")
print("=" * 50)

cursor.execute("PRAGMA table_info(games)")

final_columns = cursor.fetchall()

for row in final_columns:
    print(
        f"{row[0]} -> {row[1]} -> {row[2]}"
    )

connection.close()

print("\n" + "=" * 50)
print("DATABASE UPDATE COMPLETE")
print("=" * 50)