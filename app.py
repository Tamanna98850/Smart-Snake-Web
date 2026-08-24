from flask import Flask, render_template, request, jsonify
import sqlite3
import os
import time
from datetime import datetime


# ============================================================
# APP CONFIGURATION
# ============================================================

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_DIR = os.path.join(BASE_DIR, "Database")
DATABASE = os.path.join(DATABASE_DIR, "game.db")

os.makedirs(DATABASE_DIR, exist_ok=True)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_db():

    connection = sqlite3.connect(
        DATABASE,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# DATABASE MIGRATION
# ============================================================

def add_column_if_missing(
    connection,
    table_name,
    column_name,
    column_definition
):

    columns = connection.execute(
        f"PRAGMA table_info({table_name})"
    ).fetchall()

    existing_columns = [
        row["name"]
        for row in columns
    ]

    if column_name not in existing_columns:

        connection.execute(
            f"""
            ALTER TABLE {table_name}
            ADD COLUMN {column_name}
            {column_definition}
            """
        )


# ============================================================
# CREATE / UPDATE DATABASE
# ============================================================

def create_database():

    connection = None

    try:

        connection = get_db()

        cursor = connection.cursor()

        # ----------------------------------------------------
        # SQLite settings
        # ----------------------------------------------------

        cursor.execute(
            "PRAGMA busy_timeout = 10000"
        )

        cursor.execute(
            "PRAGMA journal_mode = WAL"
        )

        # ----------------------------------------------------
        # Create game_history table if it does not exist
        # ----------------------------------------------------

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS game_history (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                player_name TEXT NOT NULL,

                score INTEGER DEFAULT 0,

                level INTEGER DEFAULT 1,

                food_eaten INTEGER DEFAULT 0,

                duration INTEGER DEFAULT 0,

                created_at TEXT
            )
            """
        )

        connection.commit()

        # ----------------------------------------------------
        # Migration for old database
        # ----------------------------------------------------

        add_column_if_missing(
            connection,
            "game_history",
            "level",
            "INTEGER DEFAULT 1"
        )

        add_column_if_missing(
            connection,
            "game_history",
            "food_eaten",
            "INTEGER DEFAULT 0"
        )

        add_column_if_missing(
            connection,
            "game_history",
            "duration",
            "INTEGER DEFAULT 0"
        )

        add_column_if_missing(
            connection,
            "game_history",
            "created_at",
            "TEXT"
        )

        connection.commit()

        # ----------------------------------------------------
        # Fill created_at for old records
        # ----------------------------------------------------

        connection.execute(
            """
            UPDATE game_history

            SET created_at = ?

            WHERE created_at IS NULL
               OR created_at = ''
            """,
            (
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
            )
        )

        connection.commit()

        # ----------------------------------------------------
        # Create achievements table
        # ----------------------------------------------------

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS achievements (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                player_name TEXT,

                achievement TEXT,

                created_at TEXT
            )
            """
        )

        connection.commit()

        print("=" * 60)
        print("DATABASE READY")
        print("=" * 60)
        print("Database:")
        print(DATABASE)
        print("=" * 60)

    except sqlite3.OperationalError as error:

        print("DATABASE ERROR:")
        print(error)

    finally:

        if connection is not None:

            connection.close()


# ============================================================
# HOME PAGE
# ============================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# ============================================================
# PLAYER PAGE
# ============================================================

@app.route("/player")
def player():

    return render_template(
        "player.html"
    )


# ============================================================
# GAME PAGE
# ============================================================

@app.route("/game")
def game():

    player_name = request.args.get(
        "player",
        ""
    ).strip()

    if not player_name:

        return render_template(
            "player.html"
        )

    return render_template(
        "game.html",
        player_name=player_name
    )


# ============================================================
# LEADERBOARD
# ============================================================

@app.route("/leaderboard")
def leaderboard():

    connection = None

    try:

        connection = get_db()

        # ----------------------------------------------------
        # Only read database here.
        # create_database() is NOT called here.
        # ----------------------------------------------------

        games = connection.execute(
            """
            SELECT

                player_name,

                score,

                level,

                food_eaten,

                COALESCE(duration, 0) AS duration,

                COALESCE(
                    created_at,
                    ''
                ) AS created_at

            FROM game_history

            ORDER BY
                score DESC,
                food_eaten DESC,
                id DESC

            LIMIT 20
            """
        ).fetchall()

        return render_template(
            "leaderboard.html",
            games=games
        )

    except sqlite3.OperationalError as error:

        return jsonify(
            {
                "success": False,
                "error": str(error)
            }
        ), 500

    finally:

        if connection is not None:

            connection.close()


# ============================================================
# ANALYTICS PAGE
# ============================================================

@app.route("/analytics")
def analytics():

    connection = None

    try:

        connection = get_db()

        # ----------------------------------------------------
        # Total games
        # ----------------------------------------------------

        total_games = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM game_history
            """
        ).fetchone()["total"]

        # ----------------------------------------------------
        # Total score
        # ----------------------------------------------------

        total_score = connection.execute(
            """
            SELECT
                COALESCE(
                    SUM(score),
                    0
                ) AS total

            FROM game_history
            """
        ).fetchone()["total"]

        # ----------------------------------------------------
        # Highest score
        # ----------------------------------------------------

        highest_score = connection.execute(
            """
            SELECT
                COALESCE(
                    MAX(score),
                    0
                ) AS highest

            FROM game_history
            """
        ).fetchone()["highest"]

        # ----------------------------------------------------
        # Total food
        # ----------------------------------------------------

        total_food = connection.execute(
            """
            SELECT
                COALESCE(
                    SUM(food_eaten),
                    0
                ) AS total

            FROM game_history
            """
        ).fetchone()["total"]

        # ----------------------------------------------------
        # Average score
        # ----------------------------------------------------

        average_score = connection.execute(
            """
            SELECT
                COALESCE(
                    AVG(score),
                    0
                ) AS average

            FROM game_history
            """
        ).fetchone()["average"]

        return render_template(
            "dashboard.html",

            total_games=total_games,

            total_score=total_score,

            highest_score=highest_score,

            total_food=total_food,

            average_score=round(
                average_score,
                2
            )
        )

    except sqlite3.OperationalError as error:

        return jsonify(
            {
                "success": False,
                "error": str(error)
            }
        ), 500

    finally:

        if connection is not None:

            connection.close()


# ============================================================
# SAVE GAME SCORE API
# ============================================================

@app.route(
    "/api/save-score",
    methods=["POST"]
)
def save_score():

    data = request.get_json(
        silent=True
    )

    if not data:

        return jsonify(
            {
                "success": False,
                "message": "No data received"
            }
        ), 400

    # --------------------------------------------------------
    # Player name
    # --------------------------------------------------------

    player_name = str(
        data.get(
            "player_name",
            "Player"
        )
    ).strip()

    if not player_name:

        player_name = "Player"

    # --------------------------------------------------------
    # Score
    # --------------------------------------------------------

    try:

        score = int(
            data.get(
                "score",
                0
            )
        )

    except:

        score = 0

    # --------------------------------------------------------
    # Level
    # --------------------------------------------------------

    try:

        level = int(
            data.get(
                "level",
                1
            )
        )

    except:

        level = 1

    # --------------------------------------------------------
    # Food eaten
    # --------------------------------------------------------

    try:

        food_eaten = int(
            data.get(
                "food_eaten",
                0
            )
        )

    except:

        food_eaten = 0

    # --------------------------------------------------------
    # Duration
    # --------------------------------------------------------

    try:

        duration = int(
            data.get(
                "duration",
                0
            )
        )

    except:

        duration = 0

    # --------------------------------------------------------
    # Prevent negative values
    # --------------------------------------------------------

    score = max(
        score,
        0
    )

    level = max(
        level,
        1
    )

    food_eaten = max(
        food_eaten,
        0
    )

    duration = max(
        duration,
        0
    )

    # --------------------------------------------------------
    # Date/time
    # --------------------------------------------------------

    created_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    connection = None

    try:

        connection = get_db()

        connection.execute(
            """
            INSERT INTO game_history
            (
                player_name,

                score,

                level,

                food_eaten,

                duration,

                created_at
            )

            VALUES
            (
                ?,
                ?,
                ?,
                ?,
                ?,
                ?
            )
            """,
            (
                player_name,

                score,

                level,

                food_eaten,

                duration,

                created_at
            )
        )

        connection.commit()

        return jsonify(
            {
                "success": True,

                "message":
                    "Score saved successfully",

                "player_name":
                    player_name,

                "score":
                    score
            }
        )

    except sqlite3.OperationalError as error:

        if connection:

            connection.rollback()

        return jsonify(
            {
                "success": False,

                "message":
                    "Database error",

                "error":
                    str(error)
            }
        ), 500

    finally:

        if connection:

            connection.close()


# ============================================================
# ANALYTICS API
# ============================================================

@app.route("/api/analytics")
def analytics_api():

    connection = None

    try:

        connection = get_db()

        # ----------------------------------------------------
        # Total games
        # ----------------------------------------------------

        total_games = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM game_history
            """
        ).fetchone()["total"]

        # ----------------------------------------------------
        # Total score
        # ----------------------------------------------------

        total_score = connection.execute(
            """
            SELECT
                COALESCE(
                    SUM(score),
                    0
                ) AS total

            FROM game_history
            """
        ).fetchone()["total"]

        # ----------------------------------------------------
        # Highest score
        # ----------------------------------------------------

        highest_score = connection.execute(
            """
            SELECT
                COALESCE(
                    MAX(score),
                    0
                ) AS highest

            FROM game_history
            """
        ).fetchone()["highest"]

        # ----------------------------------------------------
        # Total food
        # ----------------------------------------------------

        total_food = connection.execute(
            """
            SELECT
                COALESCE(
                    SUM(food_eaten),
                    0
                ) AS total

            FROM game_history
            """
        ).fetchone()["total"]

        # ----------------------------------------------------
        # Average score
        # ----------------------------------------------------

        average_score = connection.execute(
            """
            SELECT
                COALESCE(
                    AVG(score),
                    0
                ) AS average

            FROM game_history
            """
        ).fetchone()["average"]

        # ----------------------------------------------------
        # Top players
        # ----------------------------------------------------

        top_players = connection.execute(
            """
            SELECT

                player_name,

                MAX(score) AS best_score

            FROM game_history

            GROUP BY player_name

            ORDER BY
                best_score DESC

            LIMIT 10
            """
        ).fetchall()

        return jsonify(
            {
                "success": True,

                "total_games":
                    total_games,

                "total_score":
                    total_score,

                "highest_score":
                    highest_score,

                "total_food":
                    total_food,

                "average_score":
                    round(
                        average_score,
                        2
                    ),

                "top_players":
                [
                    {
                        "player_name":
                            row["player_name"],

                        "best_score":
                            row["best_score"]
                    }

                    for row in top_players
                ]
            }
        )

    except sqlite3.OperationalError as error:

        return jsonify(
            {
                "success": False,
                "error": str(error)
            }
        ), 500

    finally:

        if connection:

            connection.close()


# ============================================================
# DATABASE CHECK API
# ============================================================

@app.route("/api/database-check")
def database_check():

    connection = None

    try:

        connection = get_db()

        # ----------------------------------------------------
        # Tables
        # ----------------------------------------------------

        tables = connection.execute(
            """
            SELECT name

            FROM sqlite_master

            WHERE type = 'table'

            ORDER BY name
            """
        ).fetchall()

        # ----------------------------------------------------
        # Game history columns
        # ----------------------------------------------------

        columns = connection.execute(
            """
            PRAGMA table_info(game_history)
            """
        ).fetchall()

        column_names = [
            row["name"]
            for row in columns
        ]

        return jsonify(
            {
                "success": True,

                "database":
                    DATABASE,

                "tables":
                [
                    row["name"]
                    for row in tables
                ],

                "game_history_columns":
                    column_names
            }
        )

    except sqlite3.OperationalError as error:

        return jsonify(
            {
                "success": False,
                "error": str(error)
            }
        ), 500

    finally:

        if connection:

            connection.close()


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/api/health")
def health():

    return jsonify(
        {
            "status": "OK",

            "message":
                "Smart Snake server is running"
        }
    )


# ============================================================
# 404 ERROR
# ============================================================

@app.errorhandler(404)
def page_not_found(error):

    return """
    <h1>404 - Page Not Found</h1>

    <p>
        The requested page does not exist.
    </p>

    <a href="/">
        Go Home
    </a>
    """, 404


# ============================================================
# SERVER START
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # Create / migrate database ONLY ON STARTUP
    # --------------------------------------------------------

    create_database()

    print("=" * 60)
    print("🐍 SMART SNAKE WEB")
    print("=" * 60)

    print("Database:")
    print(DATABASE)

    print("-" * 60)

    print("Server running at:")
    print("http://127.0.0.1:5000")

    print("=" * 60)

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )