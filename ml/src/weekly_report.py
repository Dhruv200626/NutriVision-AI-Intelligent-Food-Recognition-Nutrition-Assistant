import sqlite3
import os

import pandas as pd
import matplotlib.pyplot as plt

from datetime import datetime, timedelta


# ============================================================
# PATHS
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

RESULTS_DIR = os.path.join(
    BASE_DIR,
    "results"
)


# Create results directory
os.makedirs(
    RESULTS_DIR,
    exist_ok=True
)


# ============================================================
# LOAD HISTORY
# ============================================================

def load_history():

    connection = sqlite3.connect(
        DB_PATH
    )

    query = """
        SELECT
            food,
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

        FROM food_history

        ORDER BY consumed_at ASC
    """

    dataframe = pd.read_sql_query(
        query,
        connection
    )

    connection.close()

    return dataframe


# ============================================================
# PREPARE DATA
# ============================================================

def prepare_data(dataframe):

    if dataframe.empty:

        return dataframe


    dataframe["consumed_at"] = pd.to_datetime(
        dataframe["consumed_at"]
    )


    dataframe["date"] = (
        dataframe["consumed_at"]
        .dt.date
    )


    dataframe["day"] = (
        dataframe["consumed_at"]
        .dt.strftime("%A")
    )


    return dataframe


# ============================================================
# GET LAST 7 DAYS
# ============================================================

def get_last_7_days(dataframe):

    today = datetime.now().date()

    start_date = (
        today - timedelta(days=6)
    )


    dataframe = dataframe[
        (dataframe["date"] >= start_date)
        &
        (dataframe["date"] <= today)
    ]


    return dataframe


# ============================================================
# DAILY SUMMARY
# ============================================================

def create_daily_summary(dataframe):

    if dataframe.empty:

        return pd.DataFrame()


    summary = dataframe.groupby(
        "date"
    ).agg({

        "calories": "sum",

        "protein_g": "sum",

        "carbs_g": "sum",

        "fat_g": "sum",

        "fiber_g": "sum",

        "sugar_g": "sum",

        "sodium_mg": "sum"

    }).reset_index()


    return summary


# ============================================================
# WEEKLY STATISTICS
# ============================================================

def calculate_statistics(
    dataframe
):

    if dataframe.empty:

        return None


    total_meals = len(
        dataframe
    )


    total_calories = dataframe[
        "calories"
    ].sum()


    total_protein = dataframe[
        "protein_g"
    ].sum()


    total_carbs = dataframe[
        "carbs_g"
    ].sum()


    total_fat = dataframe[
        "fat_g"
    ].sum()


    total_fiber = dataframe[
        "fiber_g"
    ].sum()


    total_sugar = dataframe[
        "sugar_g"
    ].sum()


    total_sodium = dataframe[
        "sodium_mg"
    ].sum()


    days = (
        dataframe["date"]
        .nunique()
    )


    if days == 0:

        days = 1


    statistics = {

        "total_meals":
            total_meals,

        "total_calories":
            total_calories,

        "total_protein":
            total_protein,

        "total_carbs":
            total_carbs,

        "total_fat":
            total_fat,

        "total_fiber":
            total_fiber,

        "total_sugar":
            total_sugar,

        "total_sodium":
            total_sodium,

        "average_calories":
            total_calories / days,

        "average_protein":
            total_protein / days,

        "average_carbs":
            total_carbs / days,

        "average_fat":
            total_fat / days,

        "average_fiber":
            total_fiber / days,

        "average_sugar":
            total_sugar / days,

        "average_sodium":
            total_sodium / days
    }


    return statistics


# ============================================================
# CALORIE CHART
# ============================================================

def create_calorie_chart(
    daily_summary
):

    if daily_summary.empty:

        return


    plt.figure(
        figsize=(10, 5)
    )


    plt.plot(
        daily_summary["date"].astype(str),
        daily_summary["calories"],
        marker="o"
    )


    plt.title(
        "NutriVision AI - Daily Calories"
    )


    plt.xlabel(
        "Date"
    )


    plt.ylabel(
        "Calories (kcal)"
    )


    plt.xticks(
        rotation=45
    )


    plt.tight_layout()


    output_path = os.path.join(
        RESULTS_DIR,
        "weekly_calories.png"
    )


    plt.savefig(
        output_path,
        dpi=150
    )


    plt.close()


    print(
        f"\n✓ Saved: {output_path}"
    )


# ============================================================
# MACRO CHART
# ============================================================

def create_macro_chart(
    daily_summary
):

    if daily_summary.empty:

        return


    plt.figure(
        figsize=(10, 5)
    )


    plt.plot(
        daily_summary["date"].astype(str),
        daily_summary["protein_g"],
        marker="o",
        label="Protein"
    )


    plt.plot(
        daily_summary["date"].astype(str),
        daily_summary["carbs_g"],
        marker="o",
        label="Carbohydrates"
    )


    plt.plot(
        daily_summary["date"].astype(str),
        daily_summary["fat_g"],
        marker="o",
        label="Fat"
    )


    plt.plot(
        daily_summary["date"].astype(str),
        daily_summary["fiber_g"],
        marker="o",
        label="Fiber"
    )


    plt.title(
        "NutriVision AI - Weekly Macronutrients"
    )


    plt.xlabel(
        "Date"
    )


    plt.ylabel(
        "Amount (g)"
    )


    plt.xticks(
        rotation=45
    )


    plt.legend()


    plt.tight_layout()


    output_path = os.path.join(
        RESULTS_DIR,
        "weekly_macros.png"
    )


    plt.savefig(
        output_path,
        dpi=150
    )


    plt.close()


    print(
        f"✓ Saved: {output_path}"
    )


# ============================================================
# FOOD FREQUENCY
# ============================================================

def food_frequency(
    dataframe
):

    if dataframe.empty:

        return


    frequency = (
        dataframe["food"]
        .value_counts()
    )


    print("\nMOST CONSUMED FOODS")

    print("-" * 45)


    for food, count in frequency.head(10).items():

        print(
            f"{food:20} {count} meal(s)"
        )


# ============================================================
# DISPLAY REPORT
# ============================================================

def display_report(
    statistics,
    daily_summary
):

    print("\n")

    print("=" * 70)

    print(
        "NUTRIVISION AI - WEEKLY ANALYTICS"
    )

    print("=" * 70)


    print("\n7-DAY SUMMARY")

    print("-" * 45)


    print(
        f"Total meals:       "
        f"{statistics['total_meals']}"
    )


    print(
        f"Total calories:    "
        f"{statistics['total_calories']:.2f} kcal"
    )


    print(
        f"Total protein:     "
        f"{statistics['total_protein']:.2f} g"
    )


    print(
        f"Total carbs:       "
        f"{statistics['total_carbs']:.2f} g"
    )


    print(
        f"Total fat:         "
        f"{statistics['total_fat']:.2f} g"
    )


    print(
        f"Total fiber:       "
        f"{statistics['total_fiber']:.2f} g"
    )


    print(
        f"Total sugar:       "
        f"{statistics['total_sugar']:.2f} g"
    )


    print(
        f"Total sodium:      "
        f"{statistics['total_sodium']:.2f} mg"
    )


    print("\nDAILY AVERAGE")

    print("-" * 45)


    print(
        f"Calories:          "
        f"{statistics['average_calories']:.2f} kcal"
    )


    print(
        f"Protein:           "
        f"{statistics['average_protein']:.2f} g"
    )


    print(
        f"Carbohydrates:     "
        f"{statistics['average_carbs']:.2f} g"
    )


    print(
        f"Fat:               "
        f"{statistics['average_fat']:.2f} g"
    )


    print(
        f"Fiber:             "
        f"{statistics['average_fiber']:.2f} g"
    )


    print(
        f"Sugar:             "
        f"{statistics['average_sugar']:.2f} g"
    )


    print(
        f"Sodium:            "
        f"{statistics['average_sodium']:.2f} mg"
    )


    # --------------------------------------------------------
    # BEST / WORST DAYS
    # --------------------------------------------------------

    if not daily_summary.empty:

        highest = daily_summary.loc[
            daily_summary["calories"].idxmax()
        ]

        lowest = daily_summary.loc[
            daily_summary["calories"].idxmin()
        ]


        print("\nCALORIE TRENDS")

        print("-" * 45)


        print(
            f"Highest calorie day: "
            f"{highest['date']} "
            f"({highest['calories']:.0f} kcal)"
        )


        print(
            f"Lowest calorie day:  "
            f"{lowest['date']} "
            f"({lowest['calories']:.0f} kcal)"
        )


# ============================================================
# MAIN
# ============================================================

def main():

    print("\n")

    print(
        "Loading NutriVision history..."
    )


    if not os.path.exists(
        DB_PATH
    ):

        print(
            "\nERROR: Database not found."
        )

        print(
            DB_PATH
        )

        return


    dataframe = load_history()


    if dataframe.empty:

        print(
            "\nNo food history available."
        )

        print(
            "Analyze and save some foods first."
        )

        return


    dataframe = prepare_data(
        dataframe
    )


    dataframe = get_last_7_days(
        dataframe
    )


    if dataframe.empty:

        print(
            "\nNo food records in the last 7 days."
        )

        return


    daily_summary = create_daily_summary(
        dataframe
    )


    statistics = calculate_statistics(
        dataframe
    )


    display_report(
        statistics,
        daily_summary
    )


    food_frequency(
        dataframe
    )


    print("\nGENERATING CHARTS...")

    print("-" * 45)


    create_calorie_chart(
        daily_summary
    )


    create_macro_chart(
        daily_summary
    )


    print("\n")

    print("=" * 70)

    print(
        "Weekly analytics complete!"
    )

    print("=" * 70)


# ============================================================
# START
# ============================================================

if __name__ == "__main__":

    main()