"""
NutriVision AI
Nutrition Tips & Recommendation Engine

Generates nutrition warnings, tips and healthier alternatives
from the nutrition values calculated by the system.
"""


# ============================================================
# FOOD-SPECIFIC INFORMATION
# ============================================================

FOOD_INFO = {

    "samosa": {
        "alternative": "Baked samosa or vegetable sandwich",
        "tips": [
            "Samosas are usually high in calories and fat because they are deep-fried.",
            "Consider reducing the portion size and adding vegetables or a protein-rich food."
        ]
    },

    "jalebi": {
        "alternative": "Fresh fruit or a small portion of fruit-based dessert",
        "tips": [
            "Jalebi is high in added sugar.",
            "Keep the portion small and avoid combining it with other sugary foods."
        ]
    },

    "paani_puri": {
        "alternative": "Homemade pani puri with more sprouts and less sweet chutney",
        "tips": [
            "Portion size and preparation method can significantly affect calories and sodium.",
            "Adding sprouts can improve the protein and fiber content."
        ]
    },

    "pakode": {
        "alternative": "Air-fried or baked vegetable snacks",
        "tips": [
            "Pakode absorb oil during frying, increasing their calorie and fat content.",
            "Try baked or air-fried versions for a lighter option."
        ]
    },

    "pizza": {
        "alternative": "Thin-crust vegetable pizza with a protein topping",
        "tips": [
            "Pizza can become high in calories, fat and sodium depending on toppings.",
            "Add vegetables and choose a moderate portion."
        ]
    },

    "burger": {
        "alternative": "Grilled vegetable or chicken burger with whole-grain bread",
        "tips": [
            "Burgers can be high in calories and saturated fat.",
            "Adding vegetables and choosing grilled fillings can make the meal more balanced."
        ]
    },

    "fried_rice": {
        "alternative": "Vegetable fried rice with less oil",
        "tips": [
            "Fried rice can contain significant amounts of oil and carbohydrates.",
            "Add vegetables and a protein source to make the meal more balanced."
        ]
    },

    "butter_naan": {
        "alternative": "Plain naan or whole-wheat roti",
        "tips": [
            "Butter naan can be high in calories and fat.",
            "Pair it with vegetables or a protein-rich curry."
        ]
    },

    "chai": {
        "alternative": "Unsweetened or lightly sweetened tea",
        "tips": [
            "Added sugar can significantly increase the calories in tea.",
            "Try gradually reducing the amount of sugar."
        ]
    },

    "chapati": {
        "alternative": "Whole-wheat chapati with vegetables and protein",
        "tips": [
            "Chapati can be part of a balanced meal.",
            "Pair it with vegetables and a protein source such as dal, paneer or curd."
        ]
    },

    "chole_bhature": {
        "alternative": "Chole with chapati or a smaller portion of bhatura",
        "tips": [
            "Bhatura is deep-fried and can considerably increase the calorie and fat content.",
            "Chole provides useful protein and fiber, so balance the meal with vegetables."
        ]
    },

    "dal_makhani": {
        "alternative": "Dal with less cream and butter",
        "tips": [
            "Dal provides protein and fiber.",
            "Reducing cream and butter can lower the overall calorie and fat content."
        ]
    },

    "dhokla": {
        "alternative": "Steamed dhokla with vegetables",
        "tips": [
            "Dhokla is generally a lighter snack compared with many deep-fried options.",
            "Pairing it with vegetables can make the meal more filling."
        ]
    },

    "idli": {
        "alternative": "Idli with sambar and vegetables",
        "tips": [
            "Idli is a relatively light carbohydrate source.",
            "Sambar can add protein, fiber and vegetables to the meal."
        ]
    },

    "kaathi_rolls": {
        "alternative": "Whole-wheat roll with vegetables and grilled protein",
        "tips": [
            "Rolls can become calorie-dense depending on sauces and fillings.",
            "Choose more vegetables and grilled fillings where possible."
        ]
    },

    "kadai_paneer": {
        "alternative": "Paneer with less cream/oil and more vegetables",
        "tips": [
            "Paneer provides protein but can also contribute significant fat.",
            "Balance the meal with vegetables and a moderate serving of carbohydrates."
        ]
    },

    "kulfi": {
        "alternative": "Fresh fruit or a smaller serving of kulfi",
        "tips": [
            "Kulfi is relatively high in calories and added sugar.",
            "Keep the serving moderate, especially if other sweets are eaten that day."
        ]
    },

    "masala_dosa": {
        "alternative": "Dosa with less oil and extra sambar",
        "tips": [
            "Masala dosa can be calorie-dense depending on oil and potato filling.",
            "Sambar adds vegetables and protein to the meal."
        ]
    },

    "momos": {
        "alternative": "Steamed vegetable or chicken momos",
        "tips": [
            "Steamed momos are generally a better choice than fried versions.",
            "Be mindful of high-sodium sauces."
        ]
    },

    "pav_bhaji": {
        "alternative": "Pav bhaji with less butter and more vegetables",
        "tips": [
            "Bhaji provides vegetables, but butter and pav can increase calories.",
            "Reduce butter and increase the vegetable portion for a more balanced meal."
        ]
    }
}


# ============================================================
# MAIN FUNCTION
# ============================================================

def generate_nutrition_tips(
    food,
    nutrition
):
    """
    Generate warnings, tips and healthier alternatives.

    Parameters
    ----------
    food : str
        Detected food class.

    nutrition : dict
        Nutrition values.

    Returns
    -------
    dict
        Nutrition recommendations.
    """

    food = str(food).lower().strip()

    calories = float(
        nutrition.get("calories", 0)
    )

    protein = float(
        nutrition.get(
            "protein_g",
            nutrition.get("protein", 0)
        )
    )

    carbs = float(
        nutrition.get(
            "carbs_g",
            nutrition.get(
                "carbohydrates_g",
                nutrition.get("carbohydrates", 0)
            )
        )
    )

    fat = float(
        nutrition.get(
            "fat_g",
            nutrition.get("fat", 0)
        )
    )

    fiber = float(
        nutrition.get(
            "fiber_g",
            nutrition.get("fiber", 0)
        )
    )

    sugar = float(
        nutrition.get(
            "sugar_g",
            nutrition.get("sugar", 0)
        )
    )

    sodium = float(
        nutrition.get(
            "sodium_mg",
            nutrition.get("sodium", 0)
        )
    )


    warnings = []
    tips = []


    # ========================================================
    # CALORIE ANALYSIS
    # ========================================================

    if calories >= 700:

        warnings.append({
            "type": "calories",
            "level": "high",
            "title": "High calorie meal",
            "message": (
                f"This serving contains approximately "
                f"{calories:.0f} kcal."
            )
        })

    elif calories >= 500:

        warnings.append({
            "type": "calories",
            "level": "moderate",
            "title": "Moderate-high calories",
            "message": (
                f"This serving contains approximately "
                f"{calories:.0f} kcal."
            )
        })


    # ========================================================
    # FAT ANALYSIS
    # ========================================================

    if fat >= 30:

        warnings.append({
            "type": "fat",
            "level": "high",
            "title": "High fat",
            "message": (
                f"This serving contains approximately "
                f"{fat:.1f} g of fat."
            )
        })


    # ========================================================
    # CARBOHYDRATE ANALYSIS
    # ========================================================

    if carbs >= 80:

        warnings.append({
            "type": "carbohydrates",
            "level": "high",
            "title": "High carbohydrates",
            "message": (
                f"This serving contains approximately "
                f"{carbs:.1f} g of carbohydrates."
            )
        })


    # ========================================================
    # SUGAR ANALYSIS
    # ========================================================

    if sugar >= 25:

        warnings.append({
            "type": "sugar",
            "level": "high",
            "title": "High sugar",
            "message": (
                f"This serving contains approximately "
                f"{sugar:.1f} g of sugar."
            )
        })


    # ========================================================
    # SODIUM ANALYSIS
    # ========================================================

    if sodium >= 800:

        warnings.append({
            "type": "sodium",
            "level": "high",
            "title": "High sodium",
            "message": (
                f"This serving contains approximately "
                f"{sodium:.0f} mg of sodium."
            )
        })


    # ========================================================
    # PROTEIN ANALYSIS
    # ========================================================

    if protein < 10:

        tips.append({
            "type": "protein",
            "title": "Consider adding protein",
            "message": (
                "Consider pairing this food with "
                "a protein-rich option such as dal, "
                "paneer, curd, eggs or sprouts."
            )
        })


    # ========================================================
    # FIBER ANALYSIS
    # ========================================================

    if fiber < 5:

        tips.append({
            "type": "fiber",
            "title": "Increase fiber",
            "message": (
                "Add vegetables, fruits, legumes or "
                "whole grains to increase fiber intake."
            )
        })


    # ========================================================
    # FOOD-SPECIFIC TIPS
    # ========================================================

    food_info = FOOD_INFO.get(food)

    alternative = None

    if food_info:

        alternative = food_info["alternative"]

        for tip in food_info["tips"]:

            tips.append({
                "type": "food",
                "title": "Food-specific tip",
                "message": tip
            })


    # ========================================================
    # GENERAL BALANCE TIP
    # ========================================================

    if protein < 15 and fiber < 7:

        tips.append({
            "type": "balance",
            "title": "Balance your meal",
            "message": (
                "This meal is relatively low in protein "
                "and fiber. Consider adding vegetables "
                "and a protein-rich food."
            )
        })


    # ========================================================
    # OVERALL SCORE
    # ========================================================

    score = 100

    if calories >= 700:
        score -= 20
    elif calories >= 500:
        score -= 10

    if fat >= 30:
        score -= 15

    if sugar >= 25:
        score -= 15

    if sodium >= 800:
        score -= 15

    if protein < 10:
        score -= 10

    if fiber < 5:
        score -= 10

    score = max(0, min(100, score))


    if score >= 80:
        rating = "Good"

    elif score >= 60:
        rating = "Moderate"

    else:
        rating = "Needs improvement"


    # ========================================================
    # RETURN RESULT
    # ========================================================

    return {

        "score": score,

        "rating": rating,

        "warnings": warnings,

        "tips": tips,

        "healthier_alternative": alternative

    }