import sqlite3
import os

DATABASE = "Database/game.db"

print("===================================")
print(" SMART SNAKE DATABASE UPDATE")
print("===================================")

if not os.path.exists(DATABASE):
    print("ERROR: Database/game.db not found!")
    exit()

connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

# Get all tables
cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type='table'
    AND name NOT LIKE 'sqlite_%'
""")

tables = cursor.fetchall()

print("\nTables found:")

for table in tables:
    print(" -", table[0])


# Columns required by Smart Snake
required_columns = {
    "level": "INTEGER DEFAULT 1",
    "food_eaten": "INTEGER DEFAULT 0"
}


for table_tuple in tables:

    table_name = table_tuple[0]

    print("\n-----------------------------------")
    print("Checking table:", table_name)
    print("-----------------------------------")

    cursor.execute(
        f'PRAGMA table_info("{table_name}")'
    )

    columns = cursor.fetchall()

    existing_columns = [
        column[1]
        for column in columns
    ]

    print("Existing columns:")
    print(existing_columns)

    for column_name, column_type in required_columns.items():

        if column_name not in existing_columns:

            try:

                cursor.execute(
                    f'''
                    ALTER TABLE "{table_name}"
                    ADD COLUMN "{column_name}"
                    {column_type}
                    '''
                )

                print(
                    f"✅ Added column: {column_name}"
                )

            except sqlite3.Error as error:

                print(
                    f"❌ Could not add {column_name}:",
                    error
                )

        else:

            print(
                f"✅ Already exists: {column_name}"
            )


connection.commit()
connection.close()

print("\n===================================")
print(" DATABASE UPDATE COMPLETED")
print("===================================")