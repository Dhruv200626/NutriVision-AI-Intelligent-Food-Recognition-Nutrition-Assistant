import sqlite3
import os
from datetime import datetime


# ============================================================
# DATABASE PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DB_PATH = os.path.join(
    BASE_DIR,
    "nutrition",
    "nutrivision_history.db"
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_connection():

    return sqlite3.connect(DB_PATH)


# ============================================================
# CREATE TABLE
# ============================================================

def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS food_history (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            food TEXT NOT NULL,

            confidence REAL,

            quantity INTEGER,

            serving_size TEXT,

            weight_g REAL,

            calories REAL,

            protein_g REAL,

            carbs_g REAL,

            fat_g REAL,

            fiber_g REAL,

            sugar_g REAL,

            sodium_mg REAL,

            consumed_at TEXT NOT NULL
        )
    """)

    connection.commit()

    connection.close()


# ============================================================
# SAVE FOOD RECORD
# ============================================================

def save_food(
    food,
    confidence,
    quantity,
    serving_size,
    weight_g,
    calories,
    protein_g,
    carbs_g,
    fat_g,
    fiber_g,
    sugar_g,
    sodium_mg
):

    connection = get_connection()

    cursor = connection.cursor()

    consumed_at = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute("""
        INSERT INTO food_history (

            food,
            confidence,
            quantity,
            serving_size,
            weight_g,
            calories,
            protein_g,
            carbs_g,
            fat_g,
            fiber_g,
            sugar_g,
            sodium_mg,
            consumed_at

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (

        food,
        confidence,
        quantity,
        serving_size,
        weight_g,
        calories,
        protein_g,
        carbs_g,
        fat_g,
        fiber_g,
        sugar_g,
        sodium_mg,
        consumed_at
    ))

    connection.commit()

    connection.close()

    print(
        "\n✓ Food saved to history!"
    )


# ============================================================
# SHOW HISTORY
# ============================================================

def show_history():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            food,
            quantity,
            serving_size,
            calories,
            consumed_at

        FROM food_history

        ORDER BY consumed_at DESC
    """)

    records = cursor.fetchall()

    connection.close()


    print("\n")
    print("=" * 75)
    print("NUTRIVISION AI - FOOD HISTORY")
    print("=" * 75)


    if not records:

        print("\nNo food history found.")

        return


    for record in records:

        (
            record_id,
            food,
            quantity,
            serving_size,
            calories,
            consumed_at
        ) = record


        print(
            f"\n#{record_id}"
        )

        print(
            f"Food: {food}"
        )

        print(
            f"Quantity: {quantity}"
        )

        print(
            f"Size: {serving_size}"
        )

        print(
            f"Calories: {calories} kcal"
        )

        print(
            f"Time: {consumed_at}"
        )

        print("-" * 75)


# ============================================================
# TODAY'S TOTAL
# ============================================================

def today_summary():

    connection = get_connection()

    cursor = connection.cursor()

    today = datetime.now().strftime(
        "%Y-%m-%d"
    )

    cursor.execute("""
        SELECT

            COUNT(*),

            COALESCE(SUM(calories), 0),

            COALESCE(SUM(protein_g), 0),

            COALESCE(SUM(carbs_g), 0),

            COALESCE(SUM(fat_g), 0),

            COALESCE(SUM(fiber_g), 0),

            COALESCE(SUM(sugar_g), 0),

            COALESCE(SUM(sodium_mg), 0)

        FROM food_history

        WHERE consumed_at LIKE ?
    """, (

        today + "%",

    ))

    result = cursor.fetchone()

    connection.close()


    (
        meals,
        calories,
        protein,
        carbs,
        fat,
        fiber,
        sugar,
        sodium
    ) = result


    print("\n")
    print("=" * 60)
    print("TODAY'S NUTRITION")
    print("=" * 60)

    print(
        f"\nMeals:        {meals}"
    )

    print(
        f"Calories:     {calories:.2f} kcal"
    )

    print(
        f"Protein:      {protein:.2f} g"
    )

    print(
        f"Carbohydrates:{carbs:.2f} g"
    )

    print(
        f"Fat:          {fat:.2f} g"
    )

    print(
        f"Fiber:        {fiber:.2f} g"
    )

    print(
        f"Sugar:        {sugar:.2f} g"
    )

    print(
        f"Sodium:       {sodium:.2f} mg"
    )

    print("=" * 60)


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    initialize_database()

    print(
        "NutriVision AI history database initialized."
    )

    show_history()

    today_summary()