from src.ui.elements import brand_html, render


def header_home():
    render(f'<div class="sc-topbar">{brand_html()}</div>')


def header_dashboard():
    # Used beside other content in a column, so no bottom rule here.
    render(brand_html())
