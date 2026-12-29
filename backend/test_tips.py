from nutrition_tips import generate_nutrition_tips


nutrition = {
    "calories": 750,
    "protein_g": 12,
    "carbs_g": 90,
    "fat_g": 37.5,
    "fiber_g": 7.5,
    "sugar_g": 3,
    "sodium_mg": 900
}


result = generate_nutrition_tips(
    "samosa",
    nutrition
)


print("=" * 60)
print("NUTRIVISION AI - NUTRITION TIPS")
print("=" * 60)

print()
print("Score:", result["score"])
print("Rating:", result["rating"])

print()
print("WARNINGS")
print("-" * 60)

for warning in result["warnings"]:

    print(
        f"[{warning['level'].upper()}] "
        f"{warning['title']}: "
        f"{warning['message']}"
    )


print()
print("TIPS")
print("-" * 60)

for tip in result["tips"]:

    print(
        f"• {tip['message']}"
    )


print()
print("HEALTHIER ALTERNATIVE")
print("-" * 60)

print(
    result["healthier_alternative"]
)

print()
print("=" * 60)