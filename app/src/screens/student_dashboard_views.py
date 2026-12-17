"""Student dashboard: subjects with attendance, joining and leaving a subject.

UI only. Loading, lookups and saving live in student_screen.py and are passed
in, so this module never imports the database and ui_preview.py can show it
with fakes. Subject and student names are user-entered text: escape with esc().

Each subject: {"subject_id", "name", "subject_code", "section", "attended",
               "total", "history": [(timestamp, is_present), ...] newest first}
"""
import time
from datetime import datetime
from typing import Callable

import streamlit as st

from src.screens.teacher_attendance_views import teacher_header
from src.ui.elements import badge, esc, footer, notice, page_intro, register_table, render, state_box

Lookup = Callable[[str], tuple[str, dict | None]]   # code -> ("ok"|"not_found"|"already", subject)
Save = Callable[[object], bool]                     # subject_id -> True if saved

RECENT = 5


def _percent(part: int, whole: int) -> int:
    return round(100 * part / whole) if whole else 0


def _date(ts: str | None) -> str:
    if not ts:
        return "Date not recorded"
    try:
        t = datetime.fromisoformat(ts.split(".")[0])
    except ValueError:
        return ts
    return f"{t.day} {t:%b %Y}, {t:%I:%M %p}".replace(", 0", ", ")


def _clear_join_link():
    st.query_params.clear()


# --------------------------------------------------------------- join by code
@st.dialog("Join a subject")
def join_dialog(lookup: Lookup, join: Save):
    render('<p class="sc-muted">Type the join code your teacher gave you.</p>')
    with st.form("join_subject", border=False):
        code = st.text_input("Join code", placeholder="PHY11B", key="join_code_input")
        message = st.empty()
        submitted = st.form_submit_button("Join subject", type="primary", width="stretch")

    if not submitted:
        return
    code = (code or "").strip()
    if not code:
        with message.container():
            notice("error", "Type the join code to join a subject.")
        return

    with st.spinner("Looking up the code…"):
        outcome, subject = lookup(code)
    if outcome == "not_found":
        with message.container():
            notice("error", f"No subject has the code {code}. Check it with your teacher. "
                            "Capital letters matter.")
        return
    if outcome == "already":
        with message.container():
            notice("success", f"You’ve already joined {subject['name']}.")
        return

    with st.spinner("Joining…"):
        ok = join(subject["subject_id"])
    if ok:
        st.toast(f"You joined {subject['name']}.", icon=":material/check_circle:")
        time.sleep(1)
        st.rerun()
    with message.container():
        notice("error", "You couldn’t be added to the subject. Check your connection and try again.")


# ------------------------------------------------------------- join by link
@st.dialog("Join a subject", on_dismiss=_clear_join_link)
def join_link_dialog(join_code: str, lookup: Lookup, join: Save):
    outcome, subject = lookup(join_code)

    if outcome == "not_found":
        notice("error", f"The link’s join code, {join_code}, doesn’t match any subject. "
                        "Ask your teacher for a new link or the code.")
        if st.button("Close", key="join_link_close", width="stretch"):
            _clear_join_link()
            st.rerun()
        return

    if outcome == "already":
        notice("success", f"You’ve already joined {subject['name']}.")
        if st.button("OK", key="join_link_ok", type="primary", width="stretch"):
            _clear_join_link()
            st.rerun()
        return

    render(f'<p class="sc-share-subject">Join {esc(subject["name"])}?</p>'
           f'<p class="sc-muted">Join code <span class="sc-code">{esc(subject["subject_code"])}</span>. '
           'Your teacher will then be able to mark your attendance in this subject.</p>')
    message = st.empty()
    with st.container(horizontal=True, horizontal_alignment="right"):
        not_now = st.button("Not now", key="join_link_no")
        yes = st.button("Join subject", type="primary", key="join_link_yes")

    if not_now:
        _clear_join_link()
        st.rerun()
    if yes:
        with st.spinner("Joining…"):
            ok = join(subject["subject_id"])
        if ok:
            _clear_join_link()
            st.toast(f"You joined {subject['name']}.", icon=":material/check_circle:")
            time.sleep(1)
            st.rerun()
        with message.container():
            notice("error", "You couldn’t be added to the subject. Check your connection and try again.")


# ---------------------------------------------------------------- leave
@st.dialog("Leave this subject?")
def leave_dialog(subject: dict, leave: Save):
    render(f'<p class="sc-share-subject">{esc(subject["name"])} '
           f'<span class="sc-muted">· {esc(subject["section"])}</span></p>'
           '<p class="sc-muted">Your teacher won’t be able to mark your attendance in this subject. '
           'You can join again later with the join code.</p>')
    message = st.empty()
    with st.container(horizontal=True, horizontal_alignment="right"):
        cancel = st.button("Cancel", key="leave_cancel")
        confirm = st.button("Leave subject", type="primary", key="leave_confirm")
    if cancel:
        st.rerun()
    if confirm:
        with st.spinner("Leaving…"):
            ok = leave(subject["subject_id"])
        if ok:
            st.toast(f"You left {subject['name']}.", icon=":material/check_circle:")
            time.sleep(1)
            st.rerun()
        with message.container():
            notice("error", "You couldn’t leave the subject. Check your connection and try again.")


# ----------------------------------------------------------------- page
def _subject_panel(sub: dict, leave: Save):
    with st.container(border=True, key=f"sc_subject_{sub['subject_id']}"):
        if sub["total"]:
            word = "class" if sub["total"] == 1 else "classes"
            stat = (f'Present in <strong>{sub["attended"]} of {sub["total"]}</strong> {word}'
                    f' <span class="sc-muted">({_percent(sub["attended"], sub["total"])}%)</span>')
        else:
            stat = '<span class="sc-muted">No attendance taken yet</span>'
        render(
            '<div class="sc-subject">'
            f'<p class="sc-subject__name">{esc(sub["name"])} '
            f'<span class="sc-muted">· {esc(sub["section"])}</span></p>'
            f'<p class="sc-subject__meta">Join code <span class="sc-code">{esc(sub["subject_code"])}</span></p>'
            f'<p class="sc-subject__stat">{stat}</p>'
            '</div>'
        )
        if sub["history"]:
            shown = min(RECENT, len(sub["history"]))
            with st.expander("Last class" if shown == 1 else f"Last {shown} classes"):
                rows = [[esc(_date(ts)), badge(present)] for ts, present in sub["history"][:RECENT]]
                render(register_table(["Class", "Status"], rows))
        if st.button("Leave subject", type="tertiary", key=f"unenroll_{sub['subject_id']}"):
            leave_dialog(sub, leave)


def student_dashboard_view(student_name: str, subjects: list[dict], load_error: bool,
                           lookup: Lookup, join: Save, leave: Save, on_sign_out: Callable[[], None]):
    teacher_header(student_name, on_sign_out, key="student_sign_out")

    with st.container(horizontal=True, vertical_alignment="bottom", horizontal_alignment="distribute"):
        with st.container(width="content", gap=None):
            page_intro("Your subjects", "Your attendance in each subject you’ve joined.")
        if st.button("Join a subject", type="primary", icon=":material/add:", key="student_join"):
            join_dialog(lookup, join)

    if load_error:
        state_box("Your subjects couldn’t be loaded", "Check your connection, then reload the page.")
        footer()
        return

    if not subjects:
        state_box("You haven’t joined any subjects yet",
                  "Ask your teacher for the join code, or scan their QR code. "
                  "Then choose Join a subject.")
        footer()
        return

    attended = sum(s["attended"] for s in subjects)
    total = sum(s["total"] for s in subjects)
    if total:
        render(f'<p class="sc-summary"><strong>Present in {attended} of {total} '
               f'class{"" if total == 1 else "es"}</strong>'
               f' <span class="sc-muted">· {_percent(attended, total)}% across all subjects</span></p>')

    for sub in sorted(subjects, key=lambda s: str(s["name"]).lower()):
        _subject_panel(sub, leave)

    footer()
