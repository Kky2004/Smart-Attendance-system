"""Teacher sign-in and account creation screens.

UI only. The functions that check passwords and create accounts live in
teacher_screen.py (login_teacher, register_teacher) and are passed in, so this
module never imports the database and ui_preview.py can show it with fakes.
"""
import time
from typing import Callable

import streamlit as st

from src.components.header import header_home
from src.ui.base_layout import apply_styles
from src.ui.elements import footer, notice, page_intro, render

SignIn = Callable[[str, str], bool]
Register = Callable[[str, str, str, str], tuple[bool, str]]


def _back_to_roles():
    if st.button("Back", type="tertiary", icon=":material/arrow_back:", key="teacher_back"):
        st.session_state["login_type"] = None
        st.rerun()


def _switch(text: str, button_label: str, key: str, target: str):
    """One line: a short question and the link-style button that answers it."""
    with st.container(horizontal=True, vertical_alignment="center", gap="small"):
        render(f'<p class="sc-switch">{text}</p>', width="content")
        if st.button(button_label, type="tertiary", key=key):
            st.session_state.teacher_login_type = target
            st.rerun()


def teacher_sign_in_view(sign_in: SignIn):
    apply_styles()
    header_home()
    _back_to_roles()
    page_intro("Sign in as a teacher",
               "Use the username and password you chose when you created your account.")

    if st.session_state.pop("teacher_just_registered", False):
        notice("success", "Account created. Sign in with your new username and password.")

    with st.form("teacher_sign_in", border=False):
        username = st.text_input("Username", key="teacher_login_username",
                                 placeholder="ananyaroy", autocomplete="username")
        password = st.text_input("Password", type="password", key="teacher_login_password",
                                 autocomplete="current-password")
        message = st.empty()
        submitted = st.form_submit_button("Sign in", type="primary", width="stretch")

    if submitted:
        if not username or not password:
            with message.container():
                notice("error", "Enter your username and password.")
        else:
            with st.spinner("Checking your details…"):
                ok = sign_in(username, password)
            if ok:
                st.toast("Signed in.", icon=":material/check_circle:")
                time.sleep(1)
                st.rerun()
            else:
                with message.container():
                    notice("error", "That username and password don’t match. Check both and try again.")

    st.space("small")
    _switch("No account yet?", "Create a teacher account", "teacher_to_register", "register")
    footer()


def teacher_register_view(register: Register):
    apply_styles()
    header_home()
    _back_to_roles()
    page_intro("Create a teacher account",
               "You’ll sign in with this username and password each time.")

    with st.form("teacher_register", border=False):
        name = st.text_input("Your name", key="teacher_reg_name",
                             placeholder="Ananya Roy", autocomplete="name")
        username = st.text_input("Username", key="teacher_reg_username",
                                 placeholder="ananyaroy", autocomplete="username",
                                 help="You’ll type this to sign in.")
        password = st.text_input("Password", type="password", key="teacher_reg_password",
                                 autocomplete="new-password")
        password_confirm = st.text_input("Type the password again", type="password",
                                         key="teacher_reg_password_confirm",
                                         autocomplete="new-password")
        message = st.empty()
        submitted = st.form_submit_button("Create account", type="primary", width="stretch")

    if submitted:
        with st.spinner("Creating your account…"):
            success, text = register(username, name, password, password_confirm)
        if success:
            st.session_state["teacher_just_registered"] = True
            st.session_state["teacher_login_username"] = username
            st.session_state.teacher_login_type = "login"
            st.rerun()
        else:
            with message.container():
                notice("error", text)

    st.space("small")
    _switch("Already have an account?", "Sign in instead", "teacher_to_login", "login")
    footer()
