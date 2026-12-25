import frappe
from frappe import _
from frappe.core.doctype.user.user import needs_password_setup
from frappe.integrations.frappe_providers.frappecloud_billing import is_fc_site
from frappe.utils import get_system_timezone
from frappe.utils.jinja_globals import is_rtl
from frappe.utils.telemetry import capture

from helpdesk.api.config import get_config
from helpdesk.api.setup import is_setup_pending
from helpdesk.helpdesk.doctype.hd_settings.helpers import get_customer_home_page
from helpdesk.integrations import frappe_cloud
from helpdesk.utils import get_agent_name, is_agent

no_cache = 1


def get_context(context):
    frappe.db.commit()  # nosemgrep
    redirect_customer_home()
    context.boot = get_boot()

    # telemetry
    if frappe.session.user != "Guest":
        capture("active_site", "helpdesk")
    return context


def redirect_customer_home():
    """Customer roles keep `/helpdesk` as their home, so a user who is also an
    agent lands on the desk. Everyone else goes on to the portal from here."""
    # as `has_desk_access` in api/auth.py
    if (
        frappe.session.user == "Guest"
        or is_agent()
        or "System Manager" in frappe.get_roles()
    ):
        return
    # Deep links stay with the desk router, which sends customers to the same page on the portal
    if frappe.request.path.rstrip("/") not in ("", "/helpdesk"):
        return
    frappe.local.flags.redirect_location = get_customer_home_page()
    # 302: the target follows HD Settings and the user's roles, so browsers must not cache it
    raise frappe.Redirect(302)


# //// Neoffice — contract note on upstream's `allow_guest=True`. Reviewed
# //// 2026-09-04 and deliberately KEPT, neither loosened nor tightened.
# ////
# //// Guest access is load-bearing for the dev flow, not an oversight.
# //// desk/src/main.js awaits this call BEFORE app.mount(), and the router's
# //// beforeEach guard — the thing that sends a logged-out visitor to /login —
# //// only runs once the app is mounted. There is no login screen inside the
# //// SPA to fall back on. Refuse Guest here and a logged-out developer on the
# //// vite dev server gets a blank page with no way to sign in.
# ////
# //// What it exposes is bounded, and THAT is the property to preserve:
# //// get_boot() returns the CALLER's own session (its own csrf_token, its own
# //// session_user) plus site-wide display settings (date/time format,
# //// setup_complete, is_fc_site, socketio_port, default route). Nothing that
# //// belongs to another user, no credential. Any key added to get_boot()
# //// becomes readable by an anonymous visitor of a developer_mode site — weigh
# //// it against that before adding one. On production the developer_mode gate
# //// below closes the door entirely (the flag is 0 across the fleet).
@frappe.whitelist(methods=["POST"], allow_guest=True, rate_limit=None)  # nosemgrep
def get_context_for_dev():
    """The helpdesk app's boot data, for the frontend dev server.
    Session user, agent, site, formats, timezone, CSRF token and installed apps.
    Developer mode only."""
    if not frappe.conf.developer_mode:
        frappe.throw(_("This method is only meant for developer mode"))
    return get_boot()


def get_boot():
    return frappe._dict(
        {
            "default_route": get_default_route(),
            "customer_home_page": get_customer_home_page(),
            "site_name": frappe.local.site,
            "read_only_mode": frappe.flags.read_only,
            "csrf_token": frappe.sessions.get_csrf_token(),
            "setup_complete": frappe.is_setup_complete(),
            "setup_pending": is_setup_pending(),
            "needs_password_setup": frappe.session.user != "Guest"
            and needs_password_setup(),
            "is_fc_site": is_fc_site(),
            "session_user": frappe.session.user,
            "agent": get_agent_name(),
            "date_format": frappe.get_system_settings("date_format"),
            "time_format": frappe.get_system_settings("time_format"),
            # //// Neoffice — added key. desk/src/socket.ts resolves the socket.io
            # //// port from `window.socketio_port`, and NOTHING in this repo ever
            # //// set it, so its hard-coded "9000" fallback was the only value in
            # //// play — wrong on any bench whose socketio_port differs, and
            # //// invisible in production only because window.location.port is
            # //// empty behind nginx, which drops the port from the URL entirely.
            # //// This dict is the injection itself: every key here is emitted as
            # //// `window["<key>"]` into the served page, AND re-read from
            # //// get_context_for_dev() onto `window` by desk/src/main.js in dev,
            # //// so one key honours the contract on both paths. Note that the
            # //// `window.site_name = "{{ site_name }}"` line in desk/index.html
            # //// is NOT that mechanism and never was: `site_name` is not in the
            # //// website context, so Jinja leaves the placeholder literal in the
            # //// page — it only works because this dict overwrites it further
            # //// down. Not sensitive: frappe's own desk boot ships the same
            # //// port to every logged-in and guest page.
            "socketio_port": frappe.conf.socketio_port or 9000,
            # //// Neoffice — added key. The SPA needs the reader's language
            # //// SYNCHRONOUSLY and early: desk/src/dayjs.ts configures dayjs at
            # //// import time, which is long before the auth store's user resource
            # //// resolves, and without a locale dayjs prints "2 months ago" in the
            # //// middle of an otherwise French list. Nothing on the page carried it
            # //// — `window.frappe` does not exist yet at that point (it is created
            # //// later by the bundle), and the built index.html hardcodes
            # //// `<html lang="en">` because it is a build artefact.
            # //// Not sensitive: a display language, the same frappe's own boot ships
            # //// to every page. See the note above on what this dict exposes.
            # //// Neoffice — removed upstream's own simpler "lang": frappe.local.lang
            # //// key at the merge (34afea6c1 "Merge upstream develop up to
            # //// 2026-06-02"): the merge summary notes "www/helpdesk boot merges
            # //// both keys sets" — where both sides defined "lang" we kept ours
            # //// above (with its fallback chain) instead of carrying two keys of
            # //// the same name.
            # //// Neoffice — removed upstream's "lang": frappe.local.lang here
            # //// (34afea6c1 "Merge upstream develop up to 2026-06-02"): see the
            # //// note directly above.
            "lang": frappe.local.lang or frappe.get_system_settings("language") or "en",
            "default_country": frappe.db.get_default("country"),
            "timezone": {
                "system": get_system_timezone(),
                "user": frappe.db.get_value("User", frappe.session.user, "time_zone")
                or get_system_timezone(),
            },
            # //// Neoffice — upstream's "lang": frappe.local.lang stood here; ours is above, with the system-language fallback (see its marker).
            "dir": "rtl" if is_rtl() else "ltr",
            "apps": frappe.get_installed_apps(),
            "cloud_settings": frappe_cloud.get_boot_context(),
            "hd_config": get_config(),
        }
    )


def get_default_route():
    return "/helpdesk"
