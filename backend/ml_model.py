import os
import cv2
import numpy as np
import torch
import torch.nn as nn
from torchvision import models, transforms

# =========================
# 1. CONFIG
# =========================

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

CLASSES = ["healthy", "sick_but_no_tb", "tuberculose"]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model", "model.pth")


# =========================
# 2. IMAGE ENHANCEMENT
# =========================
def apply_clahe(img, clip_limit=2.0, tile_grid_size=(8, 8)):
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
    return clahe.apply(img)


def gamma_correction(img, gamma=1.2):
    lut = np.array(
        [(i / 255.0) ** (1 / gamma) * 255 for i in range(256)]
    ).astype("uint8")
    return cv2.LUT(img, lut)


def clahe_gamma(img, clip_limit=2.0, tile_grid_size=(8, 8), gamma=1.2):
    img = apply_clahe(img, clip_limit=clip_limit, tile_grid_size=tile_grid_size)
    img = gamma_correction(img, gamma=gamma)
    return img

# =========================
# 3. TRANSFORM (IDENTICAL TO KAGGLE)
# =========================

from torchvision import transforms


test_transform = transforms.Compose([
    transforms.ToPILImage(),
    transforms.Resize((224, 224)),
    transforms.Grayscale(num_output_channels=3),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# =========================
# 4. BUILD MODEL
# =========================

def build_alexnet_model(num_classes=3):
    model = models.alexnet(weights=None)
    model.classifier[6] = nn.Linear(4096, num_classes)
    return model


def build_resnet18_model(num_classes=3):
    model = models.resnet18(weights=None)
    model.fc = nn.Linear(model.fc.in_features, num_classes)
    return model


def extract_state_dict(checkpoint):
    if isinstance(checkpoint, dict) and "model_state_dict" in checkpoint:
        return checkpoint["model_state_dict"]
    return checkpoint


def infer_architecture(state_dict):
    keys = list(state_dict.keys())

    if any(key.startswith("features.") for key in keys):
        return "alexnet"

    if any(key.startswith("layer1.") for key in keys) and any(key.startswith("conv1.") for key in keys):
        return "resnet18"

    raise ValueError(
        "Unsupported model checkpoint format. "
        "Expected AlexNet-style or ResNet-style state_dict keys."
    )


def build_model(architecture, num_classes=3):
    if architecture == "alexnet":
        return build_alexnet_model(num_classes=num_classes)
    if architecture == "resnet18":
        return build_resnet18_model(num_classes=num_classes)
    raise ValueError(f"Unsupported architecture: {architecture}")


# =========================
# 5. LOAD MODEL
# =========================

def load_trained_model(model_path=MODEL_PATH):
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")

    checkpoint = torch.load(model_path, map_location=DEVICE)
    state_dict = extract_state_dict(checkpoint)
    architecture = infer_architecture(state_dict)
    model = build_model(architecture, num_classes=len(CLASSES))
    model.load_state_dict(state_dict)
    model = model.to(DEVICE)
    model.eval()
    return model


# Load model ONCE
model = load_trained_model()


# =========================
# 6. PREDICTION (FIXED)
# =========================

def predict_image(image_path, use_preprocessing=True):
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError(f"Cannot read image: {image_path}")

    if use_preprocessing:
        img = clahe_gamma(img)

    input_tensor = test_transform(img).unsqueeze(0).to(DEVICE)

    model.eval()
    with torch.no_grad():
        outputs = model(input_tensor)
        probs = torch.softmax(outputs, dim=1)

    probs = probs.cpu().numpy()[0]
    pred_idx = int(np.argmax(probs))

    return {
        "prediction": CLASSES[pred_idx],
        "confidence": round(float(probs[pred_idx] * 100), 2),
        "probabilities": {
            CLASSES[i]: round(float(p * 100), 2)
            for i, p in enumerate(probs)
        }
    }
