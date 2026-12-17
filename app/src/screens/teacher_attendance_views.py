"""Teacher dashboard header and tabs, and the Take attendance tab with its dialogs.

UI only. Face and voice matching and saving live in teacher_screen.py
(detect_from_photos, detect_from_voice, save_attendance) and are passed in,
so this module never imports the database or the pipelines and ui_preview.py
can show it with fakes.

Each detect function returns (rows, logs, error):
  rows:  [{"name", "student_id", "found_in", "is_present"}] for the review table
  logs:  the attendance rows that save(logs) writes, untouched by this module
  error: None, "no_students" or "no_voice_profiles"
"""
from typing import Callable

import streamlit as st
from PIL import Image

from src.ui.elements import badge, brand_html, esc, notice, page_intro, register_table, render, state_box

Detect = Callable[..., tuple[list[dict], list[dict], str | None]]
Save = Callable[[list[dict]], bool]

TABS = {
    "take_attendance": "Take attendance",
    "manage_subjects": "Subjects",
    "attendance_records": "Records",
}

_NO_STUDENTS = ("No students have joined {subject} yet. Share its join code from the "
                "Subjects tab, then take attendance once they’ve joined.")
_NO_VOICES = ("None of the students in {subject} have added a voice sample, so they can’t be "
              "found by voice. Take attendance with photos instead.")


# ------------------------------------------------------------ header and tabs
def teacher_header(teacher_name: str, on_sign_out: Callable[[], None], key: str = "teacher_sign_out"):
    """Top bar: brand, the signed-in person's name and Sign out. Also used for students."""
    with st.container(horizontal=True, vertical_alignment="center",
                      horizontal_alignment="distribute", key="sc_topbar"):
        render(brand_html(), width="content")
        with st.container(horizontal=True, vertical_alignment="center", width="content", gap="small"):
            render(f'<p class="sc-muted">{esc(teacher_name)}</p>', width="content")
            if st.button("Sign out", type="tertiary", key=key):
                on_sign_out()
                st.rerun()


def go_to_tab(tab: str):
    """Use as an on_click callback: it runs before the tab control is drawn."""
    st.session_state.current_teacher_tab = tab
    st.session_state["_teacher_tab_control"] = tab


def teacher_tabs() -> str:
    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = "take_attendance"
    if "_teacher_tab_control" not in st.session_state:
        st.session_state["_teacher_tab_control"] = st.session_state.current_teacher_tab

    choice = st.segmented_control(
        "Section", options=list(TABS), format_func=TABS.get,
        key="_teacher_tab_control", label_visibility="collapsed",
    )
    # Clicking the selected tab again deselects it; keep showing that tab.
    if choice:
        st.session_state.current_teacher_tab = choice
    return st.session_state.current_teacher_tab


# ------------------------------------------------------------------- review
def _clear_attendance():
    st.session_state.attendance_images = []
    st.session_state.voice_attendance_results = None


def _review_register(subject_label: str, rows: list[dict], logs: list[dict], save: Save, key: str):
    present = sum(1 for r in rows if r["is_present"])
    render(f'<p class="sc-summary"><strong>{present} of {len(rows)} present</strong>'
           f' <span class="sc-muted">· {esc(subject_label)}</span></p>')

    table_rows = [
        [esc(r["name"]), badge(r["is_present"]), esc(r["found_in"] or "—")]
        for r in rows
    ]
    render(register_table(["Name", "Status", "Found in"], table_rows))
    render('<p class="sc-muted">Nothing is saved until you choose Save attendance. '
           'If a student is marked wrongly, discard this and try again with a clearer photo or recording.</p>')

    message = st.empty()
    with st.container(horizontal=True, horizontal_alignment="right"):
        discard = st.button("Discard", key=f"{key}_discard")
        save_clicked = st.button("Save attendance", type="primary", key=f"{key}_save",
                                 icon=":material/check:")

    if discard:
        _clear_attendance()
        st.rerun()
    if save_clicked:
        with st.spinner("Saving attendance…"):
            ok = save(logs)
        if ok:
            _clear_attendance()
            st.toast(f"Attendance saved: {present} of {len(rows)} present.", icon=":material/check_circle:")
            st.rerun()
        with message.container():
            notice("error", "The attendance couldn’t be saved. Check your connection, then choose Save attendance again.")


@st.dialog("Check the register", width="large")
def review_dialog(subject_label: str, rows: list[dict], logs: list[dict], save: Save):
    _review_register(subject_label, rows, logs, save, key="photo_review")


# --------------------------------------------------------------- add photos
@st.dialog("Add photos of the class")
def add_photos_dialog():
    render('<p class="sc-muted">Every face should be visible and not too small. '
           'If the class doesn’t fit in one photo, add a few.</p>')
    source = st.segmented_control("Photo source", ["Camera", "Upload"], default="Camera",
                                  key="photo_source", label_visibility="collapsed")
    message = st.empty()
    new_images = []

    if source == "Upload":
        files = st.file_uploader("Photos (JPG or PNG)", type=["jpg", "jpeg", "png"],
                                 accept_multiple_files=True, key="dialog_upload")
        count = len(files or [])
        if st.button(f"Add {count} photo{'s' if count != 1 else ''}" if count else "Add photos",
                     type="primary", width="stretch", disabled=not count, key="dialog_upload_add"):
            new_images = files
    else:
        photo = st.camera_input("Photo of the class", key="dialog_cam")
        if st.button("Add this photo", type="primary", width="stretch", disabled=photo is None,
                     key="dialog_cam_add"):
            new_images = [photo]

    if new_images:
        try:
            opened = []
            for f in new_images:
                img = Image.open(f)
                img.load()
                opened.append(img)
        except Exception:
            with message.container():
                notice("error", "One of the files couldn’t be opened as a photo. Choose JPG or PNG files.")
            return
        st.session_state.attendance_images.extend(opened)
        st.toast(f"{len(opened)} photo{'s' if len(opened) != 1 else ''} added.", icon=":material/check_circle:")
        st.rerun()


# -------------------------------------------------------------------- voice
@st.dialog("Take attendance by voice", width="large")
def voice_dialog(subject_id, subject_label: str, detect_voice: Detect, save: Save):
    render('<p class="sc-muted">Start recording, then ask each student to say a short sentence, '
           'such as “I am present.” Stop when everyone has spoken. Only students who added a '
           'voice sample when they signed up can be found.</p>')

    audio = st.audio_input("Class recording", key="voice_attendance_audio")
    message = st.empty()

    if st.button("Find voices", type="primary", width="stretch", disabled=audio is None,
                 key="voice_find"):
        if audio is None:
            with message.container():
                notice("error", "Record the class first.")
            return
        with st.spinner("Matching voices to students. This can take a minute…"):
            rows, logs, error = detect_voice(audio.read(), subject_id)
        if error:
            st.session_state.voice_attendance_results = None
            text = _NO_STUDENTS if error == "no_students" else _NO_VOICES
            with message.container():
                notice("error", text.format(subject=subject_label))
            return
        st.session_state.voice_attendance_results = (subject_id, rows, logs)

    results = st.session_state.get("voice_attendance_results")
    if results and results[0] == subject_id:
        st.divider()
        _, rows, logs = results
        _review_register(subject_label, rows, logs, save, key="voice_review")


# ------------------------------------------------------- take attendance tab
def _remove_photo(idx: int):
    images = st.session_state.attendance_images
    if 0 <= idx < len(images):
        images.pop(idx)


def take_attendance_view(subjects: list[dict], detect_photos: Detect, detect_voice: Detect, save: Save):
    if "attendance_images" not in st.session_state:
        st.session_state.attendance_images = []

    page_intro("Take attendance",
               "Choose the subject, add photos of the class, then check the register before you save it.")

    if not subjects:
        state_box("You don’t have any subjects yet",
                  "Create a subject and share its join code with your students. "
                  "Once they’ve joined, you can take attendance here.")
        st.button("Create a subject", type="primary", key="attendance_go_subjects",
                  on_click=go_to_tab, args=("manage_subjects",))
        return

    labels = {s["subject_id"]: f"{s['name']} · {s['subject_code']}" for s in subjects}
    subject_id = st.selectbox("Subject", options=list(labels), format_func=labels.get,
                              key="attendance_subject")
    subject_label = labels[subject_id]

    images = st.session_state.attendance_images
    st.subheader("Photos of the class")

    if not images:
        state_box("No photos added yet",
                  "Take photos with your camera or upload them. Every student’s face should be visible.")
    else:
        with st.container(horizontal=True, gap="small", key="sc_photos"):
            for idx, img in enumerate(images):
                with st.container(width=148, gap=None):
                    st.image(img, caption=f"Photo {idx + 1}", width="stretch")
                    st.button("Remove", type="tertiary", key=f"remove_photo_{idx}",
                              on_click=_remove_photo, args=(idx,),
                              help=f"Remove photo {idx + 1}")

    with st.container(horizontal=True, gap="small"):
        if st.button("Add photos", icon=":material/add_a_photo:", key="attendance_add_photos"):
            add_photos_dialog()
        if images and st.button("Remove all photos", type="tertiary", key="attendance_clear_photos"):
            st.session_state.attendance_images = []
            st.rerun()

    st.space("small")
    count = len(images)
    if st.button("Mark attendance from photos", type="primary", disabled=not images,
                 key="attendance_run", icon=":material/fact_check:"):
        with st.spinner(f"Looking for faces in {count} photo{'s' if count != 1 else ''}. "
                        "This can take a minute…"):
            rows, logs, error = detect_photos(images, subject_id)
        if error:
            notice("error", _NO_STUDENTS.format(subject=subject_label))
        else:
            review_dialog(subject_label, rows, logs, save)

    st.space("medium")
    st.subheader("Or take it by voice")
    render('<p class="sc-muted">Record the class answering the roll. '
           'This works for students who added a voice sample.</p>')
    if st.button("Take attendance by voice", icon=":material/mic:", key="attendance_voice"):
        voice_dialog(subject_id, subject_label, detect_voice, save)
