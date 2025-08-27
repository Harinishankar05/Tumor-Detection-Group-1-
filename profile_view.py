import streamlit as st

def profile_view():
    st.subheader("👤 Profile / Settings")
    st.markdown('<div class="profile-card">', unsafe_allow_html=True)
    st.markdown(f'<div><b>Username:</b> {st.session_state.username}</div>', unsafe_allow_html=True)
    st.markdown(f'<div><b>Email:</b> {st.session_state.email}</div>', unsafe_allow_html=True)
    st.markdown('<div><b>Change Password:</b> (*Add password reset here*)</div>', unsafe_allow_html=True)
    st.markdown('<div><b>Other Settings:</b> (*Add profile picture, notifications, etc.*)</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
