import streamlit as st

from app.pages.brackets import render_brackets
from app.pages.overlay_templates import render_overlay_templates
from app.pages.streams import render_streams
from app.pages.teams import render_teams
from app.pages.tournaments import render_tournaments


def admin_panel():
    """Render admin panel with navigation."""
    st.set_page_config(page_title="Tournament Admin", page_icon="🏆", layout="wide")

    st.title("🏆 Tournament Admin Panel")
    st.sidebar.title("Navigation")

    # Navigation
    page = st.sidebar.radio("Go to", ["Tournaments", "Teams", "Brackets", "Overlay Templates", "Streams"])

    if st.sidebar.button("Logout"):
        st.session_state["authenticated"] = False
        st.session_state["username"] = None
        st.rerun()

    # Import and render pages
    if page == "Tournaments":
        render_tournaments()
    elif page == "Teams":
        render_teams()
    elif page == "Brackets":
        render_brackets()
    elif page == "Overlay Templates":
        render_overlay_templates()
    elif page == "Streams":
        render_streams()
