import hashlib
import re
from functools import lru_cache
from pathlib import Path

import frappe

from . import __version__

CSS_URL_PATH = "/assets/growvia_theme/css/growvia-theme.css"
LIGHT_THEME_COLOR = "#f4f8fb"
DARK_THEME_COLOR = "#060913"

_SIGNUP_SELECT_LINK_RE = re.compile(
	r"(<link\b[^>]*signup-select\.css[^>]*>)",
	re.IGNORECASE,
)
_HEAD_CLOSE_RE = re.compile(r"(</head>)", re.IGNORECASE)
_THEME_COLOR_META_RE = re.compile(
	r"""(<meta\b[^>]*name=["']theme-color["'][^>]*>)""",
	re.IGNORECASE,
)
_CONTENT_ATTR_RE = re.compile(r"""content=["'][^"']*["']""", re.IGNORECASE)
_LIGHT_MEDIA_RE = re.compile(r"prefers-color-scheme:\s*light", re.IGNORECASE)
_DARK_MEDIA_RE = re.compile(r"prefers-color-scheme:\s*dark", re.IGNORECASE)


@lru_cache(maxsize=1)
def _get_css_version() -> str:
	css_file = Path(__file__).resolve().parent / "public" / "css" / "growvia-theme.css"
	try:
		return hashlib.sha256(css_file.read_bytes()).hexdigest()[:8]
	except OSError:
		return __version__


def ensure_assets_linked() -> None:
	asset_path = Path(
		frappe.get_site_path("..", "assets", "growvia_theme", "css", "growvia-theme.css")
	)
	if asset_path.exists():
		return

	from frappe.build import make_asset_dirs, setup

	setup()
	make_asset_dirs()


def _replace_theme_color(html: str) -> str:
	def _update_meta(match: re.Match) -> str:
		tag = match.group(1)
		if _LIGHT_MEDIA_RE.search(tag):
			return _CONTENT_ATTR_RE.sub(f'content="{LIGHT_THEME_COLOR}"', tag, count=1)
		if _DARK_MEDIA_RE.search(tag):
			return _CONTENT_ATTR_RE.sub(f'content="{DARK_THEME_COLOR}"', tag, count=1)
		return tag

	return _THEME_COLOR_META_RE.sub(_update_meta, html)


def inject_lms_theme(response=None, request=None, **kwargs) -> None:
	if response is None or getattr(response, "direct_passthrough", False):
		return
	if getattr(response, "mimetype", "") != "text/html":
		return

	path = getattr(request, "path", "") if request is not None else ""
	if path.startswith(("/api/", "/assets/", "/files/", "/private/")):
		return

	html = response.get_data(as_text=True)
	if "/assets/lms/frontend/" not in html or CSS_URL_PATH in html:
		return

	link_tag = f'<link rel="stylesheet" href="{CSS_URL_PATH}?v={_get_css_version()}">'

	if "/assets/lms/frontend/signup-select/signup-select.css" in html:
		updated = _SIGNUP_SELECT_LINK_RE.sub(rf"\1\n{link_tag}", html, count=1)
	else:
		updated = _replace_theme_color(html)
		updated = _HEAD_CLOSE_RE.sub(rf"\t\t{link_tag}\n\1", updated, count=1)

	if updated != html:
		response.set_data(updated)
