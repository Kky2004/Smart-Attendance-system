"""Records tab: every class the teacher has taken attendance for.

UI only. teacher_screen.summarise_attendance() loads and groups the rows and
passes them in, so ui_preview.py can show this with fakes. Subject names and
codes are user-entered text: escape them with esc().

Each session: {"ts_group": ISO time, "subject", "subject_code", "present", "total"}
"""
import csv
import io
from datetime import datetime

import streamlit as st

from src.screens.teacher_attendance_views import go_to_tab
from src.ui.elements import esc, page_intro, register_table, render, state_box

ALL = "All subjects"


def _when(ts: str | None) -> str:
    if not ts:
        return "Time not recorded"
    try:
        t = datetime.fromisoformat(ts)
    except ValueError:
        return ts
    return f"{t.day} {t:%b %Y}, {t:%I:%M %p}".replace(", 0", ", ")


def _percent(present: int, total: int) -> int:
    return round(100 * present / total) if total else 0


def _cell(value) -> str:
    """Stop spreadsheet apps running a subject name like "=HYPERLINK(...)" as a formula."""
    text = "" if value is None else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def _csv(sessions: list[dict]) -> bytes:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["Taken", "Subject", "Join code", "Present", "Absent", "Students"])
    for s in sessions:
        writer.writerow([s["ts_group"] or "", _cell(s["subject"]), _cell(s["subject_code"]),
                         s["present"], s["total"] - s["present"], s["total"]])
    return out.getvalue().encode("utf-8-sig")  # BOM so Excel reads names correctly


def records_view(sessions: list[dict]):
    page_intro("Records", "Every class you’ve taken attendance for, newest first.")

    if not sessions:
        state_box("No attendance taken yet",
                  "When you save attendance for a class, it appears here with how many students were present.")
        st.button("Take attendance", type="primary", key="records_go_attendance",
                  on_click=go_to_tab, args=("take_attendance",))
        return

    subject_labels = sorted({f"{s['subject']} · {s['subject_code']}" for s in sessions}, key=str.lower)
    with st.container(horizontal=True, vertical_alignment="bottom", gap="small"):
        choice = st.selectbox("Subject", [ALL] + subject_labels, key="records_subject", width=320)
        shown = [s for s in sessions
                 if choice == ALL or f"{s['subject']} · {s['subject_code']}" == choice]
        st.download_button(
            "Download as CSV", data=_csv(shown), mime="text/csv", icon=":material/download:",
            file_name="snapclass-attendance.csv", key="records_csv",
        )

    present = sum(s["present"] for s in shown)
    total = sum(s["total"] for s in shown)
    classes = len(shown)
    render(f'<p class="sc-summary"><strong>{classes} class{"" if classes == 1 else "es"} taken</strong>'
           f' <span class="sc-muted">· {_percent(present, total)}% present on average</span></p>')

    rows = []
    for s in shown:
        absent = s["total"] - s["present"]
        rows.append([
            esc(_when(s["ts_group"])),
            f'{esc(s["subject"])} <span class="sc-muted">· {esc(s["subject_code"])}</span>',
            f'<strong>{s["present"]}</strong> of {s["total"]}'
            f' <span class="sc-muted">({_percent(s["present"], s["total"])}%)</span>',
            str(absent),
        ])
    render(register_table(["Taken", "Subject", "Present", "Absent"], rows))
