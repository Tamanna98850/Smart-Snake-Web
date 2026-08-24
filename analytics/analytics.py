import sqlite3
import pandas as pd
import numpy as np
import os


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE = os.path.join(
    BASE_DIR,
    "Database",
    "game.db"
)


def get_analytics():

    try:

        connection = sqlite3.connect(DATABASE)

        query = """
        SELECT
            id,
            player_name,
            score,
            food_eaten,
            game_time,
            created_at
        FROM games
        """

        df = pd.read_sql_query(query, connection)

        connection.close()

        if df.empty:

            return {
                "success": True,
                "total_games": 0,
                "total_score": 0,
                "average_score": 0,
                "highest_score": 0,
                "total_food": 0,
                "games": []
            }

        df["score"] = pd.to_numeric(
            df["score"],
            errors="coerce"
        ).fillna(0)

        df["food_eaten"] = pd.to_numeric(
            df["food_eaten"],
            errors="coerce"
        ).fillna(0)

        scores = df["score"].to_numpy()

        total_games = len(df)

        total_score = int(
            np.sum(scores)
        )

        average_score = float(
            np.mean(scores)
        )

        highest_score = int(
            np.max(scores)
        )

        total_food = int(
            df["food_eaten"].sum()
        )

        games = df.to_dict(
            orient="records"
        )

        return {
            "success": True,
            "total_games": total_games,
            "total_score": total_score,
            "average_score": round(
                average_score,
                2
            ),
            "highest_score": highest_score,
            "total_food": total_food,
            "games": games
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }