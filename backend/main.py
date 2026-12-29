import os
import sys

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException
)

from fastapi.middleware.cors import CORSMiddleware

# ============================================================
# IMPORT NUTRITION TIPS ENGINE
# ============================================================

from backend.nutrition_tips import generate_nutrition_tips


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

ML_DIR = os.path.join(
    BASE_DIR,
    "ml"
)

SRC_DIR = os.path.join(
    ML_DIR,
    "src"
)

UPLOAD_DIR = os.path.join(
    BASE_DIR,
    "backend",
    "uploads"
)


# Create uploads directory

os.makedirs(
    UPLOAD_DIR,
    exist_ok=True
)


# ============================================================
# ADD ML SRC TO PYTHON PATH
# ============================================================

if SRC_DIR not in sys.path:

    sys.path.insert(
        0,
        SRC_DIR
    )


# ============================================================
# IMPORT MACHINE LEARNING FUNCTIONS
# ============================================================

try:

    from food_analyzer import (
        load_model,
        load_database,
        predict_food,
        calculate_nutrition
    )

except ImportError as error:

    print(
        "\nERROR: Could not import food_analyzer."
    )

    print(error)

    raise


# ============================================================
# IMPORT DATABASE
# ============================================================

try:

    from backend.database.database import (
        init_database,
        save_food_analysis,
        get_food_history,
        get_daily_summary
    )

except ImportError as error:

    print(
        "\nERROR: Could not import database."
    )

    print(error)

    raise


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(

    title="NutriVision AI",

    description=(
        "AI-powered food recognition, "
        "nutrition analysis and food history system."
    ),

    version="1.0.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(

    CORSMiddleware,

    allow_origins=["*"],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"]
)


# ============================================================
# GLOBAL AI OBJECTS
# ============================================================

model = None

classes = None

nutrition = None

servings = None


# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
def startup_event():

    global model
    global classes
    global nutrition
    global servings


    print("\n")

    print("=" * 70)

    print(
        "             NUTRIVISION AI"
    )

    print("=" * 70)


    # --------------------------------------------------------
    # DATABASE
    # --------------------------------------------------------

    print(
        "\nInitializing database..."
    )

    init_database()

    print(
        "✓ SQLite database ready"
    )


    # --------------------------------------------------------
    # AI MODEL
    # --------------------------------------------------------

    print(
        "\nLoading AI model..."
    )

    try:

        model, classes = load_model()

        print(
            "✓ EfficientNet-B0 loaded"
        )

        print(
            f"✓ Classes: {len(classes)}"
        )

    except Exception as error:

        print(
            "\nERROR loading model:"
        )

        print(error)

        raise


    # --------------------------------------------------------
    # NUTRITION DATABASE
    # --------------------------------------------------------

    print(
        "\nLoading nutrition database..."
    )

    try:

        nutrition, servings = (
            load_database()
        )

        print(
            "✓ Nutrition database loaded"
        )

    except Exception as error:

        print(
            "\nERROR loading nutrition database:"
        )

        print(error)

        raise


    # --------------------------------------------------------
    # READY
    # --------------------------------------------------------

    print("\n")

    print("=" * 70)

    print(
        "✓ NutriVision AI READY"
    )

    print("=" * 70)

    print(
        "\nAPI Documentation:"
    )

    print(
        "http://127.0.0.1:8000/docs"
    )

    print()


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {

        "application":
            "NutriVision AI",

        "status":
            "online",

        "version":
            "1.0.0",

        "model":
            "EfficientNet-B0",

        "database":
            "SQLite"
    }


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():

    return {

        "status":
            "healthy",

        "model_loaded":
            model is not None,

        "nutrition_loaded":
            nutrition is not None,

        "database":
            "SQLite",

        "classes":
            len(classes)
            if classes
            else 0
    }


# ============================================================
# GET SERVING SIZES
# ============================================================

@app.get(
    "/api/serving-sizes/{food}"
)
def get_serving_sizes(
    food: str
):

    if servings is None:

        raise HTTPException(

            status_code=500,

            detail=(
                "Serving database "
                "is not loaded."
            )
        )


    food = (
        food
        .lower()
        .strip()
    )


    if food not in servings:

        raise HTTPException(

            status_code=404,

            detail=(
                f"Serving information "
                f"not found for {food}."
            )
        )


    return {

        "success":
            True,

        "food":
            food,

        "serving_sizes":
            servings[food]
    }


# ============================================================
# ANALYZE FOOD IMAGE
# ============================================================

@app.post(
    "/api/analyze"
)
async def analyze_image(

    file: UploadFile = File(...),

    quantity: int = Form(1),

    size: str = Form("medium")
):

    print("\n")

    print("=" * 60)

    print(
        "NEW FOOD ANALYSIS"
    )

    print("=" * 60)


    # --------------------------------------------------------
    # VALIDATE QUANTITY
    # --------------------------------------------------------

    if quantity < 1:

        raise HTTPException(

            status_code=400,

            detail=(
                "Quantity must be "
                "at least 1."
            )
        )


    # --------------------------------------------------------
    # VALIDATE SIZE
    # --------------------------------------------------------

    size = (
        size
        .lower()
        .strip()
    )


    allowed_sizes = [

        "small",

        "medium",

        "large"
    ]


    if size not in allowed_sizes:

        raise HTTPException(

            status_code=400,

            detail=(
                "Size must be "
                "small, medium or large."
            )
        )


    # --------------------------------------------------------
    # VALIDATE IMAGE
    # --------------------------------------------------------

    allowed_types = [

        "image/jpeg",

        "image/jpg",

        "image/png",

        "image/webp"
    ]


    if file.content_type not in allowed_types:

        raise HTTPException(

            status_code=400,

            detail=(
                "Only JPG, PNG and "
                "WEBP images are allowed."
            )
        )


    # --------------------------------------------------------
    # CHECK MODEL
    # --------------------------------------------------------

    if model is None:

        raise HTTPException(

            status_code=500,

            detail=(
                "AI model is not loaded."
            )
        )


    # --------------------------------------------------------
    # SAVE IMAGE
    # --------------------------------------------------------

    original_filename = (
        file.filename
        or "food_image.jpg"
    )


    safe_filename = os.path.basename(
        original_filename
    )


    # Prevent empty filename

    if not safe_filename:

        safe_filename = (
            "food_image.jpg"
        )


    image_path = os.path.join(

        UPLOAD_DIR,

        safe_filename
    )


    file_data = await file.read()


    if not file_data:

        raise HTTPException(

            status_code=400,

            detail="Uploaded image is empty."
        )


    try:

        with open(
            image_path,
            "wb"
        ) as output_file:

            output_file.write(
                file_data
            )

    except Exception as error:

        raise HTTPException(

            status_code=500,

            detail=(
                f"Could not save image: "
                f"{error}"
            )
        )


    print(
        f"Image: {safe_filename}"
    )

    print(
        f"Quantity: {quantity}"
    )

    print(
        f"Size: {size}"
    )


    # --------------------------------------------------------
    # AI PREDICTION
    # --------------------------------------------------------

    print(
        "\nRunning AI prediction..."
    )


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

        raise HTTPException(

            status_code=500,

            detail=(
                f"Prediction failed: "
                f"{error}"
            )
        )


    print(
        f"Food detected: {food}"
    )

    print(
        f"Confidence: {confidence:.2f}%"
    )


    # --------------------------------------------------------
    # NUTRITION CALCULATION
    # --------------------------------------------------------

    print(
        "\nCalculating nutrition..."
    )


    try:

        nutrition_result = (
            calculate_nutrition(

                food,

                size,

                quantity,

                nutrition,

                servings
            )
        )

    except Exception as error:

        raise HTTPException(

            status_code=500,

            detail=(
                f"Nutrition calculation "
                f"failed: {error}"
            )
        )


    if nutrition_result is None:

        raise HTTPException(

            status_code=404,

            detail=(
                f"Nutrition information "
                f"not available for {food}."
            )
        )


    # --------------------------------------------------------
    # NUTRITION TIPS & HEALTH ANALYSIS
    # --------------------------------------------------------

    print(
        "\nGenerating nutrition tips..."
    )


    try:

        nutrition_analysis = (
            generate_nutrition_tips(

                food,

                nutrition_result
            )
        )

    except Exception as error:

        raise HTTPException(

            status_code=500,

            detail=(
                f"Nutrition tips generation "
                f"failed: {error}"
            )
        )


    print(
        f"✓ Nutrition score: "
        f"{nutrition_analysis['score']}"
    )

    print(
        f"✓ Nutrition rating: "
        f"{nutrition_analysis['rating']}"
    )


    # --------------------------------------------------------
    # SAVE TO DATABASE
    # --------------------------------------------------------

    print(
        "\nSaving analysis to database..."
    )


    try:

        food_id = save_food_analysis(

            food=food,

            confidence=confidence,

            quantity=quantity,

            size=size,

            nutrition_data=nutrition_result,

            image_path=image_path
        )

    except Exception as error:

        raise HTTPException(

            status_code=500,

            detail=(
                f"Database save failed: "
                f"{error}"
            )
        )


    print(
        f"✓ Saved as meal #{food_id}"
    )


    # --------------------------------------------------------
    # RESPONSE
    # --------------------------------------------------------

    response = {

        "success":
            True,

        "id":
            food_id,

        "food":
            food,

        "confidence":
            round(
                confidence,
                2
            ),

        "top_predictions":
            top_predictions,


        # ----------------------------------------------------
        # SERVING
        # ----------------------------------------------------

        "serving": {

            "size":
                size,

            "quantity":
                quantity,

            "weight_g":
                nutrition_result.get(
                    "total_grams",
                    0
                )
        },


        # ----------------------------------------------------
        # NUTRITION
        # ----------------------------------------------------

        "nutrition": {

            "calories":
                nutrition_result.get(
                    "calories",
                    0
                ),

            "protein_g":
                nutrition_result.get(
                    "protein_g",
                    0
                ),

            "carbs_g":
                nutrition_result.get(
                    "carbs_g",
                    0
                ),

            "fat_g":
                nutrition_result.get(
                    "fat_g",
                    0
                ),

            "fiber_g":
                nutrition_result.get(
                    "fiber_g",
                    0
                ),

            "sugar_g":
                nutrition_result.get(
                    "sugar_g",
                    0
                ),

            "sodium_mg":
                nutrition_result.get(
                    "sodium_mg",
                    0
                )
        },


        # ----------------------------------------------------
        # NUTRITION ANALYSIS
        # ----------------------------------------------------

        "nutrition_analysis": {

            "score":
                nutrition_analysis.get(
                    "score",
                    0
                ),

            "rating":
                nutrition_analysis.get(
                    "rating",
                    "Unknown"
                ),

            "warnings":
                nutrition_analysis.get(
                    "warnings",
                    []
                ),

            "tips":
                nutrition_analysis.get(
                    "tips",
                    []
                ),

            "healthier_alternative":
                nutrition_analysis.get(
                    "healthier_alternative"
                )
        }
    }


    print(
        "\n✓ Analysis complete"
    )

    print("=" * 60)


    return response


# ============================================================
# FOOD HISTORY
# ============================================================

@app.get(
    "/api/history"
)
def history():

    try:

        history_data = (
            get_food_history()
        )

        return {

            "success":
                True,

            "count":
                len(history_data),

            "history":
                history_data
        }

    except Exception as error:

        raise HTTPException(

            status_code=500,

            detail=(
                f"Could not load history: "
                f"{error}"
            )
        )


# ============================================================
# DAILY DASHBOARD
# ============================================================

@app.get(
    "/api/dashboard/today"
)
def today_dashboard():

    try:

        summary = (
            get_daily_summary()
        )

        return {

            "success":
                True,

            "summary":
                summary
        }

    except Exception as error:

        raise HTTPException(

            status_code=500,

            detail=(
                f"Could not load "
                f"dashboard: {error}"
            )
        )


# ============================================================
# DELETE ONE HISTORY RECORD
# ============================================================

@app.delete(
    "/api/history/{food_id}"
)
def delete_history(
    food_id: int
):

    from backend.database.database import (
        get_connection
    )


    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute(

        """
        DELETE FROM food_history
        WHERE id = ?
        """,

        (food_id,)
    )


    deleted = cursor.rowcount


    connection.commit()

    connection.close()


    if deleted == 0:

        raise HTTPException(

            status_code=404,

            detail="Food history record not found."
        )


    return {

        "success":
            True,

        "message":
            "Food history deleted.",

        "id":
            food_id
    }


# ============================================================
# CLEAR ALL HISTORY
# ============================================================

@app.delete(
    "/api/history"
)
def clear_history():

    from backend.database.database import (
        get_connection
    )


    connection = get_connection()

    cursor = connection.cursor()


    cursor.execute(
        "DELETE FROM food_history"
    )


    deleted = cursor.rowcount


    connection.commit()

    connection.close()


    return {

        "success":
            True,

        "message":
            "All food history deleted.",

        "deleted_records":
            deleted
    }