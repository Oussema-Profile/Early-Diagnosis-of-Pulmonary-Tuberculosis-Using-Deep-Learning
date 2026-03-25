import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import cv2
import numpy as np

# =========================
# CONFIG
# =========================

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

CLASSES = ["healthy", "sick_but_not_tb", "tuberculose"]

# =========================
# 1. LOAD MODEL
# =========================

model = models.resnet18(pretrained=False)
model.fc = nn.Linear(512, 3)   # 🔥 3 classes

model.load_state_dict(torch.load("model/model.pth", map_location=device))
model.to(device)
model.eval()

# =========================
# 2. PREPROCESSING
# =========================

def apply_clahe(image):
    image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return clahe.apply(image)

def gamma_correction(image, gamma=1.2):
    invGamma = 1.0 / gamma
    table = np.array([(i / 255.0) ** invGamma * 255 for i in range(256)]).astype("uint8")
    return cv2.LUT(image, table)

def preprocess_medical(image_pil):
    image = np.array(image_pil)

    # CLAHE
    image = apply_clahe(image)

    # Gamma
    image = gamma_correction(image)

    # Convert back to RGB
    image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)

    return Image.fromarray(image)

# =========================
# 3. TRANSFORM
# =========================

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# =========================
# 4. PREDICTION
# =========================

def predict_image(image_path, use_preprocessing=True):

    image = Image.open(image_path).convert("RGB")

    # Optional preprocessing
    if use_preprocessing:
        image = preprocess_medical(image)

    image = transform(image).unsqueeze(0).to(device)

    with torch.no_grad():
        outputs = model(image)
        probs = torch.softmax(outputs, dim=1)

        confidence, predicted = torch.max(probs, 1)

    return {
        "prediction": CLASSES[predicted.item()],
        "confidence": round(confidence.item() * 100, 2)
    }