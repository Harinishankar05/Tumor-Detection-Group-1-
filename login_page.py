import streamlit as st
import random, string
from utils.auth import validate_login, user_exists, update_password

# ---------------- Session State Defaults ----------------


def generate_token(length=6):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def show_login_page():
    # CSS for the login page
    st.markdown("""
        <style>
        .login-card {
            max-width: 550px;
            margin: auto;
            padding: 60px;
            border-radius: 20px;
            background: #161b22;
            box-shadow: 0 15px 45px rgba(0, 0, 0, 0.4);
            text-align: center;
            border: 1px solid #30363d;
        }

        .login-header {
            font-size: 38px;
            font-weight: 900;
            color: #58a6ff;
            margin-bottom: 30px;
        }

        .stTextInput label {
            color: #c9d1d9 !important;
            font-size: 16px;
            font-weight: 600;
        }
        
        .stTextInput input[type="text"], .stTextInput input[type="password"] {
            background-color: #21262d;
            color: #c9d1d9;
            border: 1px solid #30363d;
            border-radius: 10px;
            padding: 12px 15px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        .stTextInput input:focus {
            border-color: #58a6ff;
            box-shadow: 0 0 0 2px rgba(88, 166, 255, 0.5);
            outline: none;
        }

        .stButton button {
            width: 100%;
            padding: 15px;
            border-radius: 10px;
            background: linear-gradient(145deg, #1e90ff, #0a73e1);
            color: white;
            font-weight: bold;
            font-size: 18px;
            border: none;
            cursor: pointer;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
            transition: transform 0.3s, box-shadow 0.3s;
        }
        .stButton button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
            background: linear-gradient(145deg, #0a73e1, #0b3d91);
        }
        .stButton:nth-of-type(2) button {
            background: none;
            color: #58a6ff;
            border: 1px solid #58a6ff;
            margin-top: 15px;
        }
        .stButton:nth-of-type(2) button:hover {
            background: rgba(88, 166, 255, 0.1);
            transform: none;
            box-shadow: none;
        }
        </style>
    """, unsafe_allow_html=True)

    # Main content of the login page
    st.markdown('<div class="login-card">', unsafe_allow_html=True)

    # ---------------- LOGIN ----------------
    if not st.session_state.forgot_password:
        st.markdown('<div class="login-header">🔐 Login</div>', unsafe_allow_html=True)
        email = st.text_input("Email", key="login_email_widget", placeholder="Enter your email")
        password = st.text_input("Password", type="password", key="login_password_widget", placeholder="Enter your password")

        if st.button("Login"):
            user = validate_login(email, password)
            if user:
                st.session_state.logged_in = True
                st.session_state.user_id = user["id"]
                st.session_state.username = user["username"]
                st.session_state.email = user["email"]
                st.success("✅ Logged in successfully!")
                st.rerun()
            else:
                st.error("❌ Invalid credentials")

        if st.button("Forgot Password?"):
            st.session_state.forgot_password = True
            st.rerun()

    # ---------------- FORGOT PASSWORD ----------------
    else:
        st.markdown('<div class="login-header">🔑 Reset Password</div>', unsafe_allow_html=True)

        reset_email = st.text_input(
            "Enter your registered email",
            key="reset_email_widget",
            value=st.session_state.reset_email_value
        )
        st.session_state.reset_email_value = reset_email

        if st.button("Send Reset Token"):
            if user_exists(reset_email):
                st.session_state.reset_token = generate_token()
                st.success(f"✅ Your reset token is: **{st.session_state.reset_token}**")
                st.info("Use this token below to reset your password.")
            else:
                st.error("❌ Email not found")

        if st.session_state.reset_token:
            entered_token = st.text_input("Enter Reset Token", placeholder="Enter token")
            new_pass = st.text_input("New Password", type="password")
            confirm_pass = st.text_input("Confirm New Password", type="password")

            if st.button("Reset Password"):
                if entered_token == st.session_state.reset_token:
                    if new_pass == confirm_pass:
                        update_password(reset_email, new_pass)
                        st.success("✅ Password updated! You can now log in.")
                        st.session_state.forgot_password = False
                        st.session_state.reset_token = None
                        st.session_state.reset_email_value = ""
                        st.rerun()
                    else:
                        st.error("❌ Passwords do not match")
                else:
                    st.error("❌ Invalid token")

        if st.button("Back to Login"):
            st.session_state.forgot_password = False
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)