from pathlib import Path
from PIL import Image

DATASET_PATH = Path(__file__).resolve().parent.parent / "dataset" / "indian_food"

VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def main():
    print("=" * 60)
    print("NutriVision AI - Dataset Inspection")
    print("=" * 60)

    if not DATASET_PATH.exists():
        print(f"\nDataset not found:")
        print(DATASET_PATH)
        return

    classes = sorted(
        folder for folder in DATASET_PATH.iterdir()
        if folder.is_dir()
    )

    print(f"\nDataset path: {DATASET_PATH}")
    print(f"Number of classes: {len(classes)}")

    total_images = 0
    corrupted_images = []

    print("\nImages per class:")
    print("-" * 40)

    for class_folder in classes:
        images = [
            file for file in class_folder.iterdir()
            if file.suffix.lower() in VALID_EXTENSIONS
        ]

        print(f"{class_folder.name:20} : {len(images)}")

        total_images += len(images)

        for image_path in images:
            try:
                with Image.open(image_path) as img:
                    img.verify()
            except Exception:
                corrupted_images.append(image_path)

    print("-" * 40)
    print(f"Total images: {total_images}")
    print(f"Corrupted images: {len(corrupted_images)}")

    if corrupted_images:
        print("\nCorrupted files:")
        for image in corrupted_images[:20]:
            print(image)

    print("\nDataset inspection complete.")


if __name__ == "__main__":
    main()