"""Subjects tab: the teacher's subject list, creating a subject and sharing its join code.

UI only. Loading and saving live in teacher_screen.py and are passed in,
so this module never imports the database and ui_preview.py can show it
with fakes. Every subject field is user-entered text: escape it with esc().
"""
import io
from typing import Callable
from urllib.parse import quote

import segno
import streamlit as st

from src.app_settings import APP_URL, APP_URL_IS_PLACEHOLDER
from src.ui.elements import esc, notice, page_intro, render, state_box

# create(code, name, section) -> True if saved
Create = Callable[[str, str, str], bool]


def join_link(subject_code: str) -> str:
    return f"{APP_URL}/?join-code={quote(str(subject_code), safe='')}"


def _plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


# ---------------------------------------------------------------- create
@st.dialog("Create a subject")
def create_subject_dialog(create: Create):
    render('<p class="sc-muted">You’ll get a join code to give your students.</p>')
    with st.form("create_subject", border=False):
        name = st.text_input("Subject name", placeholder="Physics", key="new_subject_name")
        section = st.text_input("Class or section", placeholder="11-B", key="new_subject_section")
        code = st.text_input(
            "Join code", placeholder="PHY11B", key="new_subject_code",
            help="Students type this code to join. Use letters and numbers, with no spaces.",
        )
        message = st.empty()
        submitted = st.form_submit_button("Create subject", type="primary", width="stretch")

    if not submitted:
        return
    name, section, code = (v.strip() for v in (name or "", section or "", code or ""))
    if not (name and section and code):
        with message.container():
            notice("error", "Fill in the subject name, class or section, and join code.")
        return
    if any(ch.isspace() for ch in code):
        with message.container():
            notice("error", "The join code can’t contain spaces. Try something like PHY11B.")
        return

    with st.spinner("Creating the subject…"):
        ok = create(code, name, section)
    if ok:
        st.toast(f"{name} created. Share its join code with your students.", icon=":material/check_circle:")
        st.rerun()
    with message.container():
        notice("error", "The subject couldn’t be created. Check your connection and try again. "
                        "If it keeps failing, try a different join code.")


# ----------------------------------------------------------------- share
@st.dialog("Share the join code", width="large")
def share_subject_dialog(subject_name: str, section: str, subject_code: str):
    link = join_link(subject_code)
    render(f'<p class="sc-share-subject">{esc(subject_name)} <span class="sc-muted">· {esc(section)}</span></p>'
           '<p class="sc-muted">Students can scan the QR code with their phone, open the link, '
           'or type the join code after signing in to SnapClass.</p>')

    qr_png = io.BytesIO()
    segno.make(link).save(qr_png, kind="png", scale=8, border=2, dark="#1E2A22")

    c1, c2 = st.columns([1, 1.4], gap="large")
    with c1:
        st.image(qr_png.getvalue(), caption="QR code for the join link", width=220)
    with c2:
        render(f'<p class="sc-label">Join code</p><p class="sc-joincode">{esc(subject_code)}</p>')
        st.code(link, language=None, wrap_lines=True)
        render('<p class="sc-muted sc-small">Use the copy button on the link to paste it into WhatsApp or email.</p>')

    if APP_URL_IS_PLACEHOLDER:
        render('<p class="sc-muted sc-small"><strong>Not deployed yet:</strong> this link uses a placeholder '
               'address. Set SNAPCLASS_APP_URL to your app’s address and the link and QR code will use it. '
               'The join code works now.</p>')


# ------------------------------------------------------------------ list
def _subject_row(sub: dict):
    with st.container(border=True, key=f"sc_subject_{sub['subject_id']}"):
        with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
            render(
                '<div class="sc-subject">'
                f'<p class="sc-subject__name">{esc(sub["name"])} '
                f'<span class="sc-muted">· {esc(sub["section"])}</span></p>'
                f'<p class="sc-subject__meta">Join code <span class="sc-code">{esc(sub["subject_code"])}</span>'
                f' · {_plural(sub.get("total_students", 0), "student", "students")}'
                f' · {_plural(sub.get("total_classes", 0), "class", "classes")} taken</p>'
                '</div>',
                width="content",
            )
            if st.button("Share join code", icon=":material/qr_code_2:", key=f"share_{sub['subject_id']}"):
                share_subject_dialog(sub["name"], sub["section"], sub["subject_code"])


def subjects_view(subjects: list[dict], create: Create):
    with st.container(horizontal=True, vertical_alignment="bottom", horizontal_alignment="distribute"):
        with st.container(width="content", gap=None):
            page_intro("Subjects", "Each subject has a join code. Share it so your students can join.")
        if st.button("Create a subject", type="primary", icon=":material/add:", key="subjects_create"):
            create_subject_dialog(create)

    if not subjects:
        state_box("No subjects yet",
                  "Create your first subject. You’ll get a join code and a QR code to give your students.")
        return

    for sub in sorted(subjects, key=lambda s: str(s["name"]).lower()):
        _subject_row(sub)
