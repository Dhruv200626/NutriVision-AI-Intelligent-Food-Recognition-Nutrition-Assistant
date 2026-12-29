import sqlite3
import os
from datetime import datetime


# ============================================================
# DATABASE PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

DATABASE_DIR = os.path.join(
    BASE_DIR,
    "backend",
    "database"
)

DATABASE_PATH = os.path.join(
    DATABASE_DIR,
    "nutrivision.db"
)


os.makedirs(
    DATABASE_DIR,
    exist_ok=True
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


# ============================================================
# CREATE TABLE
# ============================================================

def init_database():

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS food_history (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            food TEXT NOT NULL,

            confidence REAL NOT NULL,

            quantity INTEGER NOT NULL,

            size TEXT NOT NULL,

            weight_g REAL,

            calories REAL,

            protein_g REAL,

            carbs_g REAL,

            fat_g REAL,

            fiber_g REAL,

            sugar_g REAL,

            sodium_mg REAL,

            image_path TEXT,

            created_at TEXT NOT NULL

        )
        """
    )


    connection.commit()

    connection.close()


# ============================================================
# SAVE FOOD ANALYSIS
# ============================================================

def save_food_analysis(

    food,
    confidence,
    quantity,
    size,
    nutrition_data,
    image_path=None

):

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute(
        """
        INSERT INTO food_history (

            food,
            confidence,
            quantity,
            size,
            weight_g,
            calories,
            protein_g,
            carbs_g,
            fat_g,
            fiber_g,
            sugar_g,
            sodium_mg,
            image_path,
            created_at

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,

        (

            food,

            confidence,

            quantity,

            size,

            nutrition_data.get(
                "total_grams",
                0
            ),

            nutrition_data.get(
                "calories",
                0
            ),

            nutrition_data.get(
                "protein_g",
                0
            ),

            nutrition_data.get(
                "carbs_g",
                0
            ),

            nutrition_data.get(
                "fat_g",
                0
            ),

            nutrition_data.get(
                "fiber_g",
                0
            ),

            nutrition_data.get(
                "sugar_g",
                0
            ),

            nutrition_data.get(
                "sodium_mg",
                0
            ),

            image_path,

            datetime.now().isoformat()

        )
    )


    connection.commit()

    food_id = cursor.lastrowid

    connection.close()


    return food_id


# ============================================================
# GET HISTORY
# ============================================================

def get_food_history(limit=50):

    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute(
        """
        SELECT *

        FROM food_history

        ORDER BY created_at DESC

        LIMIT ?
        """,

        (limit,)
    )


    rows = cursor.fetchall()

    connection.close()


    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# GET DAILY SUMMARY
# ============================================================


def get_daily_summary():
    connection = get_connection()
    cursor = connection.cursor()

    # Use the computer's local date instead of SQLite's UTC date.
    today = datetime.now().date().isoformat()

    cursor.execute(
        """
        SELECT
            COUNT(*) AS meals,
            COALESCE(SUM(calories), 0) AS calories,
            COALESCE(SUM(protein_g), 0) AS protein_g,
            COALESCE(SUM(carbs_g), 0) AS carbs_g,
            COALESCE(SUM(fat_g), 0) AS fat_g,
            COALESCE(SUM(fiber_g), 0) AS fiber_g,
            COALESCE(SUM(sugar_g), 0) AS sugar_g,
            COALESCE(SUM(sodium_mg), 0) AS sodium_mg
        FROM food_history
        WHERE date(created_at) = ?
        """,
        (today,)
    )

    row = cursor.fetchone()
    connection.close()

    return dict(row)
