import json
import os


# ============================================================
# PATHS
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

SERVING_FILE = os.path.join(
    BASE_DIR,
    "nutrition",
    "serving_sizes.json"
)


# ============================================================
# LOAD JSON
# ============================================================

def load_json(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# CALCULATE
# ============================================================

def calculate(
    food,
    size,
    quantity
):

    nutrition = load_json(
        NUTRITION_FILE
    )

    serving_sizes = load_json(
        SERVING_FILE
    )

    food = food.lower().strip()
    size = size.lower().strip()

    if food not in nutrition:
        raise ValueError(
            f"{food} not found in nutrition database."
        )

    if food not in serving_sizes:
        raise ValueError(
            f"{food} not found in serving database."
        )

    if size not in serving_sizes[food]:
        raise ValueError(
            "Size must be small, medium or large."
        )

    if quantity <= 0:
        raise ValueError(
            "Quantity must be greater than 0."
        )


    # --------------------------------------------------------
    # Current database serving
    # --------------------------------------------------------

    database_serving_grams = nutrition[
        food
    ]["serving_grams"]


    database_serving_calories = nutrition[
        food
    ]["calories"]


    # --------------------------------------------------------
    # User selected serving
    # --------------------------------------------------------

    grams_per_item = serving_sizes[
        food
    ][size]

    total_grams = (
        grams_per_item * quantity
    )


    # --------------------------------------------------------
    # Scaling factor
    # --------------------------------------------------------

    scaling_factor = (
        total_grams /
        database_serving_grams
    )


    result = {

        "food": food,

        "size": size,

        "quantity": quantity,

        "total_grams": total_grams,

        "calories": round(
            nutrition[food]["calories"]
            * scaling_factor,
            2
        ),

        "protein_g": round(
            nutrition[food]["protein_g"]
            * scaling_factor,
            2
        ),

        "carbs_g": round(
            nutrition[food]["carbs_g"]
            * scaling_factor,
            2
        ),

        "fat_g": round(
            nutrition[food]["fat_g"]
            * scaling_factor,
            2
        ),

        "fiber_g": round(
            nutrition[food]["fiber_g"]
            * scaling_factor,
            2
        ),

        "sugar_g": round(
            nutrition[food]["sugar_g"]
            * scaling_factor,
            2
        ),

        "sodium_mg": round(
            nutrition[food]["sodium_mg"]
            * scaling_factor,
            2
        )
    }

    return result


# ============================================================
# DISPLAY
# ============================================================

def display(result):

    print("\n")
    print("=" * 60)
    print("NUTRIVISION AI - SERVING CALCULATOR")
    print("=" * 60)

    print(
        f"\nFood: {result['food']}"
    )

    print(
        f"Size: {result['size'].title()}"
    )

    print(
        f"Quantity: {result['quantity']}"
    )

    print(
        f"Estimated weight: "
        f"{result['total_grams']} g"
    )

    print("\nNutrition")
    print("-" * 60)

    print(
        f"Calories:       "
        f"{result['calories']} kcal"
    )

    print(
        f"Protein:        "
        f"{result['protein_g']} g"
    )

    print(
        f"Carbohydrates:  "
        f"{result['carbs_g']} g"
    )

    print(
        f"Fat:            "
        f"{result['fat_g']} g"
    )

    print(
        f"Fiber:          "
        f"{result['fiber_g']} g"
    )

    print(
        f"Sugar:          "
        f"{result['sugar_g']} g"
    )

    print(
        f"Sodium:         "
        f"{result['sodium_mg']} mg"
    )

    print("=" * 60)


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    result = calculate(
        food="samosa",
        size="medium",
        quantity=3
    )

    display(result)