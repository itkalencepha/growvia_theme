from . import __version__ as app_version  # noqa: F401

app_name = "growvia_theme"
app_title = "Growvia Theme"
app_publisher = "Growvia Digital Academy"
app_description = "Growvia Digital Academy brand theme for Frappe Learning (LMS)"
app_email = "admin@growvia.com"
app_license = "MIT"

after_install = "growvia_theme.theme.ensure_assets_linked"
after_migrate = ["growvia_theme.theme.ensure_assets_linked"]
after_request = ["growvia_theme.theme.inject_lms_theme"]
