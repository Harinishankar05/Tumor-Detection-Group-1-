import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from utils.auth import hash_password, validate_login, user_exists, create_user
from utils.db import get_db_connection
import streamlit as st
from profile_view import profile_view
from reports_view import reports_view
from single_scan import run as single_run
from compare_scans import run as compare_run
from login_page import show_login_page

st.set_page_config(page_title="TumorVision", layout="wide")

# ---------------- Session State ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.email = None
    st.session_state.signup_success = False

# ---------------- CSS STYLING ----------------
def app_header():
    st.markdown("""
        <style>
        /* Dark Theme Base */
        body {
            background-color: #0d1117;
            color: #c9d1d9;
            font-family: 'Segoe UI', sans-serif;
        }
        /* Title and subtitle */
        .tv-title {
            font-size: 50px;
            font-weight: 900;
            margin: 0 0 10px 0;
            color: #58a6ff;
            text-shadow: 2px 2px 8px rgba(0, 0, 0, 0.5);
        }
        .tv-sub {
            color: #8b949e;
            margin-bottom: 40px;
            font-size: 20px;
            font-weight: 300;
        }
        /* Sidebar buttons */
        .side .stButton>button {
            width:100%;
            padding:12px;
            border-radius:12px;
            background:#1e88e5;
            color:white;
            font-weight:bold;
            border:none;
            transition: all 0.3s ease;
        }
        .side .stButton>button:hover {
            background:#1565c0;
            transform: scale(1.02);
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        /* Card style */
        .card {
            padding:30px;
            border-radius:20px;
            border:1px solid #e0e0e0;
            background:#fcfcfc;
            margin-bottom:20px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.05);
        }
        /* Tabs styling */
        .stTabs [role="tablist"] button {
            font-weight:600;
            font-size:18px;
            color: #555;
        }
        .stTabs [role="tablist"] button:focus {
            outline: none;
            box-shadow: none;
        }
        .stTabs [aria-selected="true"] button {
            color: #1a237e;
            border-bottom: 3px solid #1e88e5;
        }
        </style>
    """, unsafe_allow_html=True)
    st.markdown('<div class="tv-title">TumorVision 🧠</div>', unsafe_allow_html=True)
    st.markdown('<div class="tv-sub">AI-assisted MRI tumor analysis & reporting for radiologists</div>', unsafe_allow_html=True)

# ---------------- SIGNUP ----------------
def signup_view():
    st.markdown('<div class="login-card">', unsafe_allow_html=True)
    st.markdown('<div class="login-header">📝 Create Account</div>', unsafe_allow_html=True)
    
    username = st.text_input("Username", key="signup_username")
    email = st.text_input("Email", key="signup_email")
    password = st.text_input("Password", type="password", key="signup_password")
    confirm = st.text_input("Confirm Password", type="password", key="signup_confirm")

    if st.button("Register", use_container_width=True):
        if password != confirm:
            st.error("❌ Passwords do not match")
        elif user_exists(email):
            st.error("❌ Email already registered")
        else:
            create_user(username, email, hash_password(password))
            st.session_state.signup_success = True
            st.success("✅ Registration successful!")
            st.rerun()

    if st.session_state.signup_success:
        st.success("✅ Registration successful! Please log in.")
        # This button no longer needs to change session state
        if st.button("Go to Login"):
            st.session_state.signup_success = False
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


# ---------------- DASHBOARD ----------------
def dashboard_view():
    st.markdown("""
    <style>
    .dashboard-card {
        background: linear-gradient(135deg, #1a237e, #3f51b5);
        color: #fff;
        padding: 40px;
        border-radius: 25px;
        box-shadow: 0 15px 40px rgba(0,0,0,0.3);
        text-align: center;
        font-family: 'Segoe UI', sans-serif;
        margin-bottom: 30px;
    }
    .dashboard-title {
        font-size: 44px;
        font-weight: 900;
        margin-bottom: 15px;
        color: #ffd700;
        text-shadow: 2px 2px 10px rgba(0,0,0,0.6);
    }
    .dashboard-subtitle {
        font-size: 20px;
        margin-bottom: 30px;
        color: #f0f0f0;
    }
    .dashboard-button {
        padding: 15px 30px;
        border-radius: 15px;
        font-size: 18px;
        font-weight: bold;
        background: #ffd700;
        color: #1a237e;
        border: none;
        cursor: pointer;
        transition: all 0.3s ease;
        margin: 8px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    .dashboard-button:hover {
        background: #ffc107;
        transform: translateY(-3px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.3);
    }
    ul {
        text-align: left;
        display: inline-block;
        list-style-type: '👉 ';
        padding-left: 20px;
        font-size: 17px;
        line-height: 1.8;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="dashboard-card">
        <div class="dashboard-title">Welcome, {st.session_state.username} 👋</div>
        <div class="dashboard-subtitle">Your personalized AI-assisted MRI Tumor Analysis Dashboard</div>
        <p>Use this powerful tool to:</p>
        <ul>
            <li>Analyze a single MRI scan with AI assistance</li>
            <li>Compare two MRI scans for progress tracking</li>
            <li>Generate professional PDF or Excel reports</li>
            <li>Securely save and review your analysis results</li>
        </ul>
        <button class="dashboard-button" onclick="window.scrollTo(0, document.body.scrollHeight);">Get Started 🚀</button>
    </div>
    """, unsafe_allow_html=True)


# ---------------- REPORTS ----------------
def reports_view():
    st.subheader("📄 Saved Reports")

    st.markdown("""
    <style>
    .report-card {
        background: linear-gradient(145deg, #e3f2fd, #ffffff);
        padding: 25px;
        border-radius: 20px;
        margin-bottom: 20px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        font-family: 'Segoe UI', sans-serif;
        border-left: 5px solid #1e88e5; /* Accent border */
    }
    .report-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0,0,0,0.15);
    }
    .report-type {
        font-weight: 700;
        font-size: 20px;
        color: #1a237e;
        margin-bottom: 5px;
    }
    .report-info {
        font-size: 15px;
        color: #555;
        line-height: 1.6;
    }
    .report-info b {
        color: #333;
    }
    </style>
    """, unsafe_allow_html=True)

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT id, report_type, file_path, created_at, patient_name, age, gender
        FROM reports ORDER BY created_at DESC LIMIT 50
    """)
    rows = cur.fetchall()
    cur.close(); conn.close()

    if not rows:
        st.info("No saved reports yet. Start by analyzing a scan!")
        return

    for r in rows:
        st.markdown(f"""
        <div class="report-card">
            <div class="report-type">Report ID: {r['id']} ({r['report_type']})</div>
            <div class="report-info">
                <b>Patient:</b> {r['patient_name']} | <b>Age:</b> {r['age']} | <b>Gender:</b> {r['gender']}
                <br><b>Generated On:</b> {r['created_at']}
            </div>
            <small class="report-path">File: {r['file_path']}</small>
        </div>
        """, unsafe_allow_html=True)

# ---------------- PROFILE ----------------
def profile_view():
    st.subheader("👤 Profile / Settings")

    st.markdown("""
    <style>
    .profile-card {
        background: linear-gradient(145deg, #f0f3f6, #ffffff);
        padding: 30px;
        border-radius: 25px;
        box-shadow: 0 12px 30px rgba(0,0,0,0.1);
        font-family: 'Segoe UI', sans-serif;
        margin-bottom: 20px;
    }
    .profile-item {
        font-size: 18px;
        margin-bottom: 15px;
        border-bottom: 1px dashed #e0e0e0;
        padding-bottom: 10px;
    }
    .profile-label {
        font-weight: 700;
        color: #1a237e;
        margin-right: 10px;
    }
    .profile-note {
        font-size: 14px;
        color: #777;
        font-style: italic;
        margin-top: 15px;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="profile-card">', unsafe_allow_html=True)
    st.markdown(f'<div class="profile-item"><span class="profile-label">Username:</span> {st.session_state.username}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="profile-item"><span class="profile-label">Email:</span> {st.session_state.email}</div>', unsafe_allow_html=True)
    st.markdown('<div class="profile-note">🚀 More features like changing password and profile picture coming soon!</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- MAIN ROUTER ----------------
# ---------------- Session State Defaults ----------------
if "forgot_password" not in st.session_state:
    st.session_state.forgot_password = False
if "reset_token" not in st.session_state:
    st.session_state.reset_token = None
if "reset_email_value" not in st.session_state:
    st.session_state.reset_email_value = ""



def main_router():
    app_header()
    if not st.session_state.logged_in:
        tab1, tab2 = st.tabs(["Login", "Sign up"])
        
        with tab1:
            show_login_page()
        
        with tab2:
            signup_view()

    else:
        with st.sidebar:
            st.title("Menu")
            choice = st.radio("", ["Dashboard", "Single MRI Scan", "Compare Two Scans", "Reports", "Profile", "Logout"], index=0)
        
        views = {
            "Dashboard": dashboard_view,
            "Single MRI Scan": single_run,
            "Compare Two Scans": compare_run,
            "Reports": reports_view,
            "Profile": profile_view,
        }

        if choice == "Logout":
            st.session_state.logged_in = False
            st.session_state.user_id = None
            st.session_state.username = None
            st.session_state.email = None
            st.rerun()
        else:
            views[choice]()

if __name__ == "__main__":
    main_router()