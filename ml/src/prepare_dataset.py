from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split


# --------------------------------------------------
# Configuration
# --------------------------------------------------

DATASET_DIR = (
    Path(__file__).resolve().parent.parent
    / "dataset"
    / "indian_food"
)

OUTPUT_DIR = (
    Path(__file__).resolve().parent.parent
    / "dataset"
)

VALID_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp"
}

RANDOM_STATE = 42


# --------------------------------------------------
# Collect images
# --------------------------------------------------

def collect_images():

    records = []

    classes = sorted(
        folder for folder in DATASET_DIR.iterdir()
        if folder.is_dir()
    )

    print(f"Found {len(classes)} classes.")

    for class_name in classes:

        images = [
            image for image in class_name.iterdir()
            if image.suffix.lower() in VALID_EXTENSIONS
        ]

        for image in images:

            records.append({
                "image_path": str(image.resolve()),
                "label": class_name.name
            })

    return pd.DataFrame(records)


# --------------------------------------------------
# Main
# --------------------------------------------------

def main():

    print("=" * 60)
    print("NutriVision AI - Dataset Preparation")
    print("=" * 60)

    if not DATASET_DIR.exists():

        raise FileNotFoundError(
            f"Dataset not found:\n{DATASET_DIR}"
        )

    df = collect_images()

    print(f"\nTotal images: {len(df)}")
    print(f"Total classes: {df['label'].nunique()}")

    # --------------------------------------------------
    # First split:
    # 70% training
    # 30% temporary
    # --------------------------------------------------

    train_df, temp_df = train_test_split(
        df,
        test_size=0.30,
        stratify=df["label"],
        random_state=RANDOM_STATE
    )

    # --------------------------------------------------
    # Second split:
    # 15% validation
    # 15% test
    # --------------------------------------------------

    validation_df, test_df = train_test_split(
        temp_df,
        test_size=0.50,
        stratify=temp_df["label"],
        random_state=RANDOM_STATE
    )

    # --------------------------------------------------
    # Save CSV files
    # --------------------------------------------------

    train_path = OUTPUT_DIR / "train.csv"
    validation_path = OUTPUT_DIR / "validation.csv"
    test_path = OUTPUT_DIR / "test.csv"

    train_df.to_csv(train_path, index=False)
    validation_df.to_csv(validation_path, index=False)
    test_df.to_csv(test_path, index=False)

    # --------------------------------------------------
    # Print statistics
    # --------------------------------------------------

    print("\nDataset split:")
    print("-" * 40)

    print(f"Training:    {len(train_df)}")
    print(f"Validation:  {len(validation_df)}")
    print(f"Testing:     {len(test_df)}")

    print("\nClass distribution:")
    print("-" * 40)

    distribution = pd.DataFrame({
        "Train": train_df["label"].value_counts(),
        "Validation": validation_df["label"].value_counts(),
        "Test": test_df["label"].value_counts()
    }).sort_index()

    print(distribution)

    print("\nCSV files created:")
    print(train_path)
    print(validation_path)
    print(test_path)

    print("\nDataset preparation complete!")


if __name__ == "__main__":
    main()