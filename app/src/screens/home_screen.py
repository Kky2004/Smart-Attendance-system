import streamlit as st

from src.components.header import header_home
from src.components.footer import footer_home
from src.ui.base_layout import apply_styles
from src.ui.elements import page_intro, render, role_row


def _role_option(key, icon_name, title, text, button_label, login_type):
    with st.container(border=True):
        text_col, button_col = st.columns([3, 2], vertical_alignment="center", gap="medium")
        with text_col:
            render(role_row(icon_name, title, text))
        with button_col:
            if st.button(button_label, key=key, type="primary", width="stretch",
                         icon=":material/arrow_forward:", icon_position="right"):
                st.session_state["login_type"] = login_type
                st.rerun()


def home_screen():
    apply_styles()
    header_home()

    page_intro("Who’s signing in?", "Pick the one that fits. You can come back here from the next screen.")
    st.space("small")

    _role_option(
        key="role_teacher",
        icon_name="school",
        title="I teach a class",
        text="Sign in with your username and password to take attendance and see past registers.",
        button_label="Sign in as teacher",
        login_type="teacher",
    )
    _role_option(
        key="role_student",
        icon_name="person",
        title="I’m a student",
        text="Sign in by looking at your camera, then join your subjects with a class code.",
        button_label="Sign in as student",
        login_type="student",
    )

    footer_home()
