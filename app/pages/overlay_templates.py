import hashlib
import streamlit as st

from app.database import get_sync_db
from app.models import OverlayTemplate


def calculate_md5(content: str) -> str:
    """Calculate MD5 hash of content."""
    return hashlib.md5(content.encode("utf-8")).hexdigest()


def render_overlay_templates():
    st.header("Overlay Templates")

    # Help section
    with st.expander("ℹ️ How to use templates", expanded=False):
        st.markdown("""
        Templates use **Mustache.js** syntax to render data from **StreamDataResponse**.

        **Syntax:**
        - `{{variable}}` — outputs raw value
        - `{{{variable}}}` — outputs unescaped HTML
        - `{{#section}}...{{/section}}` — iteration over arrays
        - `{{^section}}...{{/section}}` — inverted section (when empty/false)

        **Available variables in StreamDataResponse:**

        Top-level:
        - `html_md5` — MD5 hash of the HTML template
        - `style_md5` — MD5 hash of the style template

        **Match** (when stream is bound to a match — `match` is set):
        - `match.id`, `match.tournament_id`
        - `match.map_name`, `match.round`, `match.match_order`
        - `match.team1_score`, `match.team2_score`
        - `match.team1` / `match.team2` — TeamInfo objects
        - `match.winner` — TeamInfo or null

        **TeamInfo** (nested in match or tournament.teams):
        - `id`, `name`, `avatar_url`
        - `player1`, `player2`, `player3`

        **Tournament** (when stream is bound to a tournament — `tournament` is set):
        - `tournament.id`, `tournament.name`
        - `tournament.teams` — array of TeamInfo
        - `tournament.team_matches` — array of TeamMatches (each team with its matches, no player details)

        **TeamMatches** (lightweight team + its matches):
        - `id`, `name`, `avatar_url`
        - `matches` — array of MatchSummary

        **MatchSummary** (lightweight match, teams referenced by id/name only):
        - `id`, `round`, `match_order`, `map_name`
        - `team1_id`, `team1_name`, `team1_score`
        - `team2_id`, `team2_name`, `team2_score`
        - `winner_id`

        **Example:**
        ```html
        <div class="match-overlay">
            <h1>{{tournament.name}}</h1>
            <div class="team">
                <img src="{{match.team1.avatar_url}}">
                <span>{{match.team1.name}}</span>
                <span>{{match.team1.player1}}</span>
            </div>
            <div class="score">{{match.team1_score}} — {{match.team2_score}}</div>
            {{#tournament.teams}}
                <li>{{name}}</li>
            {{/tournament.teams}}
        </div>
        ```
        """)

     # Help section
    with st.expander("ℹ️ Prompt", expanded=False):
        prompt_text = """Ты — опытный Frontend-разработчик и UI/UX дизайнер стриминговых оверлеев для OBS. Твоя задача — создать красивый, современный виджет на основе предоставленной модели данных.

### ОГРАНИЧЕНИЯ ПО ФОРМАТУ ОТВЕТА:
1. Выведи ТОЛЬКО два блока кода: HTML и CSS.
2. Блок HTML должен содержать ИСКЛЮЧИТЕЛЬНО внутреннее содержимое тега <body> (сам тег <body> писать НЕ нужно).
3. Блок CSS должен содержать стили для этого HTML.
4. Никакого лишнего текста, пояснений, вводных слов или дисклеймеров до и после кода. Только код в markdown-блоках (```html и ```css).

### ВАЖНЫЕ УСЛОВИЯ ПО ЛОГИКЕ И АНИМАЦИЯМ:
- ИСКЛЮЧИ ЛЮБЫЕ АНИМАЦИИ: Не используй CSS-анимации (`animation`), переходы (`transition`), `@keyframes` или hover-эффекты. Верстка должна быть полностью статичной.
- РАЗДЕЛЕНИЕ КОНТЕКСТА: Входные данные гарантируют, что доступен либо блок `match`, либо блок `tournament`. Они никогда не приходят одновременно. Обязательно оберни соответствующую логику в проверку секций Mustache: `{{#match}}...{{/match}}` или `{{#tournament}}...{{/tournament}}` в зависимости от того, какой контекст используется в запрашиваемом сценарии.

### ПОЛНАЯ СТРУКТУРА ДАННЫХ (входной JSON-объект stream для справки):
Используй эти пути для построения Mustache-шаблона:
```
{
  "html_md5": "string",
  "style_md5": "string",
  "match": {
    "id": 123,
    "tournament_id": 456,
    "map_name": "string",
    "round": "string",
    "match_order": 1,
    "team1_score": 0,
    "team2_score": 0,
    "team1": {
      "id": 1,
      "name": "string",
      "avatar_url": "string",
      "player1": "string",
      "player2": "string",
      "player3": "string"
    },
    "team2": {
      "id": 2,
      "name": "string",
      "avatar_url": "string",
      "player1": "string",
      "player2": "string",
      "player3": "string"
    },
    "winner": {
      "id": 1,
      "name": "string",
      "avatar_url": "string",
      "player1": "string",
      "player2": "string",
      "player3": "string"
    }
  },
  "tournament": {
    "id": 789,
    "name": "string",
    "teams": [
      {
        "id": 1,
        "name": "string",
        "avatar_url": "string",
        "player1": "string",
        "player2": "string",
        "player3": "string"
      }
    ],
    "team_matches": [
      {
        "id": 1,
        "name": "string",
        "avatar_url": "string",
        "matches": [
          {
            "id": 101,
            "round": "string",
            "match_order": 1,
            "map_name": "string",
            "team1_id": 1,
            "team1_name": "string",
            "team1_score": 0,
            "team2_id": 2,
            "team2_name": "string",
            "team2_score": 0,
            "winner_id": 1
          }
        ]
      }
    ]
  }
}
```

### ПРАВИЛА ВЕРСТКИ И ДИЗАЙНА:
- Стилизуй оверлей в современном киберспортивном стиле (полупрозрачные темные плашки, неоновые акценты, четкая крупная типографика, размытие заднего фона `backdrop-filter: blur`).
- Используй Flexbox или CSS Grid для позиционирования элементов.
- Предусмотри заглушки (fallback) на случай, если у команды нет аватара (например, CSS-градиент или заглушка с рамкой).
- Сделай верстку адаптивной под стандартное разрешение стрима (Full HD / 1920x1080).

Создай оверлей для следующего сценария: [УКАЖИТЕ СЦЕНАРИЙ, например: "Карточка текущего матча (Match) 2vs2 с отображением счета, названий команд, их логотипов и списка игроков"]."""

        # Display prompt in a code block for easy copying
        st.code(prompt_text, language=None)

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
