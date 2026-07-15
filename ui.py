import streamlit as st

from app.pages.admin_panel import admin_panel
from app.pages.login_page import login_page


def main():
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False

    if st.session_state["authenticated"]:
        admin_panel()
    else:
        login_page()

if __name__ == "__main__":
    main()
