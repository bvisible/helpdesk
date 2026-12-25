import functools
import json
import re
from urllib.parse import urlparse

import frappe
import phonenumbers
from bs4 import BeautifulSoup
from frappe import _
from frappe.model.document import Document
from frappe.query_builder import Order
from frappe.realtime import get_site_room
from frappe.utils import floor, validate_url
from frappe.utils.safe_exec import get_safe_globals
from frappe.utils.telemetry import capture as _capture
from phonenumbers import NumberParseException
from phonenumbers import PhoneNumberFormat as PNF
from pypika.functions import Replace

# //// Neoffice — upstream says "/help", its own customer portal. Ours is /my-requests, inside the site: neoffice_theme sends a
# //// customer there from /helpdesk, so the e-mails and the invitations keep that address, as on version-15.
CUSTOMER_PORTAL_ROOT = "/helpdesk"


def check_permissions(doctype, parent, doc=None):
    kwargs = {"user": frappe.session.user, "doc": doc, "parent_doctype": parent}
    if not (
        frappe.has_permission(doctype, "select", **kwargs)
        or frappe.has_permission(doctype, "read", **kwargs)
    ):
        frappe.throw(
            _("Insufficient Permission for {0}").format(doctype), frappe.PermissionError
        )


def is_admin(user: str = None) -> bool:
    """
    Check whether `user` is an admin

    :param user: User to check against, defaults to current user
    :return: Whether `user` is an admin
    """
    user = user or frappe.session.user
    return user == "Administrator"


def is_agent(user: str | None = None) -> bool:
    """
    Check whether `user` is an agent

    :param user: User to check against, defaults to current user
    :return: Whether `user` is an agent
    """
    user = user or frappe.session.user
    if is_admin(user):
        return True
    # a deactivated agent keeps their roles; the record decides when there is one
    active = frappe.db.get_value("HD Agent", user, "is_active")
    if active is not None:
        return bool(active)
    roles = frappe.get_roles(user)
    return "Agent Manager" in roles or "Agent" in roles


def get_agent_name(user: str = None) -> str | None:
    """
    Get the HD Agent name for `user`

    The HD Agent's name is the user (see HD Agent controller), so this
    returns the user when an agent record exists, else None.

    :param user: User to check against, defaults to current user
    :return: HD Agent name, or None if `user` is not an agent
    """
    user = user or frappe.session.user
    return user if frappe.db.exists("HD Agent", user) else None


def publish_event(
    event: str,
    room: str | None = None,
    data: dict | None = None,
    user: str | None = None,
):
    """
    Publish `event` to a room with `data`; without a room, to desk users only
    (the website room reaches guests, and events can name agents).

    :param event: Event name. Example: "refetch_resource"
    :param data: Data to be sent with the event
    :param user: User to send the event to, defaults to current user
    """
    room = room or get_site_room()
    user = user or frappe.session.user
    frappe.publish_realtime(
        event, message=data, room=room, after_commit=True, user=user
    )


def get_doc_room(doctype: str, name: str) -> str:
    return f"open_doc:{doctype}/{name}"


def capture_event(
    event: str, properties: dict | None = None, interval: str | None = None
):
    return _capture(event, "helpdesk", properties=properties, interval=interval)


def capture_customer_event(
    event: str, properties: dict | None = None, interval: str | None = None
):
    """Customer portal success metrics; skipped for agents, who also use the portal."""
    if not is_agent():
        capture_event(event, properties, interval)


def get_user_contact(user: str | None = None) -> str | None:
    return frappe.db.get_value("Contact", {"user": user or frappe.session.user})


def get_customers(user: str = "", contact: str = "", get_roles=False):
    """
    Get `Customer` from `Contact`

    :param contact: Contact which belongs to a customer
    :param user: User to check against, defaults to current user
    :return: Customer `name` if available
    """
    if not contact:
        contact = get_user_contact(user)

    HDCustomer = frappe.qb.DocType("HD Customer")
    HDCustomerMember = frappe.qb.DocType("HD Customer Member")

    query = (
        frappe.qb.from_(HDCustomerMember)
        .where(HDCustomerMember.contact_name == contact)
        .join(HDCustomer)
        .on(HDCustomer.name == HDCustomerMember.parent)
        .select(HDCustomer.name, HDCustomerMember.is_manager)
        .distinct()
    ).run(as_dict=True)
    # //// Neoffice — whoever asks, for themselves or by their contact, without the customers that took them off: _is_taken_off()
    asker = user or frappe.session.user
    query = [d for d in query if not _is_taken_off(d.get("name"), asker)]
    customers = [d.get("name") for d in query]
    if get_roles:
        customers = [
            {"name": d.get("name"), "is_manager": d.get("is_manager")} for d in query
        ]

    return tuple(customers)


# //// Neoffice — added function. The merchant takes a buyer off the portal users of an ERPNext Customer, and neoffice_theme
# //// (users.py) writes who on that Customer, one address per line. The buyer's contact stays a member of the mirrored HD
# //// Customer, for the agents: read by the person, it kept every ticket of the company open to a member who manages it.
def _is_taken_off(hd_customer: str, user: str) -> bool:
    field = "neo_portal_taken_back"
    if not frappe.db.exists("DocType", "Customer") or not frappe.get_meta(
        "Customer"
    ).has_field(field):
        return False
    customer = frappe.db.get_value("HD Customer", hd_customer, "erpnext_customer")
    if not customer:
        return False
    taken_off = (frappe.db.get_value("Customer", customer, field) or "").splitlines()
    if not taken_off or user.strip().lower() in taken_off:
        return bool(taken_off)
    # //// Neoffice — nor by another address of the same contact: the theme, which writes the field, knows the person.
    if "neoffice_theme" not in frappe.get_installed_apps():
        return False
    from neoffice_theme.users import portal_access_taken_back

    return portal_access_taken_back(customer, user)


def extract_mentions(html):
    if not html:
        return []
    soup = BeautifulSoup(html, "html.parser")
    mentions = []
    for d in soup.find_all("span", attrs={"data-type": "mention"}):
        mentions.append(
            frappe._dict(full_name=d.get("data-label"), email=d.get("data-id"))
        )
    return mentions


def alphanumeric_to_int(s: str) -> int | None:
    """
    Get int from alphanumeric string, using regex
    String example: "foo-123" -> 123


    :param s: Alphanumeric string to be searched for
    :return: Integer if a number is found
    """
    s = re.search(r"\d+", s)

    if not s:
        return

    return int(s.group(0))


def get_context(d: Document) -> dict:
    """
    Get safe context for `safe_eval`

    :param doc: `Document` to add in context
    :return: Context with `doc` and safe variables
    """
    utils = get_safe_globals().get("frappe").get("utils")
    return {
        "doc": d.as_dict(),
        "frappe": frappe._dict(utils=utils),
    }


def agent_only(fn):
    """Decorator to validate if user is an agent."""

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        if not is_agent():
            frappe.throw(
                msg=_("You are not permitted to access this resource."),
                title=_("Not Allowed"),
                exc=frappe.PermissionError,
            )

        return fn(*args, **kwargs)

    return wrapper


def can_read_knowledge_base() -> bool:
    """Signed-in users always can; guests only while the knowledge base is public."""
    return frappe.session.user != "Guest" or bool(
        frappe.db.get_single_value("HD Settings", "public_knowledge_base")
    )


def is_safe_link(url: str) -> bool:
    """A web link with a host, a mailto: link or a path on this site."""
    parsed = urlparse(url)
    if parsed.scheme in ("http", "https"):
        return bool(parsed.netloc)
    return validate_url(url, valid_schemes=("mailto", ""))


def is_agent_manager(user: str | None = None) -> bool:
    """
    Check whether `user` may manage other agents

    :param user: User to check against, defaults to current user
    :return: Whether `user` is an agent manager, system manager or admin
    """
    user = user or frappe.session.user
    # as in is_agent: Administrator is never restricted
    if is_admin(user):
        return True
    # a deactivated agent keeps their roles
    if frappe.db.get_value("HD Agent", user, "is_active") == 0:
        return False
    roles = set(frappe.get_roles(user))
    return bool(roles & {"Administrator", "System Manager", "Agent Manager"})


def agent_manager_only(fn):
    """Decorator to validate if user is an agent manager."""

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        if not is_agent_manager():
            frappe.throw(
                msg=_("You are not permitted to access this resource."),
                title=_("Not Allowed"),
                exc=frappe.PermissionError,
            )

        return fn(*args, **kwargs)

    return wrapper


def get_agents_team(user: str | None = None):
    """Teams the user belongs to. Defaults to the session user."""
    user = user or frappe.session.user
    Team = frappe.qb.DocType("HD Team")
    TeamMember = frappe.qb.DocType("HD Team Member")

    teams = (
        frappe.qb.from_(TeamMember)
        .join(Team)
        .on(Team.name == TeamMember.parent)
        .where(TeamMember.user == user)
        .where(Team.disabled == 0)
        .select(Team.team_name, Team.ignore_restrictions)
        .run(as_dict=True)
    )
    return teams


# //// Neoffice — added function (no upstream equivalent), never called at runtime.
# //// It exists so `bench generate-pot-file` sees these msgid and a translator can
# //// reach them. They are the labels of the paths where _() must NOT be written:
# //// `_get_filterable_fields` is wrapped in @redis_cache(), whose value is shared
# //// across users for an hour, so a translation computed inside it would hand the
# //// first caller's language to everyone. `translate_labels()` looks them up at
# //// request time instead — but a dynamic `_(label)` extracts nothing, hence this
# //// declaration. Keep it in sync when a standard_fields label is added there.
def _pot_declarations():
    return [
        _("ID"),
        _("Created By"),
        _("Created On"),
        _("Last Updated By"),
        _("Last Updated On"),
        _("Assigned to"),
        _("First Response"),
        # //// Neoffice — added after the upstream merge of 2026-09-24: api/doc.py's standard_fields
        # //// gained "Assigned on", and setup/default_views.py creates standard HD Views whose names
        # //// are persisted and translated where the SPA shows them (same reasons as above).
        _("Assigned on"),
        _("SLA Alerts"),
        _("Recently Assigned Tickets"),
        _("Pending Tickets"),
        _("My Feedback"),
    ]


# //// Neoffice — added function (no upstream equivalent). Upstream ships every list
# //// column, sort option and filterable field with a BARE English label: the
# //// module-level constants below, `default_list_data()` on each doctype, and the
# //// `standard_fields` blocks of api/doc.py. So the whole SPA showed "Subject",
# //// "Status", "Assigned To", "Last Modified" in English on a French site, and no
# //// PO file could ever fix it — those literals are not even extracted into the POT.
# ////
# //// Wrapping them in `_()` where they are WRITTEN is not an option, and that is the
# //// whole reason this helper exists:
# ////   * the constants are evaluated at IMPORT time, so `_()` there would freeze the
# ////     language of whichever request first loaded the worker, for every user;
# ////   * saved views (HD View) PERSIST their columns, labels included — a translated
# ////     label would be written into the database as data;
# ////   * `get_filterable_fields` is wrapped in `@redis_cache()`, whose key is
# ////     `module.qualname::hash(args)` with no language and no user, so a translation
# ////     computed inside it would be served to everyone for an hour.
# ////
# //// Translating on the way OUT keeps the stored/cached value English and stable while
# //// the screen follows the reader's language. It is also upstream's own pattern —
# //// `get_quick_filters()` already does `_(field.label)`; it was simply never applied
# //// to the columns. Never mutates its input: the constants are shared globals.
def translate_labels(entries):
    """Copy `entries`, translating each `label` (and Select option labels).

    `options` is a doctype name for Link fields (left alone) and a list of
    ``{label, value}`` for Select fields, where only the label is translated —
    the value is what the filter sends back to the server.
    """
    if not entries:
        return entries

    translated = []
    for entry in entries:
        if not isinstance(entry, dict):
            translated.append(entry)
            continue
        copy = dict(entry)
        if copy.get("label"):
            copy["label"] = _(copy["label"])
        options = copy.get("options")
        if isinstance(options, list):
            copy["options"] = [
                {**option, "label": _(option["label"])}
                if isinstance(option, dict) and option.get("label")
                else option
                for option in options
            ]
        translated.append(copy)
    return translated


# //// Neoffice — was a module-level LIST, now a function. The labels have to go
# //// through _(), and a constant is evaluated at import: the first request to load
# //// the worker would have frozen its language for every later caller. A function
# //// is evaluated per call, so each reader gets their own language — and the
# //// literals now reach the POT extractor, which a bare "Name" never did.
def contact_default_columns():
    return [
        {
            "label": _("Name"),
            "type": "Data",
            "key": "full_name",
            "width": "17rem",
        },
        {
            "label": _("Email"),
            "type": "Data",
            "key": "email_id",
            "width": "17rem",
        },
        # //// Neoffice — column added by upstream v1.31.0, label wrapped like the others
        {
            "label": _("Mobile"),
            "type": "Data",
            "key": "mobile_no",
            "width": "12rem",
        },
        {
            "label": _("Created On"),
            "type": "Datetime",
            "key": "creation",
            "width": "8rem",
        },
    ]

contact_default_rows = ["name", "email_id", "mobile_no", "image", "creation"]


# //// Neoffice — was a module-level LIST, now a function, for the same two
# //// reasons as contact_default_columns above: _() must not run at import
# //// (it would pin one language per worker) and a bare literal never reaches
# //// the POT. The call-log list showed "Caller", "Receiver", "Duration",
# //// "From (number)" in English on a French desk.
def call_log_default_columns():
    return [
        {
            "label": _("Name"),
            "type": "Data",
            "key": "name",
            "width": "9rem",
        },
        {
            "label": _("Caller"),
            "type": "Link",
            "key": "caller",
            "options": "User",
            "width": "12rem",
        },
        {
            "label": _("Receiver"),
            "type": "Link",
            "key": "receiver",
            "options": "User",
            "width": "12rem",
        },
        {
            "label": _("Type"),
            "type": "Select",
            "key": "type",
            "width": "9rem",
        },
        {
            "label": _("Medium"),
            "type": "Select",
            "key": "telephony_medium",
            "width": "9rem",
        },
        {
            "label": _("Status"),
            "type": "Select",
            "key": "status",
            "width": "9rem",
        },
        {
            "label": _("Duration"),
            "type": "Duration",
            "key": "duration",
            "width": "6rem",
        },
        {
            "label": _("From (number)"),
            "type": "Data",
            "key": "from",
            "width": "9rem",
        },
        {
            "label": _("To (number)"),
            "type": "Data",
            "key": "to",
            "width": "9rem",
        },
        {
            "label": _("Created On"),
            "type": "Datetime",
            "key": "creation",
            "width": "8rem",
        },
    ]


def seconds_to_duration(seconds):
    if not seconds:
        return "0s"

    hours = floor(seconds // 3600)
    minutes = floor((seconds % 3600) // 60)
    seconds = floor((seconds % 3600) % 60)

    # 1h 0m 0s -> 1h
    # 0h 1m 0s -> 1m
    # 0h 0m 1s -> 1s
    # 1h 1m 0s -> 1h 1m
    # 1h 0m 1s -> 1h 1s
    # 0h 1m 1s -> 1m 1s
    # 1h 1m 1s -> 1h 1m 1s

    if hours and minutes and seconds:
        return f"{hours}h {minutes}m {seconds}s"
    elif hours and minutes:
        return f"{hours}h {minutes}m"
    elif hours and seconds:
        return f"{hours}h {seconds}s"
    elif minutes and seconds:
        return f"{minutes}m {seconds}s"
    elif hours:
        return f"{hours}h"
    elif minutes:
        return f"{minutes}m"
    elif seconds:
        return f"{seconds}s"
    else:
        return "0s"


def parse_phone_number(phone_number, default_country="IN"):
    try:
        # Parse the number
        number = phonenumbers.parse(phone_number, default_country)

        # Get various information about the number
        result = {
            "is_valid": phonenumbers.is_valid_number(number),
            "country_code": number.country_code,
            "national_number": str(number.national_number),
            "formats": {
                "international": phonenumbers.format_number(number, PNF.INTERNATIONAL),
                "national": phonenumbers.format_number(number, PNF.NATIONAL),
                "E164": phonenumbers.format_number(number, PNF.E164),
                "RFC3966": phonenumbers.format_number(number, PNF.RFC3966),
            },
            "type": phonenumbers.number_type(number),
            "country": phonenumbers.region_code_for_number(number),
            "is_possible": phonenumbers.is_possible_number(number),
        }

        return {"success": True, **result}
    except NumberParseException as e:
        return {"success": False, "error": str(e)}


def get_contact(phone_number):
    if not phone_number:
        return {"mobile_no": phone_number}

    cleaned_number = (
        phone_number.strip()
        .replace(" ", "")
        .replace("-", "")
        .replace("(", "")
        .replace(")", "")
        .replace("+", "")
    )

    # Check if the number is associated with a contact
    Contact = frappe.qb.DocType("Contact")
    query = (
        frappe.qb.from_(Contact)
        .select(Contact.name, Contact.full_name, Contact.image, Contact.phone)
        .where(
            normalize_phone_column(Contact.phone).like(f"%{cleaned_number}%")
            | normalize_phone_column(Contact.mobile_no).like(f"%{cleaned_number}%")
        )
        .orderby("modified", order=Order.desc)
    )
    contacts = query.run(as_dict=True)
    return contacts[0] if contacts else {"mobile_no": phone_number}


def normalize_phone_column(column):
    """Strip the separators people type into phone numbers, for matching in SQL."""
    for character in (" ", "-", "(", ")", "+"):
        column = Replace(column, character, "")
    return column


def get_contact_by_phone_number(phone_number):
    """Get contact by phone number."""
    number = parse_phone_number(phone_number)
    if number.get("is_valid"):
        return get_contact(number.get("national_number"))
    else:
        return get_contact(phone_number)


def get_contact_by_international_number(phone_number: str) -> str | None:
    """The latest Contact whose phone or mobile is exactly this number, stored with or without its country code."""
    digits = phone_number.lstrip("+")
    candidates = [digits]
    number = parse_phone_number(f"+{digits}")
    if number.get("is_valid"):
        candidates += [number["national_number"], f"0{number['national_number']}"]
    Contact = frappe.qb.DocType("Contact")
    names = (
        frappe.qb.from_(Contact)
        .select(Contact.name)
        .where(
            normalize_phone_column(Contact.phone).isin(candidates)
            | normalize_phone_column(Contact.mobile_no).isin(candidates)
        )
        .orderby(Contact.modified, order=Order.desc)
        .limit(1)
        .run(pluck=True)
    )
    return names[0] if names else None


def parse_call_log(call):
    call["show_recording"] = False
    call["_duration"] = seconds_to_duration(call.get("duration"))
    # //// Neoffice — "Unknown" reached the call list in English, and the dict
    # //// default only fired on a MISSING key: a contact with a blank full_name
    # //// printed an empty cell. `or _("Unknown")` covers both.
    if call.get("type") == "Incoming":
        call["activity_type"] = "incoming_call"
        contact = get_contact_by_phone_number(call.get("from"))
        receiver = (
            frappe.db.get_values(
                "User", call.get("receiver"), ["full_name", "user_image"]
            )[0]
            if call.get("receiver")
            else [None, None]
        )
        call["_caller"] = {
            # //// Neoffice — see the block marker above: "Unknown" fallback
            "label": contact.get("full_name") or _("Unknown"),
            "image": contact.get("image"),
        }
        call["_receiver"] = {
            # //// Neoffice — see the block marker above: "Unknown" fallback
            "label": receiver[0] or _("Unknown"),
            "image": receiver[1] or "",
        }
    elif call.get("type") == "Outgoing":
        call["activity_type"] = "outgoing_call"
        contact = get_contact_by_phone_number(call.get("to"))
        caller = (
            frappe.db.get_values(
                "User", call.get("caller"), ["full_name", "user_image"]
            )[0]
            if call.get("caller")
            else [None, None]
        )
        call["_caller"] = {
            # //// Neoffice — see the block marker above: "Unknown" fallback
            "label": caller[0] or _("Unknown"),
            "image": caller[1] or "",
        }
        call["_receiver"] = {
            # //// Neoffice — see the block marker above: "Unknown" fallback
            "label": contact.get("full_name") or _("Unknown"),
            "image": contact.get("image"),
        }

    return call


def parse_call_logs(calls):
    return [parse_call_log(call) for call in calls] if calls else []


def is_json_valid(json_string):
    try:
        json.loads(json_string)
        return True
    except json.JSONDecodeError:
        return False


def is_frappe_version(version: str, above: bool = False, below: bool = False):
    from frappe.pulse.utils import get_frappe_version

    current_version = get_frappe_version()
    major_version = int(current_version.split(".")[0])
    target_version = int(version.split(".")[0])

    if above:
        return major_version >= target_version
    if below:
        return major_version < target_version
    return major_version == target_version


def format_time_difference(dt, context="ago"):
    if not dt:
        return ""
    now = frappe.utils.now_datetime()
    if isinstance(dt, str):
        dt = frappe.utils.get_datetime(dt)

    if context == "until":
        diff = dt - now
        past_label = "overdue"
    else:
        diff = now - dt
        # //// Neoffice — the unit letters are shown in the home page's reason texts: wrapped so
        # //// a translation can change them (French writes "j" for days), same pass as 71a5669d9.
        # //// "overdue" above stays English: it is a sentinel the callers compare, never shown.
        past_label = _("{0}m").format(0)

    total_seconds = diff.total_seconds()

    if total_seconds < 0:
        return past_label

    # //// Neoffice — unit letters wrapped (see past_label above)
    if total_seconds < 3600:
        return _("{0}m").format(int(total_seconds // 60))
    elif total_seconds < 86400:
        return _("{0}h").format(int(total_seconds // 3600))  # //// Neoffice — wrapped, see above
    else:
        return _("{0}d").format(int(total_seconds // 86400))  # //// Neoffice — wrapped, see above


def get_country_from_timezone(time_zone: str):
    country = frappe.db.get_value(
        "Country", {"time_zones": ["like", f"%{time_zone}%"]}, "name"
    )
    return country or None


# //// Neoffice — added (no upstream equivalent). Upstream answers whoever a ticket was
# //// raised by. A bounce that carries none of the machine-mail markers (no DSN part, no
# //// Return-Path <>, no Auto-Submitted: a plain-text notice from a provider daemon)
# //// became a ticket, and the new-ticket acknowledgement went back to the daemon: sent to
# //// a mailer-daemon address on the hub, with a loop one refusal away (#1240). These local
# //// parts are matched exactly, so "mailer-daemon.team@" is a person.
# //// Remove when upstream refuses to acknowledge automatic senders itself.
AUTOMATIC_SENDERS = frozenset({"mailer-daemon", "postmaster"})


def automatic_sender(address: str | None) -> str | None:
    """The local part when `address` is a mail system's own mailbox, else None.

    `address` may be a bare address or a full "Name <address>" header value.
    """
    if not address:
        return None
    from frappe.utils import parse_addr

    local = (parse_addr(address)[1] or "").split("@")[0].strip().lower()
    return local if local in AUTOMATIC_SENDERS else None
