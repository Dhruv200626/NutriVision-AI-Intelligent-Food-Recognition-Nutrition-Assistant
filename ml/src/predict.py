import os
import sys

from PIL import Image

import torch
import torch.nn as nn

from torchvision import transforms, models


# ============================================================
# CONFIG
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

IMAGE_SIZE = 224

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ============================================================
# IMAGE TRANSFORM
# ============================================================

transform = transforms.Compose([

    transforms.Resize(
        (IMAGE_SIZE, IMAGE_SIZE)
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

print("=" * 60)
print("NutriVision AI - Food Prediction")
print("=" * 60)

print(
    f"\nDevice: {DEVICE}"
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

model = model.to(DEVICE)

model.eval()


# ============================================================
# GET IMAGE PATH
# ============================================================

if len(sys.argv) < 2:

    print("\nUsage:")

    print(
        'python src\\predict.py "path\\to\\food.jpg"'
    )

    sys.exit(1)


image_path = sys.argv[1]


if not os.path.exists(image_path):

    print(
        f"\nERROR: Image not found:"
    )

    print(image_path)

    sys.exit(1)


# ============================================================
# LOAD IMAGE
# ============================================================

print(
    f"\nImage: {image_path}"
)

image = Image.open(
    image_path
).convert("RGB")


input_tensor = transform(
    image
).unsqueeze(0)


input_tensor = input_tensor.to(
    DEVICE
)


# ============================================================
# PREDICTION
# ============================================================

with torch.no_grad():

    outputs = model(
        input_tensor
    )

    probabilities = torch.softmax(
        outputs,
        dim=1
    )

    top_probabilities, top_indices = torch.topk(
        probabilities,
        k=3
    )


# ============================================================
# RESULTS
# ============================================================

print("\n" + "=" * 60)

print("PREDICTION")

print("=" * 60)


best_index = top_indices[0][0].item()

best_probability = (
    top_probabilities[0][0].item()
    * 100
)

best_class = classes[
    best_index
]


print(
    f"\nFood: {best_class}"
)

print(
    f"Confidence: {best_probability:.2f}%"
)


print("\nTop 3 predictions:")

for rank in range(3):

    index = top_indices[
        0
    ][rank].item()

    probability = (
        top_probabilities[
            0
        ][rank].item()
        * 100
    )

    print(
        f"{rank + 1}. "
        f"{classes[index]:20} "
        f"{probability:.2f}%"
    )


print("\nPrediction complete!")