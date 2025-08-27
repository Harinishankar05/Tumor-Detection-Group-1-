import torch
import torch.nn as nn
import torchvision.transforms as transforms
from PIL import Image
from torchvision import models

# ---------------- Load Model ----------------
def load_model(model_path):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # Initialize the ResNet model
    model = models.resnet18(weights=None)
    
    # Redefine the final layer to match the number of classes (4) from the checkpoint
    num_ftrs = model.fc.in_features
    model.fc = nn.Linear(num_ftrs, 4)
    
    # Load the state dictionary from the checkpoint file
    checkpoint = torch.load(model_path, map_location=device)

    # A more robust approach:
    # 1. Get the state dictionary from the checkpoint file.
    state_dict = checkpoint.get('model_state_dict', checkpoint)
    
    # 2. Rename keys to fix the 'shortcut' vs. 'downsample' mismatch.
    new_state_dict = {}
    for key, value in state_dict.items():
        if 'shortcut' in key:
            new_key = key.replace('shortcut', 'downsample')
            new_state_dict[new_key] = value
        else:
            new_state_dict[key] = value
    
    # 3. Load the corrected state dictionary.
    try:
        model.load_state_dict(new_state_dict, strict=True)
    except RuntimeError as e:
        print(f"Loading with strict=True failed. Using strict=False...")
        model.load_state_dict(new_state_dict, strict=False)
        
    model.to(device)
    model.eval()
    return model, device

# ---------------- Classification Function ----------------
def classify_mri(image_file, model=None, device=None):
    if model is None or device is None:
        raise ValueError("Model and device must be provided")

    image = Image.open(image_file).convert("RGB")
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    img_tensor = transform(image).unsqueeze(0).to(device)
    
    with torch.no_grad():
        output = model(img_tensor)
        prob = torch.softmax(output, dim=1)
        confidence, pred = torch.max(prob, dim=1)
        
        # Define your 4 class names in a list
        class_names = ["glioma", "meningioma", "notumor", "pituitary"]
        
        # Get the predicted class name using the index
        tumor_type = class_names[pred.item()]
        confidence = confidence.item() * 100
        
    return tumor_type, confidence