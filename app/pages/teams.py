import streamlit as st

from app.config import settings
from app.database import get_sync_db
from app.models import Team, Tournament

import os
import uuid

TEAM_AVATAR_FALLBACK = "🏆"

def render_team_avatar(avatar_url, width=80):
    if not avatar_url:
        st.markdown(
            f"<span style='font-size:60px'>{TEAM_AVATAR_FALLBACK}</span>",
            unsafe_allow_html=True,
        )
        return
    try:
        # Local file paths must exist; URLs are passed through and may raise below.
        if not avatar_url.startswith(("http://", "https://", "data:")):
            if not os.path.exists(avatar_url):
                raise FileNotFoundError(avatar_url)
        st.image(avatar_url, width=width)
    except Exception:
        st.markdown(
            f"<span style='font-size:60px'>{TEAM_AVATAR_FALLBACK}</span>",
            unsafe_allow_html=True,
        )

def render_teams():
    st.header("Teams")

    with get_sync_db() as db:
        tournaments = db.query(Tournament).all()
        if not tournaments:
            st.warning("Create a tournament first!")
            return

        tournament_names = {t.id: t.name for t in tournaments}
        selected_tour_id = st.selectbox("Select Tournament", options=list(tournament_names.keys()),
                                        format_func=lambda x: str(tournament_names[x]))

        selected_tournament = db.query(Tournament).get(selected_tour_id)
        if not selected_tournament:
            return

        st.subheader(f"Teams in: {selected_tournament.name}")

        if st.session_state.pop("reset_create_team_form", False):
            st.session_state["create_team_name"] = ""
            st.session_state["create_team_player1"] = ""
            st.session_state["create_team_player2"] = ""
            st.session_state["create_team_player3"] = ""
            st.session_state["create_team_avatar_option"] = "URL"
            st.session_state["create_team_avatar_url"] = ""
            uploader_version = st.session_state.get("create_team_uploader_version", 0)
            st.session_state["create_team_uploader_version"] = uploader_version + 1

        success_message = st.session_state.pop("create_team_success", None)
        if success_message:
            st.success(success_message)

        if "create_team_uploader_version" not in st.session_state:
            st.session_state["create_team_uploader_version"] = 0

        with st.expander("Create New Team", expanded=False):
            team_name = st.text_input(
                "Team Name",
                max_chars=100,
                key="create_team_name",
            )
            player1 = st.text_input(
                "Player 1",
                max_chars=50,
                key="create_team_player1",
            )
            player2 = st.text_input(
                "Player 2",
                max_chars=50,
                key="create_team_player2",
            )
            player3 = st.text_input(
                "Player 3",
                max_chars=50,
                key="create_team_player3",
            )
            avatar_option = st.radio(
                "Avatar",
                ["URL", "Upload"],
                key="create_team_avatar_option",
            )

            avatar_url = ""
            uploaded_file = None
            if avatar_option == "URL":
                avatar_url = st.text_input(
                    "Avatar URL",
                    max_chars=500,
                    key="create_team_avatar_url",
                )
            else:
                uploader_version = st.session_state["create_team_uploader_version"]
                uploaded_file = st.file_uploader(
                    "Choose image",
                    type=["png", "jpg", "jpeg"],
                    key=f"create_team_upload_{uploader_version}",
                )

            if st.button("Create Team", key="create_team"):
                if team_name and player1 and player2 and player3 and (avatar_url or uploaded_file):
                    if uploaded_file is not None:
                        os.makedirs(settings.UPLOADS_DIR, exist_ok=True)
                        ext = uploaded_file.name.rsplit(".", 1)[-1].lower()
                        filename = f"{uuid.uuid4()}.{ext}"
                        filepath = os.path.join(settings.UPLOADS_DIR, filename)
                        with open(filepath, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        if settings.HOSTNAME:
                            avatar_url = f"{settings.HOSTNAME.rstrip('/')}/uploads/{filename}"
                        else:
                            avatar_url = filepath

                    team = Team(
                        tournament_id=selected_tour_id,
                        name=team_name,
                        player1=player1,
                        player2=player2,
                        player3=player3,
                        avatar_url=avatar_url
                    )
                    db.add(team)
                    db.commit()
                    st.session_state["reset_create_team_form"] = True
                    st.session_state["create_team_success"] = (
                        f"Team '{team_name}' created!"
                    )
                    st.rerun()
                else:
                    st.error("Please fill all team and player fields")

        teams = db.query(Team).filter(Team.tournament_id == selected_tour_id).all()

        if not teams:
            st.info("No teams yet. Create one above.")
        else:
            for team in teams:
                with st.container():
                    col1, col2, col3 = st.columns([1, 3, 1])
                    with col1:
                        render_team_avatar(team.avatar_url, width=80)
                    with col2:
                        st.markdown(f"**{team.name}**")
                        st.caption(f"Players: {team.player1}, {team.player2}, {team.player3}")
                    with col3:
                        if st.button("Delete", key=f"del_team_{team.id}"):
                            db.delete(team)
                            db.commit()
                            st.rerun()
                    st.divider()
