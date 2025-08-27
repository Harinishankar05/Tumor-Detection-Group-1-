import streamlit as st
from PIL import Image
from utils.classification import classify_mri, load_model
from utils.segmentation import segment_with_model,load_swinunet_model,segment_mri
from utils.db import get_db_connection
from report_utils import save_uploaded_image, download_button_from_path, ensure_uploads
from utils.report import save_pdf_report, save_excel_summary
from utils.segmentation import preprocess_image, predict_mask, overlay_mask

# ------------------ Load models ------------------
model, device = load_model("../models/best_resnet18.pth")
swin_model = load_swinunet_model("../models/best_swin_unet.pth")

# ------------------ Header ------------------
def header():
    st.markdown("""
        <style>
        .big-title {font-size: 34px; font-weight: 800; margin-bottom: 6px;}
        .sub {color:#666; margin-bottom:18px;}
        .metric-card {padding:16px;border-radius:16px;border:1px solid #eee;background:#fafafa; margin-bottom:12px;}
        </style>
    """, unsafe_allow_html=True)
    st.markdown('<div class="big-title">🧠 Single MRI Scan Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub">Upload MRI image, classify tumor, view segmentation, and save detailed patient report.</div>', unsafe_allow_html=True)

# ------------------ Main Function ------------------
def run():
    header()
    ensure_uploads()

    uploaded = st.file_uploader("Upload MRI Image", type=["png", "jpg", "jpeg"], key="single_upload")

    # ---------------- Patient Details ----------------
    st.subheader("Patient Details")
    patient_name = st.text_input("Full Name")
    age = st.number_input("Age", min_value=0, max_value=120, step=1)
    gender = st.selectbox("Gender", ["Male", "Female", "Other"])
    medical_history = st.text_area("Medical History")
    family_history = st.text_area("Family History")
    current_medications = st.text_area("Current Medications")
    allergies = st.text_area("Allergies")
    scan_region = st.selectbox("Scan Region / Side", ["Left Brain", "Right Brain", "Full Head"])

    all_filled = uploaded and patient_name and age and gender and medical_history and family_history and current_medications and scan_region

    if all_filled and st.button("Analyze & Save Report", use_container_width=True):
        # ---------------- Classification ----------------
        tumor_type, confidence = classify_mri(uploaded, model=model, device=device)

        # ---------------- Segmentation ----------------
        overlay, tumor_size_mm2, stage = segment_with_model(uploaded, swin_model)

        # ---------------- Display Results ----------------
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Tumor Type:** {tumor_type}")
            st.markdown(f"**Confidence:** {confidence:.2f}%")
        with col2:
            st.markdown(f"**Tumor Size:** {tumor_size_mm2:.0f} mm²")
            st.markdown(f"**Stage (approx):** {stage}")

        st.image(uploaded, caption="Original MRI", use_column_width=True)
        st.image(overlay, caption="Segmentation Overlay", use_column_width=True)

        # ---------------- Save Files ----------------
        orig_path = save_uploaded_image(uploaded, prefix="single_orig")
        overlay_path = orig_path.replace(".png", "_overlay.png").replace(".jpg", "_overlay.jpg").replace(".jpeg", "_overlay.jpeg")
        overlay.save(overlay_path)

        # ---------------- Save Reports ----------------
        patient_info = {
            "patient_name": patient_name,
            "age": age,
            "gender": gender,
            "medical_history": medical_history,
            "family_history": family_history,
            "current_medications": current_medications,
            "allergies": allergies,
            "scan_region": scan_region
        }

        pdf_path = save_pdf_report(
            patient_info, "single",
            {"tumor_type": tumor_type, "confidence_%": f"{confidence:.2f}",
             "size_mm2": f"{tumor_size_mm2:.0f}", "stage": stage},
            [orig_path, overlay_path]
        )

        excel_path = save_excel_summary(
            [{**patient_info, "tumor_type": tumor_type, "confidence_%": round(confidence,2),
              "size_mm2": round(tumor_size_mm2,2), "stage": stage}],
            "single"
        )

        st.success("✅ Report saved successfully!")
        download_button_from_path(pdf_path, "📄 Download PDF Report")
        download_button_from_path(excel_path, "📊 Download Excel Summary")

        # ---------------- Save Metadata to DB ----------------
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO reports (
                scan_id, report_type, file_path, patient_name, age, gender,
                medical_history, family_history, current_medications, allergies, scan_region
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (None, "Single MRI Analysis", pdf_path, patient_name, age, gender,
              medical_history, family_history, current_medications, allergies, scan_region))
        conn.commit()
        cur.close()
        conn.close()
