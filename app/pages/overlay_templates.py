import hashlib
import streamlit as st

from app.database import get_sync_db
from app.models import OverlayTemplate


def calculate_md5(content: str) -> str:
    """Calculate MD5 hash of content."""
    return hashlib.md5(content.encode("utf-8")).hexdigest()


def render_overlay_templates():
    st.header("Overlay Templates")

    with get_sync_db() as db:
        # Display existing templates
        templates = db.query(OverlayTemplate).order_by(OverlayTemplate.name).all()

        if not templates:
            st.info("No overlay templates yet. Create one below.")
        else:
            st.subheader("Existing Templates")
            for template in templates:
                with st.expander(f"📝 {template.name}", expanded=False):
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.markdown(f"**HTML MD5:** `{template.html_md5}`")
                        st.markdown(f"**Style MD5:** `{template.style_md5}`")
                        st.caption(f"Created: {template.created_at}")
                        st.caption(f"Updated: {template.updated_at}")
                    with col2:
                        if st.button("Delete", key=f"del_ot_{template.id}"):
                            db.delete(template)
                            db.commit()
                            st.rerun()
                    st.divider()

                    # Edit section
                    st.markdown("**Edit Template**")
                    edit_name = st.text_input(
                        "Name",
                        value=template.name,
                        key=f"edit_name_{template.id}",
                    )
                    edit_html = st.text_area(
                        "HTML",
                        value=template.html,
                        height=200,
                        key=f"edit_html_{template.id}",
                    )
                    edit_style = st.text_area(
                        "Style (CSS)",
                        value=template.style,
                        height=150,
                        key=f"edit_style_{template.id}",
                    )

                    if st.button("Save Changes", key=f"save_ot_{template.id}"):
                        if edit_name and edit_html is not None:
                            template.name = edit_name
                            template.html = edit_html
                            template.style = edit_style
                            template.html_md5 = calculate_md5(edit_html)
                            template.style_md5 = calculate_md5(edit_style)
                            db.commit()
                            st.success(f"Template '{edit_name}' updated!")
                            st.rerun()
                        else:
                            st.error("Name are required")

        st.divider()

        # Create new template form
        st.subheader("Create New Template")

        if st.session_state.pop("reset_ot_form", False):
            st.session_state["ot_name"] = ""
            st.session_state["ot_html"] = ""
            st.session_state["ot_style"] = ""

        success_message = st.session_state.pop("ot_success", None)
        if success_message:
            st.success(success_message)

        new_name = st.text_input(
            "Template Name",
            max_chars=100,
            key="ot_name",
            placeholder="e.g., Main Overlay",
        )
        new_html = st.text_area(
            "HTML",
            height=200,
            key="ot_html",
            placeholder="<div class='overlay'>...</div>",
        )
        new_style = st.text_area(
            "Style (CSS)",
            height=150,
            key="ot_style",
            placeholder=".overlay { color: white; }",
        )

        if st.button("Create Template", key="create_ot"):
            if new_name and new_html is not None:
                html_md5 = calculate_md5(new_html)
                style_md5 = calculate_md5(new_style)

                template = OverlayTemplate(
                    name=new_name,
                    html=new_html,
                    html_md5=html_md5,
                    style=new_style,
                    style_md5=style_md5,
                )
                db.add(template)
                db.commit()
                st.session_state["reset_ot_form"] = True
                st.session_state["ot_success"] = f"Template '{new_name}' created!"
                st.rerun()
            else:
                st.error("Name and HTML are required")
