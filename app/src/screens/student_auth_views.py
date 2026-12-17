"""Student sign-in by camera, and creating a new profile.

UI only. Face matching, voice embedding and saving live in student_screen.py
(identify_student, register_student) and are passed in, so this module never
imports the database or the pipelines and ui_preview.py can show it with fakes.
"""
import time
from typing import Callable

import numpy as np
import streamlit as st
from PIL import Image

from src.components.header import header_home
from src.ui.base_layout import apply_styles
from src.ui.elements import footer, notice, page_intro, render

# identify(img) -> (outcome, student): outcome is "matched", "unknown",
# "no_face", "many_faces" or "missing_record".
Identify = Callable[[np.ndarray], tuple[str, dict | None]]
# register(name, img, audio_bytes | None) -> (student | None, error | None):
# error is "no_face" or "save_failed".
Register = Callable[[str, np.ndarray, bytes | None], tuple[dict | None, str | None]]
SignedIn = Callable[[dict], None]

_RETAKE = {
    "no_face": "No face found in the photo. Move closer, face the camera and take it again.",
    "many_faces": "More than one face is in the photo. Make sure only you are in the frame, then take it again.",
    "missing_record": "Your face matched a profile that couldn’t be loaded. Take the photo again, "
                      "or ask your teacher for help if this keeps happening.",
}


def _back_to_roles():
    if st.button("Back", type="tertiary", icon=":material/arrow_back:", key="student_back"):
        st.query_params.pop("join-code", None)  # otherwise app.py sends a join link straight back here
        st.session_state["login_type"] = None
        st.rerun()


def _new_profile_form(photo, register: Register, on_signed_in: SignedIn):
    st.subheader("New here? Create your profile")
    render('<p class="sc-muted">We didn’t find a profile for this face. If this is your first time, '
           'add your name below. If you already have a profile, take the photo again in better light.</p>')

    with st.form("student_new_profile", border=False):
        name = st.text_input("Your name", key="student_new_name",
                             placeholder="Hamza Rizvi", autocomplete="name")
        audio = None
        try:
            audio = st.audio_input(
                "Voice sample (optional)", key="student_new_voice",
                help="Say a short sentence, such as “I am present, my name is Hamza.” "
                     "Your teacher can then mark you present by voice.",
            )
        except Exception:
            notice("error", "The microphone couldn’t be opened. You can create your profile without a voice sample.")
        message = st.empty()
        submitted = st.form_submit_button("Create profile", type="primary", width="stretch")

    if not submitted:
        return
    if not name or not name.strip():
        with message.container():
            notice("error", "Type your name to create your profile.")
        return

    with st.spinner("Creating your profile. This can take a few seconds…"):
        img = np.array(Image.open(photo))
        student, error = register(name, img, audio.read() if audio else None)

    if student:
        on_signed_in(student)
        st.toast("Profile created.", icon=":material/check_circle:")
        time.sleep(1)
        st.rerun()
    with message.container():
        if error == "no_face":
            notice("error", "We couldn’t read your face from this photo. Take the photo again, then create your profile.")
        else:
            notice("error", "Your profile couldn’t be saved. Check your connection and try again.")


def student_sign_in_view(identify: Identify, register: Register, on_signed_in: SignedIn,
                         camera=st.camera_input, join_code: str | None = None):
    apply_styles()
    header_home()
    _back_to_roles()
    page_intro("Sign in as a student",
               "Take a photo of your face. SnapClass matches it to your profile.")
    render('<p class="sc-muted">Only you in the frame, facing the camera, in good light.</p>')
    if join_code:
        notice("success", f"Sign in first. Then you can join the subject with the code {join_code}.")

    photo = camera("Your photo", key="student_photo")

    if photo:
        with st.spinner("Checking your photo…"):
            img = np.array(Image.open(photo))
            outcome, student = identify(img)

        if outcome == "matched":
            on_signed_in(student)
            st.toast("Signed in.", icon=":material/check_circle:")
            time.sleep(1)
            st.rerun()
        elif outcome == "unknown":
            st.space("small")
            _new_profile_form(photo, register, on_signed_in)
        else:
            notice("error", _RETAKE[outcome])

    footer()
