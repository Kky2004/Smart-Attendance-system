"""All of SnapClass's app CSS lives here.

Theme colours and fonts are set in app/.streamlit/config.toml; this file adds
the pieces Streamlit's theme can't express (badges, register tables, empty
states, focus rings) and quietens a few defaults. Tokens match
landing/static/css/style.css.
"""
import streamlit as st

from src.ui.icons import ICON_PATHS, MARK_SVG, icon_data_uri, svg_data_uri

COLORS = {
    "bg": "#F3F6F1",
    "surface": "#FFFFFF",
    "text": "#1E2A22",
    "muted": "#4B5A4F",
    "border": "#D5DED2",
    "primary": "#2F5D45",
    "primary_hover": "#244A37",
    "present_fg": "#1E5B2A",
    "present_bg": "#DCEFD9",
    "absent_fg": "#9F2F28",
    "absent_bg": "#F8E3E1",
}

_CSS = """
<style>
:root {
__VARS__
}

/* Streamlit chrome: keep the page quiet */
#MainMenu, footer, [data-testid="stHeader"], [data-testid="stDecoration"] {
    display: none !important;
}

.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 3rem !important;
    max-width: 920px !important;
}

/* Headings: left-aligned, tight */
h1, h2, h3 {
    letter-spacing: -0.015em;
}

[data-testid="stHeadingWithActionElements"] a[href^="#"] {
    display: none !important;   /* hide hover anchor links on headings */
}

/* Buttons: flat, thin border, no scaling */
.stButton button, .stFormSubmitButton button, .stDownloadButton button {
    min-height: 44px;
    font-weight: 600;
    box-shadow: none !important;
    transition: background-color 120ms ease, border-color 120ms ease;
}

.stButton button[kind="primary"]:hover,
.stFormSubmitButton button[kind="primaryFormSubmit"]:hover {
    background-color: var(--sc-primary-hover) !important;
    border-color: var(--sc-primary-hover) !important;
}

.stButton button[kind="secondary"] {
    background: var(--sc-surface);
}

.stButton button[kind="secondary"]:hover {
    border-color: var(--sc-primary) !important;
    color: var(--sc-text) !important;
}

/* Visible keyboard focus everywhere */
button:focus-visible,
a:focus-visible,
[role="tab"]:focus-visible,
[role="radio"]:focus-visible,
summary:focus-visible {
    outline: 2px solid var(--sc-primary) !important;
    outline-offset: 2px !important;
    box-shadow: none !important;
}

[data-testid="stTextInputRootElement"]:focus-within,
[data-testid="stTextAreaRootElement"]:focus-within,
[data-testid="stNumberInputContainer"]:focus-within,
[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within {
    outline: 2px solid var(--sc-primary);
    outline-offset: 1px;
}

/* Bordered containers: thin, flat */
[data-testid="stVerticalBlockBorderWrapper"] {
    box-shadow: none !important;
}

/* Dialogs: the one place a shadow is allowed */
div[role="dialog"] {
    border: 1px solid var(--sc-border);
    border-radius: 8px;
}

/* ---------- SnapClass elements (see src/ui/elements.py) ---------- */

.sc-i {
    display: inline-block;
    width: 1.15em;
    height: 1.15em;
    flex: none;
    background-color: currentColor;
    -webkit-mask: var(--sc-icon) no-repeat center / contain;
    mask: var(--sc-icon) no-repeat center / contain;
    vertical-align: -0.2em;
}

__ICON_CLASSES__

.sc-mark {
    display: inline-block;
    width: 28px;
    height: 28px;
    flex: none;
    background: var(--sc-mark) no-repeat center / contain;
}

/* Brand row */
.sc-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    font-family: "Bricolage Grotesque", sans-serif;
    font-weight: 700;
    font-size: 1.2rem;
    color: var(--sc-text);
    letter-spacing: -0.01em;
}

.sc-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding-bottom: 14px;
    border-bottom: 1px solid var(--sc-border);
    margin-bottom: 8px;
}

/* Dashboard top bar: brand left, teacher name and Sign out right */
.st-key-sc_topbar {
    padding-bottom: 10px;
    border-bottom: 1px solid var(--sc-border);
    margin-bottom: 4px;
    flex-wrap: wrap;
}

/* "12 of 15 present · Physics" above a register */
.sc-summary {
    font-size: 1.0625rem;
    margin: 0 0 4px;
}

/* Class photos waiting to be checked */
.st-key-sc_photos {
    flex-wrap: wrap;
}

.st-key-sc_photos img {
    border: 1px solid var(--sc-border);
    border-radius: 6px;
    aspect-ratio: 4 / 3;
    object-fit: cover;
}

/* Subjects list: one white panel per subject */
[class*="st-key-sc_subject_"] {
    background: var(--sc-surface);
}

/* Subjects list */
.sc-subject p {
    margin: 0;
}

.sc-subject__name {
    font-family: "Bricolage Grotesque", sans-serif;
    font-weight: 600;
    font-size: 1.125rem;
}

.sc-subject__meta {
    color: var(--sc-muted);
    font-size: 0.9375rem;
    margin-top: 2px !important;
}

.sc-code {
    font-family: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
    color: var(--sc-text);
    background: var(--sc-bg);
    border: 1px solid var(--sc-border);
    border-radius: 4px;
    padding: 0 6px;
    font-size: 0.875rem;
}

.sc-subject__stat {
    margin-top: 6px !important;
}

/* Share dialog */
[data-testid="stCode"] pre {
    border: 1px solid var(--sc-border);
    background: var(--sc-surface) !important;
}

.sc-share-subject {
    font-weight: 700;
    font-size: 1.0625rem;
    margin: 0 0 2px;
}

.sc-label {
    color: var(--sc-muted);
    font-size: 0.875rem;
    margin: 0;
}

.sc-joincode {
    font-family: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
    font-size: 1.75rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    margin: 0 0 8px;
    word-break: break-all;
}

.sc-small {
    font-size: 0.875rem;
}

/* Muted helper text */
.sc-muted {
    color: var(--sc-muted);
    margin: 0;
}

.sc-lead {
    color: var(--sc-muted);
    font-size: 1.0625rem;
    margin: 0.25rem 0 0;
    max-width: 38rem;
}

/* Role choice rows */
.sc-role {
    display: flex;
    gap: 14px;
    align-items: flex-start;
}

.sc-role__icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    flex: none;
    border-radius: 6px;
    background: var(--sc-present-bg);
    color: var(--sc-primary);
}

.sc-role__icon .sc-i {
    width: 22px;
    height: 22px;
}

.sc-role__title {
    font-family: "Bricolage Grotesque", sans-serif;
    font-weight: 600;
    font-size: 1.1875rem;
    margin: 0;
    line-height: 1.3;
}

.sc-role__text {
    color: var(--sc-muted);
    margin: 2px 0 0;
}

/* Status badges: icon + word, never a button, never colour alone */
.sc-badge {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 2px 8px 2px 6px;
    border-radius: 6px;
    font-size: 0.875rem;
    font-weight: 600;
    line-height: 1.4;
    white-space: nowrap;
    cursor: default;
}

.sc-badge .sc-i {
    width: 1rem;
    height: 1rem;
    vertical-align: 0;
}

.sc-badge--present {
    color: var(--sc-present-fg);
    background: var(--sc-present-bg);
}

.sc-badge--absent {
    color: var(--sc-absent-fg);
    background: var(--sc-absent-bg);
}

/* Register tables */
.sc-table-wrap {
    border: 1px solid var(--sc-border);
    border-radius: 8px;
    background: var(--sc-surface);
    overflow-x: auto;
}

.sc-table {
    width: 100%;
    border-collapse: collapse;
    font-variant-numeric: tabular-nums;
}

.sc-table th {
    text-align: left;
    font-size: 0.8125rem;
    font-weight: 600;
    color: var(--sc-muted);
    padding: 10px 16px 8px;
    border-bottom: 1px solid var(--sc-border);
    background: var(--sc-bg);
}

.sc-table td {
    padding: 10px 16px;
    border-bottom: 1px solid var(--sc-border);
    vertical-align: middle;
}

.sc-table tr:last-child td {
    border-bottom: 0;
}

/* Empty / error states */
.sc-state {
    border: 1px dashed var(--sc-border);
    border-radius: 8px;
    padding: 20px;
    background: var(--sc-surface);
}

.sc-state__title {
    font-weight: 700;
    margin: 0;
}

.sc-state__text {
    color: var(--sc-muted);
    margin: 4px 0 0;
}

/* Notices: errors and confirmations next to a form */
.sc-notice {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    border-radius: 6px;
    padding: 10px 14px;
    margin: 4px 0 8px;
}

.sc-notice .sc-i {
    width: 1.25rem;
    height: 1.25rem;
    margin-top: 2px;
}

.sc-notice p {
    margin: 0;
}

.sc-notice--error {
    color: var(--sc-absent-fg);
    background: var(--sc-absent-bg);
}

.sc-notice--success {
    color: var(--sc-present-fg);
    background: var(--sc-present-bg);
}

/* Tertiary buttons read as text links (Back, Create an account) */
.stButton button[kind="tertiary"] {
    min-height: 40px;
    padding: 0 2px;
    color: var(--sc-primary);
    font-weight: 600;
}

.stButton button[kind="tertiary"]:hover {
    color: var(--sc-primary-hover);
    text-decoration: underline;
}

/* Forms: white panel, thin border */
[data-testid="stForm"] {
    background: var(--sc-surface);
    border: 1px solid var(--sc-border);
    border-radius: 8px;
    padding: 20px;
}

.sc-switch {
    color: var(--sc-muted);
    margin: 0;
}

/* Footer */
.sc-footer {
    margin-top: 3rem;
    padding-top: 14px;
    border-top: 1px solid var(--sc-border);
    display: flex;
    flex-wrap: wrap;
    gap: 6px 18px;
    font-size: 0.9375rem;
    color: var(--sc-muted);
}

/* Phone */
@media (max-width: 640px) {
    .block-container {
        padding-left: 1.25rem !important;
        padding-right: 1.25rem !important;
    }

    .sc-table th, .sc-table td {
        padding-left: 12px;
        padding-right: 12px;
    }

    .sc-table--stack thead {
        display: none;
    }

    .sc-table--stack tr {
        display: block;
        padding: 10px 12px;
        border-bottom: 1px solid var(--sc-border);
    }

    .sc-table--stack tr:last-child {
        border-bottom: 0;
    }

    .sc-table--stack td {
        display: flex;
        justify-content: space-between;
        gap: 12px;
        padding: 2px 0;
        border: 0;
    }

    .sc-table--stack td .sc-cell {
        text-align: right;
        min-width: 0;
        overflow-wrap: anywhere;
    }

    .sc-table--stack td::before {
        content: attr(data-label);
        color: var(--sc-muted);
        font-size: 0.875rem;
    }
}
</style>
"""


def _css_vars():
    return "\n".join(
        f"    --sc-{name.replace('_', '-')}: {value};" for name, value in COLORS.items()
    )


def _icon_classes():
    return "\n".join(
        f'.sc-i--{name} {{ --sc-icon: url("{icon_data_uri(name)}"); }}' for name in ICON_PATHS
    )


_PREVIEW_CSS = """
<style>
/* ui_preview.py only: keep the header so the sidebar can open on phones */
.stApp header[data-testid="stHeader"] {
    display: block !important;
    background: transparent;
}

/* Banner on every preview screen so it is never mistaken for the real app */
.sc-preview-banner {
    display: flex;
    gap: 8px;
    align-items: flex-start;
    border: 1px solid #C9A227;
    background: #FBF3D5;
    color: #5C4A0A;
    border-radius: 6px;
    padding: 10px 14px;
    margin-bottom: 12px;
    font-size: 0.9375rem;
}

.sc-preview-banner p {
    margin: 0;
}
</style>
"""


def apply_styles():
    """Inject SnapClass CSS. Call once at the top of every screen."""
    variables = _css_vars() + f'\n    --sc-mark: url("{svg_data_uri(MARK_SVG)}");'
    st.html(
        _CSS.replace("__VARS__", variables).replace("__ICON_CLASSES__", _icon_classes())
    )
    if st.session_state.get("_sc_preview"):
        st.html(_PREVIEW_CSS)


# Older names, still called by screens that haven't been redesigned yet.
def style_base_layout():
    apply_styles()


def style_background_home():
    pass


def style_background_dashboard():
    pass
