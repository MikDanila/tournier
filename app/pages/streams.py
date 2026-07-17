import uuid

import streamlit as st

from app.config import settings
from app.database import get_sync_db
from app.models import Stream, Match, OverlayTemplate, Tournament


def render_streams():
    st.header("Streams")

    with get_sync_db() as db:
        # Get all tournaments for selector
        tournaments = db.query(Tournament).order_by(Tournament.name).all()
        tournament_options = {t.id: t.name for t in tournaments}

        # Get all streams with their relations
        streams = (
            db.query(Stream)
            .outerjoin(Tournament, Stream.tournament_id == Tournament.id)
            .outerjoin(Match, Stream.match_id == Match.id)
            .outerjoin(OverlayTemplate, Stream.overlay_template_id == OverlayTemplate.id)
            .all()
        )

        # Get all templates for dropdowns
        templates = db.query(OverlayTemplate).all()
        template_options = {None: "No template"} | {t.id: t.name for t in templates}

        if not streams:
            st.info("No streams yet. Create one below.")
        else:
            st.subheader("Existing Streams")
            for stream in streams:
                with st.expander(f"📹 {stream.name} ({stream.uuid})", expanded=False):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        tournament_name = tournament_options.get(stream.tournament_id, "Unknown")
                        match_info = (
                            f"Match #{stream.match_id} ({stream.match.map_name})"
                            if stream.match_id and stream.match
                            else "No match"
                        )
                        template_name = (
                            template_options.get(stream.overlay_template_id, "Unknown")
                            if stream.overlay_template_id
                            else "No template"
                        )
                        st.markdown(f"**Tournament:** {tournament_name}")
                        st.markdown(f"**Match:** {match_info}")
                        st.markdown(f"**Template:** {template_name}")
                        st.markdown(f"**UUID:** `{stream.uuid}`")
                        stream_url = f"{settings.HOSTNAME.rstrip('/')}/stream/{stream.uuid}"
                        st.markdown(f"**Stream widget URL:** [Open stream]({stream_url})")
                        st.caption(f"Created: {stream.created_at}")
                        st.caption(f"Updated: {stream.updated_at}")
                    with col2:
                        if st.button("Delete", key=f"del_stream_{stream.id}"):
                            db.delete(stream)
                            db.commit()
                            st.rerun()
                    st.divider()

                    # Edit section - get matches for current tournament
                    st.markdown("**Edit Stream**")
                    edit_name = st.text_input(
                        "Name",
                        value=stream.name,
                        key=f"edit_stream_name_{stream.id}",
                    )
                    edit_tournament_id = st.selectbox(
                        "Tournament",
                        options=list(tournament_options.keys()),
                        format_func=lambda x: tournament_options[x],
                        index=list(tournament_options.keys()).index(stream.tournament_id),
                        key=f"edit_stream_tournament_{stream.id}",
                    )

                    # Filter matches by selected tournament
                    if edit_tournament_id:
                        tournament_matches = (
                            db.query(Match)
                            .filter(Match.tournament_id == edit_tournament_id)
                            .all()
                        )
                    else:
                        tournament_matches = db.query(Match).all()
                    match_options_edit = (
                        {None: "No match"}
                        | {m.id: f"Match #{m.id} ({m.map_name})" for m in tournament_matches}
                    )
                    edit_match_id = st.selectbox(
                        "Match",
                        options=list(match_options_edit.keys()),
                        format_func=lambda x: match_options_edit[x],
                        index=list(match_options_edit.keys()).index(stream.match_id)
                        if stream.match_id in match_options_edit
                        else 0,
                        key=f"edit_stream_match_{stream.id}",
                    )
                    edit_template_id = st.selectbox(
                        "Overlay Template",
                        options=list(template_options.keys()),
                        format_func=lambda x: template_options[x],
                        index=list(template_options.keys()).index(stream.overlay_template_id)
                        if stream.overlay_template_id in template_options
                        else 0,
                        key=f"edit_stream_template_{stream.id}",
                    )

                    if st.button("Save Changes", key=f"save_stream_{stream.id}"):
                        if edit_name and edit_template_id:
                            stream.name = edit_name
                            stream.tournament_id = edit_tournament_id
                            stream.match_id = edit_match_id
                            stream.overlay_template_id = edit_template_id
                            db.commit()
                            st.success(f"Stream '{edit_name}' updated!")
                            st.rerun()
                        else:
                            st.error("Name and overlay template is required")

        st.divider()

        # Create new stream form
        st.subheader("Create New Stream")

        if st.session_state.pop("reset_stream_form", False):
            st.session_state["stream_name"] = ""

        success_message = st.session_state.pop("stream_success", None)
        if success_message:
            st.success(success_message)

        # Tournament selector for filtering matches
        if not tournament_options:
            st.warning("No tournaments available. Create a tournament first.")
            return

        selected_tournament_id = st.selectbox(
            "Tournament",
            options=list(tournament_options.keys()),
            format_func=lambda x: tournament_options[x],
            key="stream_tournament",
        )

        new_name = st.text_input(
            "Stream Name",
            max_chars=100,
            key="stream_name",
            placeholder="e.g., Main Stream",
        )

        # Filter matches by selected tournament
        if selected_tournament_id:
            tournament_matches = (
                db.query(Match)
                .filter(Match.tournament_id == selected_tournament_id)
                .all()
            )
        else:
            tournament_matches = db.query(Match).all()

        match_options_create = (
            {None: "No match"}
            | {m.id: f"Match #{m.id} ({m.map_name})" for m in tournament_matches}
        )
        new_match_id = st.selectbox(
            "Match (optional)",
            options=list(match_options_create.keys()),
            format_func=lambda x: match_options_create[x],
            key="stream_match",
        )
        new_template_id = st.selectbox(
            "Overlay Template (optional)",
            options=list(template_options.keys()),
            format_func=lambda x: template_options[x],
            key="stream_template",
        )

        if st.button("Create Stream", key="create_stream"):
            if new_name:
                stream_uuid = str(uuid.uuid4())
                stream = Stream(
                    uuid=stream_uuid,
                    name=new_name,
                    tournament_id=selected_tournament_id,
                    match_id=new_match_id,
                    overlay_template_id=new_template_id,
                )
                db.add(stream)
                db.commit()
                st.session_state["reset_stream_form"] = True
                st.session_state["stream_success"] = (
                    f"Stream '{new_name}' created! UUID: {stream_uuid}"
                )
                st.rerun()
            else:
                st.error("Name is required")
