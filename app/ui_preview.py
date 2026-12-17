"""SnapClass UI preview: every screen and state, with fake data.

Run from the app/ folder so the theme in .streamlit/config.toml is used:

    cd app
    streamlit run ui_preview.py

It needs no secrets and never touches the database: any import of
src.database.* raises an error straight away.
"""
import importlib.abc
import sys


class _BlockDatabase(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname == "src.database" or fullname.startswith("src.database."):
            raise ImportError(
                f"ui_preview must not import {fullname}. "
                "Render the screen from fake data instead."
            )
        return None


sys.meta_path.insert(0, _BlockDatabase())

import streamlit as st  # noqa: E402

from src.screens.home_screen import home_screen  # noqa: E402
from src.screens.teacher_auth_views import (  # noqa: E402
    teacher_register_view, teacher_sign_in_view,
)
from src.screens.student_auth_views import student_sign_in_view  # noqa: E402
from src.screens.teacher_subjects_views import subjects_view  # noqa: E402
from src.screens.teacher_records_views import records_view  # noqa: E402
from src.screens.student_dashboard_views import join_link_dialog, student_dashboard_view  # noqa: E402
from src.screens.teacher_attendance_views import (  # noqa: E402
    take_attendance_view, teacher_header, teacher_tabs,
)
from src.ui.base_layout import apply_styles  # noqa: E402
from src.ui.elements import (  # noqa: E402
    badge, esc, footer, page_intro, register_table, render, state_box,
)

# ---------------------------------------------------------------- fake data
FAKE_REGISTER = [
    ("Aarav Mehta", "Photo 1, 2", True),
    ("Bela Fernandes", "Photo 1", True),
    ("Chen Wei", "", False),
    ("Dana Okafor", "Photo 2", True),
    # Escaping check: must show as literal text, not bold or a broken tag.
    ("<b>Zoë</b> O'Neil & \"Sam\"", "Photo 3", True),
]


# Fake teacher account for the preview only. Not a real credential.
FAKE_TEACHER_USERNAME = "ananyaroy"
FAKE_TEACHER_PASSWORD = "preview"


def _fake_accounts():
    # Accounts "created" in this preview session. Kept in memory only.
    return st.session_state.setdefault("_preview_accounts", {FAKE_TEACHER_USERNAME: FAKE_TEACHER_PASSWORD})


def fake_sign_in(username, password):
    import time
    time.sleep(0.8)  # long enough to see the loading state
    return _fake_accounts().get(username) == password


def fake_register(username, name, password, password_confirm):
    # Mirrors register_teacher() in teacher_screen.py: same checks, same order.
    # Saves only to this browser session, never to Supabase.
    import time
    time.sleep(0.8)
    if not username or not name or not password:
        return False, "Fill in your name, a username and a password."
    if username in _fake_accounts():
        return False, "That username is taken. Try another one."
    if password != password_confirm:
        return False, "The two passwords don’t match."
    _fake_accounts()[username] = password
    return True, "Account created."


def preview_teacher_auth():
    # teacher_screen() switches between these on teacher_login_type.
    if st.session_state.get("teacher_login_type") == "register":
        teacher_register_view(fake_register)
    else:
        teacher_sign_in_view(fake_sign_in)


# ------------------------------------------------------- student sign-in fakes
CAMERA_RESULTS = {
    "Recognised": "matched",
    "Not recognised (new student)": "unknown",
    "No face in photo": "no_face",
    "Two faces in photo": "many_faces",
    "Matched, but record missing": "missing_record",
}
PROFILE_RESULTS = {
    "Profile is created": None,
    "Face can't be read": "no_face",
    "Saving fails": "save_failed",
}


def fake_camera(label, key=None):
    """Stands in for st.camera_input: returns a blank sample photo when asked."""
    if not st.session_state.get("_preview_photo_taken"):
        return st.camera_input(label, key=key)
    import io
    from PIL import Image as _Image
    buf = io.BytesIO()
    _Image.new("RGB", (64, 48), (220, 225, 218)).save(buf, format="PNG")
    buf.seek(0)
    st.caption("Preview: pretending a photo was taken.")
    return buf


def fake_identify(img):
    import time
    time.sleep(0.8)
    outcome = CAMERA_RESULTS[st.session_state.get("_preview_camera_result", "Recognised")]
    return outcome, ({"student_id": 1, "name": "Bela Fernandes"} if outcome == "matched" else None)


def fake_register_student(name, img, audio_bytes):
    import time
    time.sleep(1.2)
    error = PROFILE_RESULTS[st.session_state.get("_preview_profile_result", "Profile is created")]
    return (None, error) if error else ({"student_id": 99, "name": name}, None)


def preview_student_sign_in():
    signed_in = st.session_state.get("_preview_student")
    if signed_in:
        # In the real app a successful sign-in opens the student dashboard here.
        apply_styles()
        state_box(f"Signed in as {signed_in['name']}",
                  "In the real app the student dashboard opens here.")
        def reset():
            st.session_state.pop("_preview_student", None)
            st.session_state["_preview_photo_taken"] = False

        st.button("Start over", key="preview_student_reset", on_click=reset)
        return

    def remember(student):
        st.session_state["_preview_student"] = student

    student_sign_in_view(fake_identify, fake_register_student,
                         on_signed_in=remember, camera=fake_camera)


# ------------------------------------------------------ take attendance fakes
FAKE_SUBJECTS = [
    {"subject_id": 1, "name": "Physics", "subject_code": "PHY11B", "section": "11-B",
     "total_students": 32, "total_classes": 14},
    # Escaping check for subject names.
    {"subject_id": 2, "name": "Chemistry <lab> & theory", "subject_code": "CHM11B", "section": "11-B",
     "total_students": 1, "total_classes": 0},
]
CLASS_RESULTS = {
    "Students found": None,
    "No students in subject": "no_students",
    "No voice samples": "no_voice_profiles",
}


def _fake_rows(voice=False):
    rows = [
        {"name": name, "student_id": i, "is_present": present,
         "found_in": ("Voice" if voice else found) if present else ""}
        for i, (name, found, present) in enumerate(FAKE_REGISTER, start=1)
    ]
    return rows, [{"student_id": r["student_id"], "is_present": r["is_present"]} for r in rows]


def _class_error(voice):
    error = CLASS_RESULTS[st.session_state.get("_preview_class_result", "Students found")]
    if error == "no_voice_profiles" and not voice:
        return None  # photos don't need voice samples
    return error


def fake_detect_photos(images, subject_id):
    import time
    time.sleep(1.5)
    error = _class_error(voice=False)
    return ([], [], error) if error else (*_fake_rows(), None)


def fake_detect_voice(audio_bytes, subject_id):
    import time
    time.sleep(1.5)
    error = _class_error(voice=True)
    return ([], [], error) if error else (*_fake_rows(voice=True), None)


def fake_save(logs):
    import time
    time.sleep(0.8)
    return st.session_state.get("_preview_save_result", "Works") == "Works"


def add_sample_photos():
    from PIL import Image as _Image, ImageDraw
    images = st.session_state.setdefault("attendance_images", [])
    for shade in [(203, 216, 199), (222, 214, 196), (196, 209, 218)]:
        img = _Image.new("RGB", (640, 480), shade)
        ImageDraw.Draw(img).rectangle([40, 300, 600, 440], fill=(170, 182, 166))
        images.append(img)


def _preview_subject_list():
    subjects = st.session_state.setdefault("_preview_subject_list", [dict(s) for s in FAKE_SUBJECTS])
    no_subjects = st.session_state.get("_preview_subjects", "Two subjects") == "None yet"
    return [] if no_subjects else subjects


def fake_create_subject(code, name, section):
    import time
    time.sleep(0.8)
    if st.session_state.get("_preview_save_result", "Works") != "Works":
        return False
    subjects = st.session_state.setdefault("_preview_subject_list", [dict(s) for s in FAKE_SUBJECTS])
    subjects.append({"subject_id": 100 + len(subjects), "name": name, "subject_code": code,
                     "section": section, "total_students": 0, "total_classes": 0})
    return True


FAKE_SESSIONS = [
    {"ts_group": "2026-12-16T09:05:12", "subject": "Physics", "subject_code": "PHY11B", "present": 29, "total": 32},
    {"ts_group": "2026-12-15T11:40:03", "subject": "Chemistry <lab> & theory", "subject_code": "CHM11B",
     "present": 1, "total": 1},
    {"ts_group": "2026-12-14T09:02:48", "subject": "Physics", "subject_code": "PHY11B", "present": 31, "total": 32},
    {"ts_group": "2026-12-12T14:15:30", "subject": "=Formula test", "subject_code": "FX1", "present": 0, "total": 3},
    {"ts_group": None, "subject": "Physics", "subject_code": "PHY11B", "present": 24, "total": 32},
]


def preview_teacher_dashboard():
    apply_styles()
    teacher_header("Ananya Roy", on_sign_out=lambda: st.toast("In the real app this signs you out."))
    tab = teacher_tabs()
    if tab == "take_attendance":
        take_attendance_view(_preview_subject_list(), fake_detect_photos, fake_detect_voice, fake_save)
    elif tab == "manage_subjects":
        subjects_view(_preview_subject_list(), fake_create_subject)
    else:
        no_records = st.session_state.get("_preview_records", "Five classes") == "None yet"
        records_view([] if no_records else FAKE_SESSIONS)
    footer()


# ------------------------------------------------------ student dashboard fakes
FAKE_STUDENT_SUBJECTS = [
    {"subject_id": 1, "name": "Physics", "subject_code": "PHY11B", "section": "11-B", "attended": 12, "total": 14,
     "history": [("2026-12-16T09:05:12", True), ("2026-12-14T09:02:48", True), ("2026-12-12T09:01:10", False),
                 ("2026-12-10T09:04:00", True), ("2026-12-08T09:00:31", True), ("2026-12-06T09:03:22", True)]},
    {"subject_id": 2, "name": "Chemistry <lab> & theory", "subject_code": "CHM11B", "section": "11-B",
     "attended": 1, "total": 1, "history": [("2026-12-15T11:40:03", True)]},
    {"subject_id": 3, "name": "History", "subject_code": "HIS11B", "section": "11-B", "attended": 0, "total": 0,
     "history": []},
]
JOIN_RESULTS = {"Joins": "ok", "Code not found": "not_found", "Already joined": "already", "Saving fails": "fail"}


def _join_result():
    return JOIN_RESULTS[st.session_state.get("_preview_join_result", "Joins")]


def fake_lookup(code):
    import time
    time.sleep(0.6)
    result = _join_result()
    if result == "not_found":
        return "not_found", None
    subject = {"subject_id": 50, "name": "Biology <b>12</b>", "subject_code": code}
    return ("already" if result == "already" else "ok"), subject


def fake_join(subject_id):
    import time
    time.sleep(0.6)
    return _join_result() != "fail"


def fake_leave(subject_id):
    import time
    time.sleep(0.6)
    return _join_result() != "fail"


def open_fake_join_link():
    st.query_params["join-code"] = "BIO12A"


def preview_student_dashboard():
    apply_styles()
    state = st.session_state.get("_preview_student_subjects", "Three subjects")
    subjects = [] if state != "Three subjects" else FAKE_STUDENT_SUBJECTS
    student_dashboard_view("Bela Fernandes", subjects, state == "Load error",
                           fake_lookup, fake_join, fake_leave,
                           on_sign_out=lambda: st.toast("In the real app this signs you out."))
    if st.query_params.get("join-code"):
        join_link_dialog(st.query_params["join-code"], fake_lookup, fake_join)


def preview_elements():
    apply_styles()
    page_intro("Shared elements", "Badges, the register table and states used on every screen.")

    st.subheader("Status badges")
    render(f"{badge(True)} &nbsp; {badge(False)}")

    st.subheader("Register table")
    rows = [
        [esc(name), esc(found or "—"), badge(present)]
        for name, found, present in FAKE_REGISTER
    ]
    render(register_table(["Name", "Found in", "Status"], rows))
    st.caption("The last row's name contains HTML on purpose. It should appear as plain text.")

    st.subheader("Empty state")
    state_box("No subjects yet", "Create a subject to start taking attendance.")

    st.subheader("Buttons")
    c1, c2 = st.columns(2)
    c1.button("Take attendance", type="primary", width="stretch", key="pv_primary")
    c2.button("Clear photos", width="stretch", key="pv_secondary")

    st.subheader("Inputs")
    st.text_input("Username", placeholder="ananyaroy", key="pv_input")
    st.selectbox("Subject", ["Physics 11-B · PHY11", "Chemistry 11-B · CHM11"], key="pv_select")

    st.subheader("Loading")
    if st.button("Show loading state", key="pv_loading"):
        with st.spinner("Matching faces in 3 photos…"):
            import time
            time.sleep(2)
    footer()


SCREENS = {
    "Role choice": home_screen,
    "Teacher sign in": preview_teacher_auth,
    "Student sign in": preview_student_sign_in,
    "Teacher dashboard": preview_teacher_dashboard,
    "Student dashboard": preview_student_dashboard,
    "Shared elements": preview_elements,
}

# ----------------------------------------------------------- screenshot mode
# ?shot=teacher-review or ?shot=student-dashboard renders one screen with clean
# example data, no banner and no sidebar, for the landing page screenshots.
SHOT_CLASS = [  # same example pupils as the landing page register, plus a few more
    ("Aarav Mehta", "Photo 1", True), ("Bela Fernandes", "Photo 1, 2", True),
    ("Chen Wei", "", False), ("Dana Okafor", "Photo 2", True), ("Farah Khan", "Photo 1", True),
    ("Ishaan Rao", "Photo 2", True), ("Meera Iyer", "Photo 1, 2", True), ("Rohan Das", "", False),
]
SHOT_SUBJECTS = [{"subject_id": 1, "name": "Physics", "subject_code": "PHY11B", "section": "11-B",
                  "total_students": 8, "total_classes": 14}]


def shot_teacher_review():
    from src.screens.teacher_attendance_views import review_dialog
    teacher_header("Ananya Roy", on_sign_out=lambda: None)
    teacher_tabs()
    take_attendance_view(SHOT_SUBJECTS, fake_detect_photos, fake_detect_voice, fake_save)
    rows = [{"name": n, "student_id": i, "found_in": f, "is_present": p}
            for i, (n, f, p) in enumerate(SHOT_CLASS, start=1)]
    review_dialog("Physics · PHY11B", rows, [], fake_save)


def shot_student_dashboard():
    subjects = [
        {"subject_id": 1, "name": "Physics", "subject_code": "PHY11B", "section": "11-B",
         "attended": 12, "total": 14, "history": FAKE_STUDENT_SUBJECTS[0]["history"]},
        {"subject_id": 2, "name": "Chemistry", "subject_code": "CHM11B", "section": "11-B",
         "attended": 9, "total": 10, "history": [("2026-12-15T11:40:03", True)]},
        {"subject_id": 3, "name": "English", "subject_code": "ENG11B", "section": "11-B",
         "attended": 0, "total": 0, "history": []},
    ]
    student_dashboard_view("Bela Fernandes", subjects, False, fake_lookup, fake_join, fake_leave,
                           on_sign_out=lambda: None)


SHOTS = {"teacher-review": shot_teacher_review, "student-dashboard": shot_student_dashboard}
shot = st.query_params.get("shot")
if shot in SHOTS:
    st.set_page_config(page_title="SnapClass", page_icon=":material/fact_check:",
                       initial_sidebar_state="collapsed")
    apply_styles()
    st.html("<style>[data-testid='stSidebar'],[data-testid='stSidebarCollapsedControl']{display:none!important}</style>")
    SHOTS[shot]()
    st.stop()

st.set_page_config(page_title="SnapClass UI preview", page_icon=":material/fact_check:")
st.session_state["_sc_preview"] = True  # keeps the sidebar toggle visible on phones

with st.sidebar:
    st.markdown("**SnapClass UI preview**")
    st.caption("Fake data. No database.")
    choice = st.radio("Screen", list(SCREENS), key="preview_screen")
    if choice == "Teacher sign in":
        st.caption(f"Fake account: {FAKE_TEACHER_USERNAME} / {FAKE_TEACHER_PASSWORD}. "
                   "Accounts you create here also sign in, until you close the tab.")
    if choice == "Student sign in":
        st.toggle("Pretend a photo was taken", key="_preview_photo_taken")
        st.selectbox("Camera result", list(CAMERA_RESULTS), key="_preview_camera_result")
        st.selectbox("Create profile result", list(PROFILE_RESULTS), key="_preview_profile_result")
    if choice == "Teacher dashboard":
        st.selectbox("Subjects", ["Two subjects", "None yet"], key="_preview_subjects")
        st.selectbox("Saving", ["Works", "Fails"], key="_preview_save_result",
                     help="Saving attendance and creating a subject.")
        st.selectbox("Records", ["Five classes", "None yet"], key="_preview_records")
        st.caption("Take attendance")
        st.selectbox("Class result", list(CLASS_RESULTS), key="_preview_class_result")
        st.button("Add 3 sample photos", on_click=add_sample_photos)

if choice == "Student dashboard":
    with st.sidebar:
        st.selectbox("Subjects", ["Three subjects", "None yet", "Load error"], key="_preview_student_subjects")
        st.selectbox("Join and leave result", list(JOIN_RESULTS), key="_preview_join_result")
        st.button("Open a join link", on_click=open_fake_join_link,
                  help="Pretends the student opened a teacher's join link.")

render(
    '<div class="sc-preview-banner" role="note"><p><strong>Preview with fake data. Nothing is saved.</strong> '
    'Accounts made here exist only until you close this tab. '
    'To create real accounts, run the app with <code>streamlit run app.py</code>.</p></div>'
)
SCREENS[choice]()
