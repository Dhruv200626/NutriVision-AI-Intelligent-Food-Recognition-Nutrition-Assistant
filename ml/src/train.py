import os
import time
import copy
import pandas as pd
import numpy as np

from PIL import Image

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models

from sklearn.preprocessing import LabelEncoder


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TRAIN_CSV = os.path.join(BASE_DIR, "dataset", "train.csv")
VAL_CSV = os.path.join(BASE_DIR, "dataset", "validation.csv")

MODEL_DIR = os.path.join(BASE_DIR, "models")

os.makedirs(MODEL_DIR, exist_ok=True)


# Training settings
IMAGE_SIZE = 224
BATCH_SIZE = 32
NUM_EPOCHS = 10

LEARNING_RATE = 0.0001

NUM_WORKERS = 0

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ============================================================
# DEVICE INFORMATION
# ============================================================

print("=" * 70)
print("NutriVision AI - Food Classification Training")
print("=" * 70)

print(f"\nDevice: {DEVICE}")

if torch.cuda.is_available():

    print(f"GPU: {torch.cuda.get_device_name(0)}")

    print(
        f"GPU Memory: "
        f"{torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB"
    )

else:

    print("WARNING: CUDA is not available.")


# ============================================================
# DATASET
# ============================================================

class FoodDataset(Dataset):

    def __init__(self, dataframe, label_encoder, transform=None):

        self.dataframe = dataframe.reset_index(drop=True)

        self.transform = transform

        self.labels = label_encoder.transform(
            self.dataframe["label"]
        )

    def __len__(self):

        return len(self.dataframe)

    def __getitem__(self, index):

        image_path = self.dataframe.loc[
            index,
            "image_path"
        ]

        label = self.labels[index]

        image = Image.open(image_path).convert("RGB")

        if self.transform:

            image = self.transform(image)

        return image, torch.tensor(
            label,
            dtype=torch.long
        )


# ============================================================
# TRANSFORMS
# ============================================================

train_transform = transforms.Compose([

    transforms.Resize(
        (IMAGE_SIZE, IMAGE_SIZE)
    ),

    transforms.RandomHorizontalFlip(
        p=0.5
    ),

    transforms.RandomRotation(
        15
    ),

    transforms.ColorJitter(
        brightness=0.2,
        contrast=0.2,
        saturation=0.2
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


validation_transform = transforms.Compose([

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
# LOAD DATA
# ============================================================

print("\nLoading datasets...")

train_df = pd.read_csv(TRAIN_CSV)

val_df = pd.read_csv(VAL_CSV)


print(f"Training images: {len(train_df)}")

print(f"Validation images: {len(val_df)}")


# ============================================================
# LABEL ENCODING
# ============================================================

label_encoder = LabelEncoder()

label_encoder.fit(
    train_df["label"]
)


classes = list(
    label_encoder.classes_
)


NUM_CLASSES = len(classes)


print(f"\nNumber of classes: {NUM_CLASSES}")

print("\nClasses:")

for index, class_name in enumerate(classes):

    print(
        f"{index:2d} -> {class_name}"
    )


# ============================================================
# DATASET OBJECTS
# ============================================================

train_dataset = FoodDataset(
    train_df,
    label_encoder,
    train_transform
)


val_dataset = FoodDataset(
    val_df,
    label_encoder,
    validation_transform
)


# ============================================================
# DATALOADERS
# ============================================================

train_loader = DataLoader(

    train_dataset,

    batch_size=BATCH_SIZE,

    shuffle=True,

    num_workers=NUM_WORKERS,

    pin_memory=torch.cuda.is_available()
)


val_loader = DataLoader(

    val_dataset,

    batch_size=BATCH_SIZE,

    shuffle=False,

    num_workers=NUM_WORKERS,

    pin_memory=torch.cuda.is_available()
)


# ============================================================
# LOAD EFFICIENTNET-B0
# ============================================================

print("\nLoading EfficientNet-B0...")

weights = models.EfficientNet_B0_Weights.DEFAULT

model = models.efficientnet_b0(
    weights=weights
)


# ============================================================
# REPLACE CLASSIFIER
# ============================================================

in_features = model.classifier[1].in_features

model.classifier[1] = nn.Linear(
    in_features,
    NUM_CLASSES
)


model = model.to(DEVICE)


print("Model loaded successfully.")


# ============================================================
# LOSS
# ============================================================

criterion = nn.CrossEntropyLoss()


# ============================================================
# OPTIMIZER
# ============================================================

optimizer = torch.optim.AdamW(

    model.parameters(),

    lr=LEARNING_RATE,

    weight_decay=0.01
)


# ============================================================
# LEARNING RATE SCHEDULER
# ============================================================

scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(

    optimizer,

    mode="min",

    factor=0.5,

    patience=2
)


# ============================================================
# TRAINING FUNCTION
# ============================================================

def train_one_epoch():

    model.train()

    running_loss = 0.0

    correct = 0

    total = 0


    for images, labels in train_loader:

        images = images.to(
            DEVICE,
            non_blocking=True
        )

        labels = labels.to(
            DEVICE,
            non_blocking=True
        )


        optimizer.zero_grad()


        outputs = model(images)


        loss = criterion(
            outputs,
            labels
        )


        loss.backward()


        optimizer.step()


        running_loss += (
            loss.item() * images.size(0)
        )


        _, predicted = torch.max(
            outputs,
            1
        )


        total += labels.size(0)

        correct += (
            predicted == labels
        ).sum().item()


    epoch_loss = (
        running_loss / total
    )


    epoch_accuracy = (
        correct / total
    ) * 100


    return epoch_loss, epoch_accuracy


# ============================================================
# VALIDATION FUNCTION
# ============================================================

def validate():

    model.eval()

    running_loss = 0.0

    correct = 0

    total = 0


    with torch.no_grad():

        for images, labels in val_loader:

            images = images.to(
                DEVICE,
                non_blocking=True
            )

            labels = labels.to(
                DEVICE,
                non_blocking=True
            )


            outputs = model(images)


            loss = criterion(
                outputs,
                labels
            )


            running_loss += (
                loss.item() * images.size(0)
            )


            _, predicted = torch.max(
                outputs,
                1
            )


            total += labels.size(0)

            correct += (
                predicted == labels
            ).sum().item()


    epoch_loss = (
        running_loss / total
    )


    epoch_accuracy = (
        correct / total
    ) * 100


    return epoch_loss, epoch_accuracy


# ============================================================
# TRAINING LOOP
# ============================================================

best_val_accuracy = 0.0

best_model_weights = copy.deepcopy(
    model.state_dict()
)


print("\nStarting training...")

print("=" * 70)


for epoch in range(NUM_EPOCHS):

    start_time = time.time()


    train_loss, train_accuracy = (
        train_one_epoch()
    )


    val_loss, val_accuracy = (
        validate()
    )


    scheduler.step(
        val_loss
    )


    elapsed = (
        time.time() - start_time
    )


    print(
        f"\nEpoch [{epoch + 1}/{NUM_EPOCHS}]"
    )

    print(
        f"Train Loss: {train_loss:.4f}"
    )

    print(
        f"Train Accuracy: {train_accuracy:.2f}%"
    )

    print(
        f"Validation Loss: {val_loss:.4f}"
    )

    print(
        f"Validation Accuracy: {val_accuracy:.2f}%"
    )

    print(
        f"Time: {elapsed:.1f}s"
    )


    if val_accuracy > best_val_accuracy:

        best_val_accuracy = val_accuracy

        best_model_weights = copy.deepcopy(
            model.state_dict()
        )

        print(
            "✓ New best model!"
        )


# ============================================================
# LOAD BEST MODEL
# ============================================================

model.load_state_dict(
    best_model_weights
)


# ============================================================
# SAVE MODEL
# ============================================================

model_path = os.path.join(
    MODEL_DIR,
    "nutrivision_food_classifier.pth"
)


torch.save({

    "model_state_dict":
        model.state_dict(),

    "classes":
        classes,

    "image_size":
        IMAGE_SIZE,

    "model_name":
        "efficientnet_b0",

    "best_validation_accuracy":
        best_val_accuracy

}, model_path)


print("\n" + "=" * 70)

print("TRAINING COMPLETE")

print("=" * 70)

print(
    f"Best Validation Accuracy: "
    f"{best_val_accuracy:.2f}%"
)

print(
    f"Model saved to:\n{model_path}"
)