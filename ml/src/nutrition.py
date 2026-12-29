import json
import os


# ============================================================
# PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

NUTRITION_FILE = os.path.join(
    BASE_DIR,
    "nutrition",
    "food_nutrition.json"
)


# ============================================================
# LOAD DATABASE
# ============================================================

def load_nutrition_database():

    with open(
        NUTRITION_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# GET FOOD INFORMATION
# ============================================================

def get_food_nutrition(food_name):

    database = load_nutrition_database()

    food_name = food_name.lower().strip()

    if food_name not in database:

        return None

    return database[food_name]


# ============================================================
# CALCULATE NUTRITION
# ============================================================

def calculate_nutrition(
    food_name,
    quantity=1
):

    food = get_food_nutrition(
        food_name
    )

    if food is None:

        raise ValueError(
            f"Food '{food_name}' "
            f"not found in nutrition database."
        )


    result = {

        "food": food_name,

        "quantity": quantity,

        "serving_name":
            food["serving_name"],

        "serving_grams":
            food["serving_grams"],

        "calories":
            round(
                food["calories"] * quantity,
                2
            ),

        "protein_g":
            round(
                food["protein_g"] * quantity,
                2
            ),

        "carbs_g":
            round(
                food["carbs_g"] * quantity,
                2
            ),

        "fat_g":
            round(
                food["fat_g"] * quantity,
                2
            ),

        "fiber_g":
            round(
                food["fiber_g"] * quantity,
                2
            ),

        "sugar_g":
            round(
                food["sugar_g"] * quantity,
                2
            ),

        "sodium_mg":
            round(
                food["sodium_mg"] * quantity,
                2
            )
    }

    return result


# ============================================================
# DISPLAY NUTRITION
# ============================================================

def display_nutrition(
    nutrition
):

    print("\n")
    print("=" * 50)
    print("NUTRITION INFORMATION")
    print("=" * 50)

    print(
        f"\nFood: "
        f"{nutrition['food']}"
    )

    print(
        f"Quantity: "
        f"{nutrition['quantity']}"
    )

    print(
        f"Serving: "
        f"{nutrition['serving_name']}"
    )

    print(
        f"Serving weight: "
        f"{nutrition['serving_grams']} g"
    )

    print("\nNutrients:")
    print("-" * 50)

    print(
        f"Calories:     "
        f"{nutrition['calories']} kcal"
    )

    print(
        f"Protein:      "
        f"{nutrition['protein_g']} g"
    )

    print(
        f"Carbohydrates:"
        f" {nutrition['carbs_g']} g"
    )

    print(
        f"Fat:          "
        f"{nutrition['fat_g']} g"
    )

    print(
        f"Fiber:        "
        f"{nutrition['fiber_g']} g"
    )

    print(
        f"Sugar:        "
        f"{nutrition['sugar_g']} g"
    )

    print(
        f"Sodium:       "
        f"{nutrition['sodium_mg']} mg"
    )

    print("=" * 50)


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print(
        "NutriVision AI - Nutrition Engine"
    )

    nutrition = calculate_nutrition(
        "samosa",
        quantity=2
    )

    display_nutrition(
        nutrition
    )