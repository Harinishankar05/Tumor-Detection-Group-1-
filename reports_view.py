import streamlit as st
from utils.db import get_db_connection
from report_utils import download_button_from_path

def reports_view():
    st.subheader("📄 Saved Reports")
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT id, report_type, file_path, created_at,
               patient_name, age, gender, medical_history,
               family_history, current_medications, allergies,
               scan_region
        FROM reports ORDER BY created_at DESC LIMIT 50
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    if not rows:
        st.info("No saved reports yet.")
        return

    for r in rows:
        st.markdown(f"""
            <div class="card">
                <b>Patient:</b> {r['patient_name']} | <b>Age:</b> {r['age']} | <b>Gender:</b> {r['gender']}<br>
                <b>Scan Region:</b> {r['scan_region']} | <b>Report Type:</b> {r['report_type']} | <b>Date:</b> {r['created_at']}<br>
                <b>Medical History:</b> {r['medical_history']}<br>
                <b>Family History:</b> {r['family_history']}<br>
                <b>Current Medications:</b> {r['current_medications']}<br>
                <b>Allergies:</b> {r['allergies']}<br>
                <b>File:</b>
            </div>
        """, unsafe_allow_html=True)
        download_button_from_path(r['file_path'], "📄 Download Report")
