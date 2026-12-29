import sqlite3
import os
from datetime import datetime


# ============================================================
# PATH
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
# GET TODAY'S NUTRITION
# ============================================================

def get_today_nutrition():

    connection = sqlite3.connect(
        DB_PATH
    )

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

    return result


# ============================================================
# NUTRITION SCORE
# ============================================================

def calculate_score(
    calories,
    protein,
    fiber,
    sugar,
    sodium
):

    score = 100


    # Protein
    if protein < 40:

        score -= 15

    elif protein < 60:

        score -= 8


    # Fiber
    if fiber < 15:

        score -= 15

    elif fiber < 25:

        score -= 7


    # Sugar
    if sugar > 60:

        score -= 15

    elif sugar > 40:

        score -= 7


    # Sodium
    if sodium > 2300:

        score -= 15

    elif sodium > 1800:

        score -= 7


    # Very high calories
    if calories > 3000:

        score -= 10


    score = max(
        0,
        min(100, score)
    )

    return score


# ============================================================
# GENERATE ADVICE
# ============================================================

def generate_advice(
    calories,
    protein,
    carbs,
    fat,
    fiber,
    sugar,
    sodium
):

    advice = []


    # --------------------------------------------------------
    # PROTEIN
    # --------------------------------------------------------

    if protein < 40:

        advice.append(
            "Protein intake is low. "
            "Consider adding dal, paneer, "
            "eggs, milk or other protein-rich foods."
        )

    elif protein < 60:

        advice.append(
            "Your protein intake could be improved. "
            "Consider adding a protein-rich food "
            "to your next meal."
        )

    else:

        advice.append(
            "Good protein intake based on today's "
            "logged foods."
        )


    # --------------------------------------------------------
    # FIBER
    # --------------------------------------------------------

    if fiber < 15:

        advice.append(
            "Fiber intake is low. "
            "Add vegetables, fruits, legumes "
            "or whole grains."
        )

    elif fiber < 25:

        advice.append(
            "Try to increase fiber slightly "
            "with vegetables, fruits or legumes."
        )

    else:

        advice.append(
            "Good fiber intake."
        )


    # --------------------------------------------------------
    # SUGAR
    # --------------------------------------------------------

    if sugar > 60:

        advice.append(
            "Sugar intake is high. "
            "Consider reducing sugary drinks "
            "and desserts."
        )

    elif sugar > 40:

        advice.append(
            "Keep an eye on added sugar "
            "in drinks and desserts."
        )

    else:

        advice.append(
            "Sugar intake from logged foods "
            "is currently moderate."
        )


    # --------------------------------------------------------
    # SODIUM
    # --------------------------------------------------------

    if sodium > 2300:

        advice.append(
            "Sodium intake is high. "
            "Consider reducing very salty "
            "or highly processed foods."
        )

    elif sodium > 1800:

        advice.append(
            "Sodium intake is getting high. "
            "Watch salty foods in your next meals."
        )

    else:

        advice.append(
            "Sodium intake is within a moderate "
            "range based on logged foods."
        )


    # --------------------------------------------------------
    # CALORIES
    # --------------------------------------------------------

    if calories > 3000:

        advice.append(
            "Today's logged calorie intake is high. "
            "Consider balancing later meals "
            "with lighter foods."
        )

    elif calories < 1000:

        advice.append(
            "Very few calories have been logged today. "
            "Make sure you are eating enough "
            "nutritious food for your needs."
        )


    return advice


# ============================================================
# DISPLAY REPORT
# ============================================================

def display_report():

    result = get_today_nutrition()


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

    print("=" * 70)

    print(
        "NUTRIVISION AI - DAILY NUTRITION ADVISOR"
    )

    print("=" * 70)


    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    print("\nTODAY'S SUMMARY")

    print("-" * 45)

    print(
        f"Meals:          {meals}"
    )

    print(
        f"Calories:       {calories:.2f} kcal"
    )

    print(
        f"Protein:        {protein:.2f} g"
    )

    print(
        f"Carbohydrates:  {carbs:.2f} g"
    )

    print(
        f"Fat:            {fat:.2f} g"
    )

    print(
        f"Fiber:          {fiber:.2f} g"
    )

    print(
        f"Sugar:          {sugar:.2f} g"
    )

    print(
        f"Sodium:         {sodium:.2f} mg"
    )


    # --------------------------------------------------------
    # SCORE
    # --------------------------------------------------------

    score = calculate_score(
        calories,
        protein,
        fiber,
        sugar,
        sodium
    )


    print("\n")

    print(
        f"NUTRITION SCORE: "
        f"{score}/100"
    )


    # --------------------------------------------------------
    # ADVICE
    # --------------------------------------------------------

    advice = generate_advice(

        calories,
        protein,
        carbs,
        fat,
        fiber,
        sugar,
        sodium
    )


    print("\nAI FOOD ADVICE")

    print("-" * 45)


    for index, message in enumerate(
        advice,
        start=1
    ):

        print(
            f"{index}. {message}"
        )


    print("\n")

    print("=" * 70)

    print(
        "Advisor analysis complete!"
    )

    print("=" * 70)


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    if not os.path.exists(DB_PATH):

        print(
            "History database does not exist."
        )

        print(
            "Run food_analyzer.py first."
        )

    else:

        display_report()