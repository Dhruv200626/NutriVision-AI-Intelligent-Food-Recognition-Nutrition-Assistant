import os
import sys
import json

from PIL import Image

import torch
import torch.nn as nn
from torchvision import transforms, models

from history import (
    initialize_database,
    save_food
)


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "nutrivision_food_classifier.pth"
)

NUTRITION_PATH = os.path.join(
    BASE_DIR,
    "nutrition",
    "food_nutrition.json"
)

SERVING_PATH = os.path.join(
    BASE_DIR,
    "nutrition",
    "serving_sizes.json"
)


# ============================================================
# DEVICE
# ============================================================

DEVICE = torch.device(
    "cuda"
    if torch.cuda.is_available()
    else "cpu"
)


# ============================================================
# IMAGE TRANSFORM
# ============================================================

transform = transforms.Compose([

    transforms.Resize(
        (224, 224)
    ),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[
            0.485,
            0.456,
            0.406
        ],

        std=[
            0.229,
            0.224,
            0.225
        ]
    )
])


# ============================================================
# LOAD MODEL
# ============================================================

def load_model():

    print("\nLoading trained model...")

    if not os.path.exists(MODEL_PATH):

        raise FileNotFoundError(
            f"Model not found:\n{MODEL_PATH}"
        )

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE
    )

    classes = checkpoint["classes"]

    model = models.efficientnet_b0(
        weights=None
    )

    model.classifier[1] = nn.Linear(
        model.classifier[1].in_features,
        len(classes)
    )

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    model = model.to(
        DEVICE
    )

    model.eval()

    print("Model loaded successfully.")

    return model, classes


# ============================================================
# LOAD NUTRITION DATABASE
# ============================================================

def load_database():

    print("Loading nutrition database...")

    if not os.path.exists(NUTRITION_PATH):

        raise FileNotFoundError(
            f"Nutrition database not found:\n{NUTRITION_PATH}"
        )

    if not os.path.exists(SERVING_PATH):

        raise FileNotFoundError(
            f"Serving database not found:\n{SERVING_PATH}"
        )

    with open(
        NUTRITION_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        nutrition = json.load(file)


    with open(
        SERVING_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        servings = json.load(file)


    print("Nutrition database loaded.")

    return nutrition, servings


# ============================================================
# PREDICT FOOD
# ============================================================

def predict_food(
    image_path,
    model,
    classes
):

    print("\nRunning AI prediction...")

    image = Image.open(
        image_path
    ).convert("RGB")

    image_tensor = transform(
        image
    ).unsqueeze(0)

    image_tensor = image_tensor.to(
        DEVICE
    )


    with torch.no_grad():

        outputs = model(
            image_tensor
        )

        probabilities = torch.softmax(
            outputs,
            dim=1
        )


        top_probabilities, top_indices = torch.topk(
            probabilities,
            k=3
        )


    # --------------------------------------------------------
    # BEST PREDICTION
    # --------------------------------------------------------

    best_index = (
        top_indices[0][0].item()
    )

    best_food = classes[
        best_index
    ]

    best_confidence = (
        top_probabilities[0][0].item()
        * 100
    )


    # --------------------------------------------------------
    # TOP 3
    # --------------------------------------------------------

    top_predictions = []


    for i in range(3):

        index = (
            top_indices[0][i].item()
        )

        confidence = (
            top_probabilities[0][i].item()
            * 100
        )


        top_predictions.append({

            "food":
                classes[index],

            "confidence":
                round(
                    confidence,
                    2
                )
        })


    return (
        best_food,
        best_confidence,
        top_predictions
    )


# ============================================================
# GET QUANTITY
# ============================================================

def get_quantity():

    while True:

        try:

            quantity = int(
                input(
                    "\nHow many did you eat? "
                )
            )

            if quantity > 0:

                return quantity

            print(
                "Quantity must be greater than 0."
            )

        except ValueError:

            print(
                "Please enter a valid number."
            )


# ============================================================
# GET SERVING SIZE
# ============================================================

def get_size():

    print("\nSelect serving size:")

    print(
        "1. Small"
    )

    print(
        "2. Medium"
    )

    print(
        "3. Large"
    )


    sizes = {

        "1": "small",

        "2": "medium",

        "3": "large"
    }


    while True:

        choice = input(
            "\nEnter choice (1-3): "
        ).strip()


        if choice in sizes:

            return sizes[choice]


        print(
            "Please enter 1, 2 or 3."
        )


# ============================================================
# CALCULATE NUTRITION
# ============================================================

def calculate_nutrition(
    food,
    size,
    quantity,
    nutrition,
    servings
):

    if food not in nutrition:

        return None


    if food not in servings:

        return None


    if size not in servings[food]:

        return None


    # --------------------------------------------------------
    # GRAMS PER ITEM
    # --------------------------------------------------------

    grams_per_item = servings[
        food
    ][size]


    total_grams = (
        grams_per_item
        * quantity
    )


    # --------------------------------------------------------
    # DATABASE SERVING
    # --------------------------------------------------------

    database_grams = nutrition[
        food
    ]["serving_grams"]


    # --------------------------------------------------------
    # SCALE
    # --------------------------------------------------------

    scale = (
        total_grams
        / database_grams
    )


    data = nutrition[
        food
    ]


    # --------------------------------------------------------
    # FINAL NUTRITION
    # --------------------------------------------------------

    result = {

        "food":
            food,

        "size":
            size,

        "quantity":
            quantity,

        "total_grams":
            total_grams,

        "calories":
            round(
                data["calories"]
                * scale,
                2
            ),

        "protein_g":
            round(
                data["protein_g"]
                * scale,
                2
            ),

        "carbs_g":
            round(
                data["carbs_g"]
                * scale,
                2
            ),

        "fat_g":
            round(
                data["fat_g"]
                * scale,
                2
            ),

        "fiber_g":
            round(
                data["fiber_g"]
                * scale,
                2
            ),

        "sugar_g":
            round(
                data["sugar_g"]
                * scale,
                2
            ),

        "sodium_mg":
            round(
                data["sodium_mg"]
                * scale,
                2
            )
    }


    return result


# ============================================================
# DISPLAY PREDICTION
# ============================================================

def display_prediction(
    food,
    confidence,
    top_predictions
):

    print("\n")

    print("=" * 70)

    print(
        "NUTRIVISION AI - FOOD PREDICTION"
    )

    print("=" * 70)


    print(
        f"\nFood detected: "
        f"{food}"
    )


    print(
        f"AI Confidence: "
        f"{confidence:.2f}%"
    )


    print("\nTop 3 predictions:")

    print("-" * 45)


    for index, prediction in enumerate(
        top_predictions,
        start=1
    ):

        print(
            f"{index}. "
            f"{prediction['food']:20}"
            f"{prediction['confidence']:.2f}%"
        )


# ============================================================
# DISPLAY NUTRITION
# ============================================================

def display_nutrition(
    result
):

    print("\nServing Information:")

    print("-" * 45)


    print(
        f"Size: "
        f"{result['size'].title()}"
    )


    print(
        f"Quantity: "
        f"{result['quantity']}"
    )


    print(
        f"Estimated weight: "
        f"{result['total_grams']} g"
    )


    print("\nNutrition:")

    print("-" * 45)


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


# ============================================================
# SAVE FOOD
# ============================================================

def ask_to_save(
    food,
    confidence,
    quantity,
    size,
    result
):

    print("\n")

    print(
        "Save this food to your history?"
    )

    print(
        "1. Yes"
    )

    print(
        "2. No"
    )


    while True:

        choice = input(
            "\nEnter choice: "
        ).strip()


        if choice == "1":

            save_food(

                food=food,

                confidence=confidence,

                quantity=quantity,

                serving_size=size,

                weight_g=result[
                    "total_grams"
                ],

                calories=result[
                    "calories"
                ],

                protein_g=result[
                    "protein_g"
                ],

                carbs_g=result[
                    "carbs_g"
                ],

                fat_g=result[
                    "fat_g"
                ],

                fiber_g=result[
                    "fiber_g"
                ],

                sugar_g=result[
                    "sugar_g"
                ],

                sodium_mg=result[
                    "sodium_mg"
                ]
            )

            return


        elif choice == "2":

            print(
                "\nFood was not saved."
            )

            return


        else:

            print(
                "Please enter 1 or 2."
            )


# ============================================================
# MAIN
# ============================================================

def main():

    print("\n")

    print("=" * 70)

    print(
        "NUTRIVISION AI - COMPLETE FOOD ANALYZER"
    )

    print("=" * 70)


    # --------------------------------------------------------
    # CHECK IMAGE
    # --------------------------------------------------------

    if len(sys.argv) < 2:

        print(
            "\nUsage:"
        )

        print(
            'python src\\food_analyzer.py '
            '"path\\to\\image.jpg"'
        )

        return


    image_path = sys.argv[1]


    if not os.path.exists(
        image_path
    ):

        print(
            "\nERROR: Image not found:"
        )

        print(
            image_path
        )

        return


    # --------------------------------------------------------
    # INITIALIZE DATABASE
    # --------------------------------------------------------

    initialize_database()


    # --------------------------------------------------------
    # DEVICE
    # --------------------------------------------------------

    print(
        f"\nDevice: {DEVICE}"
    )


    if torch.cuda.is_available():

        print(
            "GPU: "
            f"{torch.cuda.get_device_name(0)}"
        )


        print(
            f"CUDA: "
            f"{torch.version.cuda}"
        )


    else:

        print(
            "GPU not available. "
            "Using CPU."
        )


    # --------------------------------------------------------
    # LOAD EVERYTHING
    # --------------------------------------------------------

    try:

        model, classes = load_model()

        nutrition, servings = (
            load_database()
        )

    except Exception as error:

        print(
            f"\nERROR while loading:\n{error}"
        )

        return


    # --------------------------------------------------------
    # PREDICT
    # --------------------------------------------------------

    try:

        (
            food,
            confidence,
            top_predictions
        ) = predict_food(

            image_path,

            model,

            classes
        )

    except Exception as error:

        print(
            f"\nERROR during prediction:\n{error}"
        )

        return


    # --------------------------------------------------------
    # DISPLAY PREDICTION
    # --------------------------------------------------------

    display_prediction(

        food,

        confidence,

        top_predictions
    )


    # --------------------------------------------------------
    # USER INPUT
    # --------------------------------------------------------

    quantity = get_quantity()

    size = get_size()


    # --------------------------------------------------------
    # CALCULATE
    # --------------------------------------------------------

    result = calculate_nutrition(

        food,

        size,

        quantity,

        nutrition,

        servings
    )


    if result is None:

        print(
            "\nERROR: Nutrition information "
            "is not available for this food."
        )

        return


    # --------------------------------------------------------
    # DISPLAY NUTRITION
    # --------------------------------------------------------

    display_nutrition(
        result
    )


    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    ask_to_save(

        food,

        confidence,

        quantity,

        size,

        result
    )


    print("\n")

    print("=" * 70)

    print(
        "Analysis complete!"
    )

    print("=" * 70)


# ============================================================
# START PROGRAM
# ============================================================

if __name__ == "__main__":

    main()