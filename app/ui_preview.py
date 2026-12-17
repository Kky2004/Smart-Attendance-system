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
    "Shared elements": preview_elements,
}

st.set_page_config(page_title="SnapClass UI preview", page_icon=":material/fact_check:")
st.session_state["_sc_preview"] = True  # keeps the sidebar toggle visible on phones

with st.sidebar:
    st.markdown("**SnapClass UI preview**")
    st.caption("Fake data. No database.")
    choice = st.radio("Screen", list(SCREENS), key="preview_screen")
    if choice == "Teacher sign in":
        st.caption(f"Fake account: {FAKE_TEACHER_USERNAME} / {FAKE_TEACHER_PASSWORD}. "
                   "Accounts you create here also sign in, until you close the tab.")

render(
    '<div class="sc-preview-banner" role="note"><p><strong>Preview with fake data. Nothing is saved.</strong> '
    'Accounts made here exist only until you close this tab. '
    'To create real accounts, run the app with <code>streamlit run app.py</code>.</p></div>'
)
SCREENS[choice]()
