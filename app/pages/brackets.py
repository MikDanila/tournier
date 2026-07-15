from typing import List

from sqlalchemy.orm import Session
import streamlit as st

from app.database import get_sync_db
from app.models import Match, Team, Tournament


def render_brackets():
    """Render bracket management page."""
    st.header("Tournament Brackets")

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

        teams = db.query(Team).filter(Team.tournament_id == selected_tour_id).all()
        team_options = {t.id: t.name for t in teams}

        st.subheader(f"Bracket: {selected_tournament.name}")

         # Create matches form
        with st.expander("Create Match", expanded=False):
            with st.form("create_match"):
                col1, col2 = st.columns(2)
                team_options_list: list[int] = list(team_options.keys())
                with col1:
                    team1_id: int | None = st.selectbox("Team 1", options=team_options_list,
                        format_func=lambda x: team_options.get(x, "TBD"))
                with col2:
                    team2_id: int | None = st.selectbox("Team 2", options=team_options_list,
                        format_func=lambda x: team_options.get(x, "TBD"))

                map_name = st.text_input("Map Name", max_chars=100)
                round_num = st.number_input("Round", min_value=1, max_value=10, value=1)
                match_order = st.number_input("Match Order in Round", min_value=1, max_value=16, value=1)

                if st.form_submit_button("Create Match"):
                    if team1_id != team2_id:
                        match = Match(
                            tournament_id=selected_tour_id,
                            team1_id=team1_id,
                            team2_id=team2_id,
                            map_name=map_name if map_name else None,
                            round=round_num,
                            match_order=match_order
                        )
                        db.add(match)
                        db.commit()
                        st.success("Match created!")
                        st.rerun()
                    else:
                        st.error("Please select two different teams")

        # Edit existing matches
        st.subheader("Matches")
        matches = db.query(Match).filter(Match.tournament_id == selected_tour_id).order_by(Match.round, Match.match_order).all()

        if not matches:
            st.info("No matches yet. Create one above.")
        else:
            render_matches(db, matches, team_options)

        if matches:
            st.subheader("Bracket Preview")
            render_bracket_visual(matches, team_options)


def render_matches(db: Session, matches: List[Match], team_options: dict[int, str]):
    rounds = {}
    for match in matches:
        if match.round not in rounds:
            rounds[match.round] = []
        rounds[match.round].append(match)

    for round_num in sorted(rounds.keys()):
        st.markdown(f"### Round {round_num}")
        round_matches = rounds[round_num]

        # Display as columns
        cols = st.columns(len(round_matches)) if len(round_matches) <= 4 else st.columns(4)
        for idx, match in enumerate(round_matches):
            with cols[idx % 4]:
                with st.container():
                    team1_name = team_options.get(match.team1_id, "TBD")
                    team2_name = team_options.get(match.team2_id, "TBD")

                    st.markdown(f"**Match {match.match_order}**")
                    if match.map_name:
                        st.caption(f"Map: {match.map_name}")

                    # Display teams and scores
                    t1_col, t2_col = st.columns(2)
                    with t1_col:
                        st.markdown(f"{team1_name}")
                    with t2_col:
                        st.markdown(f"{team2_name}")
                    score1, score2 = st.columns(2)
                    with score1:
                        s1 = st.number_input(f"Score {team1_name}", value=match.team1_score,
                                            key=f"score1_{match.id}", min_value=0)
                    with score2:
                        s2 = st.number_input(f"Score {team2_name}", value=match.team2_score,
                                            key=f"score2_{match.id}", min_value=0)

                    if st.button("Update Score", key=f"update_{match.id}"):
                        match.team1_score = s1
                        match.team2_score = s2
                        db.commit()
                        st.rerun()

                    # Winner selection
                    winner_id = st.selectbox("Winner",
                                            options=[None, match.team1_id, match.team2_id],
                                            format_func=lambda x: team_options.get(x, "Не определен"),
                                            key=f"winner_{match.id}")
                    if st.button("Set Winner", key=f"set_winner_{match.id}"):
                        match.winner_id = winner_id
                        db.commit()
                        st.rerun()

                    # Show winner
                    if match.winner_id:
                        st.success(f"Победитель матча: {team_options.get(match.winner_id, 'Error')}")

                    # Edit match details
                    with st.expander("Edit"):
                        new_map = st.text_input("Map", value=match.map_name or "", key=f"map_{match.id}")
                        if st.button("Update Map", key=f"upd_map_{match.id}"):
                            match.map_name = new_map if new_map else None
                            db.commit()
                            st.rerun()

                        if st.button("Delete Match", key=f"del_match_{match.id}"):
                            db.delete(match)
                            db.commit()
                            st.rerun()

                    st.divider()


def render_bracket_visual(matches: List[Match], team_options: dict[int, str]):
    """Render a simple text-based bracket visualization."""
    # Group by round
    rounds = {}
    for match in matches:
        if match.round not in rounds:
            rounds[match.round] = []
        rounds[match.round].append(match)

    for round_num in sorted(rounds.keys()):
        st.markdown(f"**Round {round_num}**")
        for match in rounds[round_num]:
            team1 = team_options.get(match.team1_id, "TBD")
            team2 = team_options.get(match.team2_id, "TBD")
            winner = f" → **{team_options.get(match.winner_id, '')}**" if match.winner_id else ""
            st.markdown(f"- {team1} vs {team2} ({match.team1_score}:{match.team2_score}){winner}")
