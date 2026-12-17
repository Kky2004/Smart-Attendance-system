"""App-wide settings that aren't secrets.

APP_URL is the address students open to join a subject (used in join links
and QR codes). Set SNAPCLASS_APP_URL once the app is deployed; until then
the placeholder below is used. Links always start with https://.
"""
import os

PLACEHOLDER_APP_URL = "https://snapclass.example"


def _with_https(url: str) -> str:
    url = url.strip().rstrip("/")
    if url.startswith("http://"):
        url = url[len("http://"):]
    if not url.startswith("https://"):
        url = "https://" + url
    return url


APP_URL = _with_https(os.environ.get("SNAPCLASS_APP_URL") or PLACEHOLDER_APP_URL)
APP_URL_IS_PLACEHOLDER = APP_URL == PLACEHOLDER_APP_URL
