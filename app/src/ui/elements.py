"""Small HTML pieces shared by SnapClass screens.

Styles for every class used here are in src/ui/base_layout.py.
Any text that can come from a user (student, teacher or subject names,
codes, sections) must go through esc() before it is put into HTML.
The helpers below escape their text arguments themselves.
"""
from html import escape

import streamlit as st

# Shown in the app footer. Keep in step with landing/templates/index.html.
CREDIT = "Built by Khushboo"

def esc(value) -> str:
    """Escape any value for safe use in HTML text or attributes."""
    return escape("" if value is None else str(value), quote=True)


def icon(name: str) -> str:
    """Decorative icon from src/ui/icons.py, drawn by CSS in base_layout.py."""
    return f'<span class="sc-i sc-i--{name}" aria-hidden="true"></span>'


def brand_html() -> str:
    return '<div class="sc-brand"><span class="sc-mark" aria-hidden="true"></span><span>SnapClass</span></div>'


def badge(is_present: bool) -> str:
    """Attendance status: icon + word. Never a button, never colour alone."""
    if is_present:
        return f'<span class="sc-badge sc-badge--present">{icon("check")}Present</span>'
    return f'<span class="sc-badge sc-badge--absent">{icon("close")}Absent</span>'


def render(html: str, width="stretch"):
    st.html(html, width=width)


def page_intro(title: str, text: str | None = None):
    """Page heading plus one plain sentence under it."""
    st.markdown(f"# {esc(title)}")
    if text:
        render(f'<p class="sc-lead">{esc(text)}</p>')


def role_row(icon_name: str, title: str, text: str) -> str:
    return (
        '<div class="sc-role">'
        f'<span class="sc-role__icon">{icon(icon_name)}</span>'
        f'<div><p class="sc-role__title">{esc(title)}</p>'
        f'<p class="sc-role__text">{esc(text)}</p></div>'
        '</div>'
    )


def state_box(title: str, text: str | None = None):
    """Empty or error state: what happened and what to do next."""
    body = f'<p class="sc-state__text">{esc(text)}</p>' if text else ""
    render(f'<div class="sc-state" role="status"><p class="sc-state__title">{esc(title)}</p>{body}</div>')


def register_table(columns: list[str], rows: list[list[str]], stack_on_phone: bool = True) -> str:
    """Build a table. Cells are raw HTML: escape text with esc() or use badge().

    On phones each row turns into a stacked card that labels every value.
    """
    head = "".join(f'<th scope="col">{esc(c)}</th>' for c in columns)
    body = "".join(
        "<tr>" + "".join(
            f'<td data-label="{esc(columns[i])}"><span class="sc-cell">{cell}</span></td>'
            for i, cell in enumerate(row)
        ) + "</tr>"
        for row in rows
    )
    cls = "sc-table sc-table--stack" if stack_on_phone else "sc-table"
    return (
        f'<div class="sc-table-wrap"><table class="{cls}">'
        f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def footer():
    render(f'<div class="sc-footer"><span>SnapClass</span><span>{esc(CREDIT)}</span></div>')


def notice(kind: str, text: str):
    """Inline message by a form. kind: "error" or "success".

    Errors use role="alert" so screen readers announce them.
    """
    icon_name = "error" if kind == "error" else "check_circle"
    role = "alert" if kind == "error" else "status"
    render(
        f'<div class="sc-notice sc-notice--{kind}" role="{role}">'
        f'{icon(icon_name)}<p>{esc(text)}</p></div>'
    )
