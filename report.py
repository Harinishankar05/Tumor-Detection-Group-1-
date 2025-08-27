import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import pandas as pd

REPORT_DIR = os.path.join("uploads", "reports")
os.makedirs(REPORT_DIR, exist_ok=True)

def _timestamp():
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def save_pdf_report(patient_name, mode, details: dict, image_paths: list[str], patient_info: dict = None) -> str:
    filename = f"{mode}_report_{_timestamp()}.pdf"
    out_path = os.path.join(REPORT_DIR, filename)

    c = canvas.Canvas(out_path, pagesize=A4)
    w, h = A4
    y = h - 50
    c.setFont("Helvetica-Bold", 18)
    c.drawString(40, y, "TumorVision Analysis Report")
    y -= 25

    c.setFont("Helvetica", 11)
    c.drawString(40, y, f"Patient: {patient_name or 'N/A'}")
    y -= 15
    c.drawString(40, y, f"Mode: {mode}")
    y -= 15
    c.drawString(40, y, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    y -= 25

    # Patient Info Section
    if patient_info:
        c.setFont("Helvetica-Bold", 12)
        c.drawString(40, y, "Patient Details:")
        y -= 15
        c.setFont("Helvetica", 10)
        for k, v in patient_info.items():
            c.drawString(50, y, f"{k}: {v}")
            y -= 12
            if y < 180:
                c.showPage(); y = h - 50

    # Analysis Details
    y -= 10
    for k, v in details.items():
        c.drawString(40, y, f"{k}: {v}")
        y -= 15
        if y < 180:
            c.showPage(); y = h - 50

    # Images
    y -= 10
    for p in image_paths:
        if os.path.exists(p):
            try:
                c.drawImage(ImageReader(p), 40, y-150, width=240, height=160, preserveAspectRatio=True, mask='auto')
                y -= 180
                if y < 180:
                    c.showPage(); y = h - 50
            except:
                pass

    c.showPage()
    c.save()
    return out_path

def save_excel_summary(rows: list[dict], mode: str) -> str:
    df = pd.DataFrame(rows)
    filename = f"{mode}_summary_{_timestamp()}.xlsx"
    out_path = os.path.join(REPORT_DIR, filename)
    df.to_excel(out_path, index=False)
    return out_path
