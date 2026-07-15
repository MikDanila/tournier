import streamlit as st

from app.database import get_sync_db
from app.models import Tournament

def render_tournaments():
    st.header("Tournaments")

    with get_sync_db() as db:
        with st.expander("Create New Tournament", expanded=False):
            with st.form("create_tournament"):
                name = st.text_input("Tournament Name", max_chars=100)

                if st.form_submit_button("Create Tournament"):
                    if name:
                        tournament = Tournament(name=name)
                        db.add(tournament)
                        db.commit()
                        st.success(f"Tournament '{name}' created!")
                        st.rerun()
                    else:
                        st.error("Please enter tournament name")

            st.subheader("All Tournaments")
            tournaments = db.query(Tournament).order_by(Tournament.created_at.desc()).all()

            if not tournaments:
                st.info("No tournaments yet. Create one above.")
            else:
                for tournament in tournaments:
                    with st.container():
                        col1, col2, col3 = st.columns([3, 1, 1])
                        with col1:
                            st.markdown(f"**{tournament.name}**")
                            st.caption(f"{tournament.created_at}")
                        with col2:
                            team_count = len(tournament.teams)
                            match_count = len(tournament.matches)
                            st.metric("Teams", team_count)
                            st.metric("Matches", match_count)
                        with col3:
                            if st.button("Delete", key=f"del_tour_{tournament.id}"):
                                db.delete(tournament)
                                db.commit()
                                st.rerun()
                        st.divider()
