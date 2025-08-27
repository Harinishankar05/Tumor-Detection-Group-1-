import os
import streamlit as st

def ensure_uploads():
    os.makedirs("uploads", exist_ok=True)
    os.makedirs(os.path.join("uploads", "reports"), exist_ok=True)
    os.makedirs(os.path.join("uploads", "tmp"), exist_ok=True)

def save_uploaded_image(file, prefix="scan"):
    ensure_uploads()
    ext = os.path.splitext(file.name)[1].lower()
    out_path = os.path.join("uploads", "tmp", f"{prefix}_{file.name.replace(' ', '_')}")
    with open(out_path, "wb") as f:
        f.write(file.getbuffer())
    return out_path

def download_button_from_path(path: str, label: str):
    with open(path, "rb") as f:
        data = f.read()
    st.download_button(label=label, data=data, file_name=os.path.basename(path))
