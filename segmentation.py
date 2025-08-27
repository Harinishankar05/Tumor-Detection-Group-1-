import os
import cv2
import torch
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from swin_transformer_unet_skip_expand_decoder_sys import SwinTransformerSys

# -------------------------------
CONFIG = {
    "MODEL_PATH": r"D:\TumorPrediction\models\best_swin_unet.pth",
    "IMG_SIZE": 224,
    "DEVICE": "cuda" if torch.cuda.is_available() else "cpu",
    "THRESHOLD": 0.5,
}

# -------------------------------
# Load Swin-UNet model
def load_swinunet_model(model_path=None):
    if model_path is None:
        model_path = CONFIG["MODEL_PATH"]
    model = SwinTransformerSys(img_size=CONFIG["IMG_SIZE"], num_classes=1)
    model.load_state_dict(torch.load(model_path, map_location=CONFIG["DEVICE"]))
    model = model.to(CONFIG["DEVICE"])
    model.eval()
    return model

# -------------------------------
# Preprocess image (path or uploaded BytesIO)
def preprocess_image(file):
    if isinstance(file, str):
        image = cv2.imread(file, cv2.IMREAD_GRAYSCALE)
    else:
        file.seek(0)
        file_bytes = np.asarray(bytearray(file.read()), dtype=np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_GRAYSCALE)

    h, w = image.shape
    scale = CONFIG["IMG_SIZE"] / max(h, w)
    new_h, new_w = int(h*scale), int(w*scale)
    image_resized = cv2.resize(image, (new_w, new_h))
    pad_h, pad_w = CONFIG["IMG_SIZE"] - new_h, CONFIG["IMG_SIZE"] - new_w
    top, bottom = pad_h//2, pad_h - pad_h//2
    left, right = pad_w//2, pad_w - pad_w//2
    image_padded = cv2.copyMakeBorder(image_resized, top, bottom, left, right, cv2.BORDER_CONSTANT, value=0)

    # CLAHE + normalization
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    image_clahe = clahe.apply(image_padded)
    image_norm = (image_clahe - image_clahe.min()) / (image_clahe.max() - image_clahe.min())

    # Convert to 3-channel RGB for model
    image_rgb = cv2.cvtColor((image_norm*255).astype(np.uint8), cv2.COLOR_GRAY2RGB)
    image_rgb = image_rgb.astype(np.float32) / 255.0

    input_tensor = torch.tensor(image_rgb, dtype=torch.float32).permute(2,0,1).unsqueeze(0).to(CONFIG["DEVICE"])
    return input_tensor, image_padded

# -------------------------------
# Predict mask from input tensor
def predict_mask(input_tensor, model):
    with torch.no_grad():
        output = model(input_tensor)
        mask = torch.sigmoid(output)[0,0].cpu().numpy()
        mask = (mask > CONFIG["THRESHOLD"]).astype(np.uint8)
    return mask

# -------------------------------
# Overlay mask on image
def overlay_mask(image, mask, color=(255,0,0), alpha=0.4):
    overlay = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
    overlay[mask==1] = (np.array(color)*alpha + overlay[mask==1]*(1-alpha)).astype(np.uint8)
    return overlay

# -------------------------------
# Calculate tumor area in pixels
def tumor_area(mask):
    return mask.sum()

# -------------------------------
# Segment MRI with model (used by single_scan.py)
def segment_with_model(file, model):
    input_tensor, img_padded = preprocess_image(file)
    mask = predict_mask(input_tensor, model)
    overlay = overlay_mask(img_padded, mask)
    tumor_size_px = tumor_area(mask)

    # Simple stage estimation
    if tumor_size_px < 500:
        stage = "Stage 1"
    elif tumor_size_px < 1500:
        stage = "Stage 2"
    else:
        stage = "Stage 3"

    overlay_pil = Image.fromarray(overlay)
    return overlay_pil, tumor_size_px, stage

# -------------------------------
# Wrapper for compare_scans.py compatibility
def segment_mri(file, model):
    """
    Wrapper function for MRI segmentation.
    Returns: overlay PIL image, tumor size (px), stage
    """
    return segment_with_model(file, model)

# -------------------------------
# Optional: local testing function
def test_images(image_paths, model=None):
    if model is None:
        model = load_swinunet_model()
    for path in image_paths:
        overlay, size, stage = segment_with_model(path, model)
        print(f"Tumor size: {size} px, Stage: {stage}")
        overlay.show()
