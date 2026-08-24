import app
import sqlite3
import os

print("=" * 60)
print("SMART SNAKE - FINAL DATABASE CHECK")
print("=" * 60)

# 1. Show exact database path
print("\nDATABASE PATH:")
print(app.DATABASE)

print("\nABSOLUTE PATH:")
print(os.path.abspath(app.DATABASE))

# 2. Open exactly the same database as app.py
db = app.get_db()

# 3. Show tables
print("\nTABLES:")

tables = db.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type='table'
""").fetchall()

for row in tables:
    print("-", row[0])

# 4. Show game_history columns
print("\nGAME_HISTORY COLUMNS:")

columns = db.execute("""
    PRAGMA table_info(game_history)
""").fetchall()

column_names = []

for column in columns:
    column_names.append(column[1])
    print("-", column[1])

# 5. Explicitly check duration
print("\nDURATION CHECK:")

if "duration" in column_names:

    print("✅ duration EXISTS")

else:

    print("❌ duration DOES NOT EXIST")

# 6. Try query
print("\nLEADERBOARD QUERY:")

try:

    result = db.execute("""
        SELECT
            player_name,
            score,
            level,
            food_eaten,
            duration,
            created_at
        FROM game_history
        ORDER BY score DESC, food_eaten DESC
        LIMIT 20
    """).fetchall()

    print("✅ QUERY SUCCESSFUL")
    print("Records:", len(result))

except sqlite3.Error as error:

    print("❌ QUERY FAILED")
    print("ERROR:", error)

db.close()

print("\n" + "=" * 60)
print("CHECK FINISHED")
print("=" * 60)