import sqlite3
import os


# =========================================================
# DATABASE LOCATION
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATABASE_FOLDER = os.path.join(
    BASE_DIR,
    "Database"
)

DATABASE_FILE = os.path.join(
    DATABASE_FOLDER,
    "game.db"
)


# =========================================================
# CREATE DATABASE FOLDER
# =========================================================

def create_database_folder():

    if not os.path.exists(DATABASE_FOLDER):

        os.makedirs(
            DATABASE_FOLDER
        )


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_connection():

    create_database_folder()

    connection = sqlite3.connect(
        DATABASE_FILE
    )

    connection.row_factory = sqlite3.Row

    return connection


# =========================================================
# CREATE TABLES
# =========================================================

def create_tables():

    connection = get_connection()

    cursor = connection.cursor()


    # =====================================================
    # GAME HISTORY TABLE
    # =====================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS game_history (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            player_name TEXT NOT NULL,

            score INTEGER NOT NULL DEFAULT 0,

            food_eaten INTEGER NOT NULL DEFAULT 0,

            game_time REAL NOT NULL DEFAULT 0,

            created_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP

        )
    """)


    # =====================================================
    # ACHIEVEMENTS TABLE
    # =====================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS achievements (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            player_name TEXT NOT NULL,

            achievement TEXT NOT NULL,

            score INTEGER NOT NULL DEFAULT 0,

            created_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP

        )
    """)


    connection.commit()

    connection.close()


# =========================================================
# SAVE GAME
# =========================================================

def save_game(
    player_name,
    score,
    food_eaten,
    game_time
):

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute(
        """
        INSERT INTO game_history
        (
            player_name,
            score,
            food_eaten,
            game_time
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            player_name,
            score,
            food_eaten,
            game_time
        )
    )


    connection.commit()

    game_id = cursor.lastrowid

    connection.close()

    return game_id


# =========================================================
# GET ALL GAMES
# =========================================================

def get_all_games():

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute("""
        SELECT
            id,
            player_name,
            score,
            food_eaten,
            game_time,
            created_at

        FROM game_history

        ORDER BY id DESC
    """)


    rows = cursor.fetchall()

    connection.close()


    return [
        dict(row)
        for row in rows
    ]


# =========================================================
# GET TOP 10 LEADERBOARD
# =========================================================

def get_leaderboard():

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute("""
        SELECT
            player_name,
            MAX(score) AS high_score

        FROM game_history

        GROUP BY player_name

        ORDER BY high_score DESC

        LIMIT 10
    """)


    rows = cursor.fetchall()

    connection.close()


    return [
        dict(row)
        for row in rows
    ]


# =========================================================
# GET GAME STATISTICS
# =========================================================

def get_statistics():

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute("""
        SELECT

            COUNT(*) AS total_games,

            COALESCE(
                SUM(score),
                0
            ) AS total_score,

            COALESCE(
                AVG(score),
                0
            ) AS average_score,

            COALESCE(
                MAX(score),
                0
            ) AS highest_score,

            COALESCE(
                MIN(score),
                0
            ) AS lowest_score,

            COALESCE(
                SUM(food_eaten),
                0
            ) AS total_food

        FROM game_history
    """)


    row = cursor.fetchone()

    connection.close()


    return dict(row)


# =========================================================
# SAVE ACHIEVEMENT
# =========================================================

def add_achievement(
    player_name,
    achievement,
    score
):

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute(
        """
        INSERT INTO achievements
        (
            player_name,
            achievement,
            score
        )
        VALUES (?, ?, ?)
        """,
        (
            player_name,
            achievement,
            score
        )
    )


    connection.commit()

    connection.close()


# =========================================================
# GET ACHIEVEMENTS
# =========================================================

def get_achievements():

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute("""
        SELECT
            id,
            player_name,
            achievement,
            score,
            created_at

        FROM achievements

        ORDER BY id DESC
    """)


    rows = cursor.fetchall()

    connection.close()


    return [
        dict(row)
        for row in rows
    ]


# =========================================================
# DELETE ALL GAME DATA
# =========================================================

def clear_game_history():

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute(
        "DELETE FROM game_history"
    )

    cursor.execute(
        "DELETE FROM achievements"
    )


    connection.commit()

    connection.close()


# =========================================================
# DATABASE TABLE CHECK
# =========================================================

def check_database():

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type='table'
        ORDER BY name
    """)


    tables = cursor.fetchall()

    connection.close()


    return [
        row["name"]
        for row in tables
    ]


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    print()
    print("======================================")
    print("      SMART SNAKE DATABASE")
    print("======================================")


    # Create folder

    create_database_folder()


    # Create tables

    create_tables()


    print(
        "Database created successfully!"
    )


    print(
        "Database location:"
    )

    print(
        DATABASE_FILE
    )


    print()
    print(
        "Tables:"
    )


    tables = check_database()


    for table in tables:

        print(
            " -",
            table
        )


    print()
    print("======================================")