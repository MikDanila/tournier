from sqlalchemy import select
import streamlit as st

from app.auth import verify_password
from app.database import get_sync_db
from app.models import User

def login_page():
    st.set_page_config(page_title="Tournament Admin", page_icon="🏆")

    st.title("🏆 Tournament Admin Panel")
    st.markdown("Please login to continue")

    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter username")
        password = st.text_input("Password", type="password", placeholder="Enter password")

        submitted = st.form_submit_button("Login")
        if submitted:
            with get_sync_db() as db:
                result = db.execute(select(User)).scalar()
                if result is not None and verify_password(password, result.password_hash):
                    print("SUCCESS")
                    st.session_state["authenticated"] = True
                    st.session_state["username"] = username
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid username or password")
