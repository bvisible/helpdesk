app_name = "helpdesk"
app_title = "Helpdesk"
app_publisher = "Frappe Technologies"
app_description = "Customer Service Software"
app_icon = "octicon octicon-file-directory"
app_color = "grey"
app_email = "hello@frappe.io"
app_license = "AGPLv3"
# As org/app, so `bench get-app helpdesk` fetches whichever is missing.
required_apps = ["frappe/telephony"]
require_type_annotated_api_methods = True
# Open source, so API clients may read a method's code with `frappectl method show`.
expose_discovery_source = True

add_to_apps_screen = [
    {
        "name": "helpdesk",
        "logo": "/assets/helpdesk/desk/favicon.svg",
        "title": "Helpdesk",
        "route": "/helpdesk",
        "has_permission": "helpdesk.api.permission.has_app_permission",
    }
]

get_site_info = "helpdesk.activation.get_site_info"

after_install = "helpdesk.setup.install.after_install"
before_uninstall = "helpdesk.setup.install.before_uninstall"
before_app_uninstall = "helpdesk.integrations.whatsapp.setup.before_app_uninstall"
after_migrate = [
    "helpdesk.search.build_index_in_background",
    "helpdesk.search.download_corpus",
    "helpdesk.integrations.whatsapp.setup.setup_whatsapp",
]
after_app_install = "helpdesk.integrations.whatsapp.setup.setup_whatsapp"
# the whatsapp app has no role model; ticket conversations are gated here
whatsapp_access_guard = ["helpdesk.integrations.whatsapp.permissions.validate_access"]
# an account appending to HD Ticket only switches tickets on; Helpdesk files the messages itself
whatsapp_managed_doctypes = ["HD Ticket"]

# Full Text Search
# ------------------

sqlite_search = [
    "helpdesk.search_sqlite.HelpdeskSearch",
]

scheduler_events = {
    "all": [
        "helpdesk.search.build_index_if_not_exists",
        "helpdesk.search.download_corpus",
    ],
    "daily": [
        "helpdesk.helpdesk.doctype.hd_ticket.hd_ticket.close_tickets_after_n_days"
    ],
    "hourly_long": [
        "helpdesk.helpdesk.doctype.hd_ticket.hd_ticket.update_sla_status_in_ticket"
    ],
    "cron": {
        "*/5 * * * *": [
            "helpdesk.helpdesk.doctype.hd_agent.hd_agent.reset_expired_availability"
        ]
    },
}


website_route_rules = [
    {
        "from_route": "/helpdesk/<path:app_path>",
        "to_route": "helpdesk",
    },
    {
        "from_route": "/help/articles/<name>.md",
        "to_route": "help-article-markdown",
    },
]

page_renderer = ["helpdesk.api.knowledge_base.ArticleMarkdownPage"]

# The old customer portal's URLs keep working through these.
website_redirects = [
    {
        "source": "/helpdesk/my-tickets/new",
        "target": "/help/my-tickets/new",
        "forward_query_parameters": True,
    },
    {
        "source": "/helpdesk/my-tickets",
        "target": "/help/my-tickets",
        "forward_query_parameters": True,
    },
    {
        "source": r"/helpdesk/my-tickets/(.*)",
        "target": r"/help/my-tickets/\1",
        "forward_query_parameters": True,
    },
    # Ticket emails and the new ticket form lived here before they moved under my-tickets.
    {
        "source": r"/help/tickets/(.+)",
        "target": r"/help/my-tickets/\1",
        "forward_query_parameters": True,
    },
    {
        "source": "/helpdesk/kb-public",
        "target": "/help",
    },
    {
        "source": r"/helpdesk/kb-public/articles/(.*)",
        "target": r"/help/articles/\1",
    },
    {
        "source": r"/helpdesk/kb-public/(.*)",
        "target": r"/help/category/\1",
    },
]

user_invitation = {
    "allowed_roles": {
        "Agent Manager": [
            "Agent",
            "Agent Manager",
            "HD Customer",
            "HD Customer Manager",
        ],
        "System Manager": [
            "Agent",
            "Agent Manager",
            "System Manager",
            "HD Customer",
            "HD Customer Manager",
        ],
    },
    "after_accept": "helpdesk.helpdesk.hooks.user_invitation.after_accept",
    "extra_invite_params": ["customer", "contact"],
}

studio_app_boot = {"helpdesk": "helpdesk.helpdesk.hooks.studio_app.get_boot"}
update_website_context = "helpdesk.helpdesk.hooks.studio_app.update_website_context"
# //// Neoffice — upstream v16.4.0's `get_website_user_home_page` (an agent lands on /helpdesk) is not registered. Frappe
# //// asks ONE method, the last installed app's (website/utils.py, `home_page_method[-1]`): with this app installed after
# //// neoffice_theme, the theme's answer was never read, and a customer without a desk was sent back to /login in a loop on
# //// a site with no home page (neoffice-maintenance#2122). Our agents hold the desk. Contract in NEOFFICE_FORK_MARKERS.md.

doc_events = {
    # //// Neoffice — the knowledge base and the wiki used to ignore each other
    # //// entirely (grep -ri wiki over this repo returned nothing), so the same
    # //// answer got written twice or lost. Mirrored both ways, but inside ONE
    # //// dedicated wiki space: the wiki also holds company knowledge, and a
    # //// helpdesk article is public on the customer portal. Off by default.
    # //// See kb_wiki_mirror.py.
    "HD Article": {
        "on_update": "helpdesk.kb_wiki_mirror.article_to_wiki",
    },
    "Wiki Document": {
        "on_update": "helpdesk.kb_wiki_mirror.wiki_to_article",
    },
    # //// Neoffice — a Contact is nearly always attached to its Customer AFTER being
    # //// created, so this runs on update (insert included). Upstream v1.31.0 dropped its
    # //// own Contact hook; membership is now a child table of HD Customer, which
    # //// overrides/customer.py fills from the ERP link. See link_contact_to_hd_customer.
    # //// Neoffice — and a Contact deleted leaves the HD Customers it belonged to: the membership row
    # //// (HD Customer Member, a Link to Contact) refused the deletion, and with it the deletion of
    # //// any ERP Customer with a contact. See drop_contact_from_hd_customers.
    "Contact": {
        "on_update": "helpdesk.overrides.customer.link_contact_to_hd_customer",
        "on_trash": "helpdesk.overrides.customer.drop_contact_from_hd_customers",
    },
    "Assignment Rule": {
        "on_trash": "helpdesk.extends.assignment_rule.on_assignment_rule_trash",
        "validate": "helpdesk.extends.assignment_rule.on_assignment_rule_validate",
    },
    "Customer": {
        # //// Neoffice — HD Customer mirrors ERPNext's Customer; without this the
        # //// helpdesk Customers screen is empty on an instance that runs both, and the
        # //// portal shows a contact only the tickets they raised themselves (the
        # //// permission query filters on customer). Upstream's two-way integration
        # //// (off unless ERPNext HD Settings is enabled) is listed first and wins when
        # //// on: our handler steps aside then. See overrides/customer.py.
        "after_insert": [
            "helpdesk.integrations.erpnext.customer.after_insert",
            "helpdesk.overrides.customer.sync_to_hd_customer",
        ],
        "on_update": [
            "helpdesk.integrations.erpnext.customer.on_update",
            "helpdesk.overrides.customer.sync_to_hd_customer",
        ],
        "before_rename": "helpdesk.integrations.erpnext.customer.before_rename",
        "after_rename": "helpdesk.integrations.erpnext.customer.after_rename",
        "on_trash": "helpdesk.integrations.erpnext.customer.on_trash",
    },
    "User Permission": {
        "before_validate": "helpdesk.integrations.erpnext.user_permission.before_validate",
        "after_insert": "helpdesk.integrations.erpnext.user_permission.after_insert",
        "on_update": "helpdesk.integrations.erpnext.user_permission.on_update",
        "on_trash": "helpdesk.integrations.erpnext.user_permission.on_trash",
    },
    "DocShare": {
        "before_validate": "helpdesk.integrations.erpnext.doc_share.before_validate",
        "after_insert": "helpdesk.integrations.erpnext.doc_share.after_insert",
        "on_update": "helpdesk.integrations.erpnext.doc_share.on_update",
        "on_trash": "helpdesk.integrations.erpnext.doc_share.on_trash",
    },
    "Notification Log": {
        "before_insert": "helpdesk.extends.notification_log.before_insert",
    },
    # only fires when the whatsapp app is installed
    "WA Message": {
        "before_insert": [
            "helpdesk.integrations.whatsapp.incoming.before_insert",
            "helpdesk.integrations.whatsapp.outgoing.before_insert",
        ],
        "validate": "helpdesk.integrations.whatsapp.outgoing.validate",
        "on_submit": "helpdesk.integrations.whatsapp.outgoing.on_submit",
        "before_submit": "helpdesk.integrations.whatsapp.incoming.before_submit",
        "after_insert": "helpdesk.integrations.whatsapp.incoming.after_insert",
    },
    "WA Settings": {
        "validate": "helpdesk.integrations.whatsapp.messages.validate_button_titles",
    },
    "WA Profile": {
        "validate": "helpdesk.integrations.whatsapp.account.keep_tickets_off_profiles",
    },
    "WA Log": {
        "after_insert": "helpdesk.integrations.whatsapp.incoming.after_status_log",
    },
    "HD Ticket": {
        "on_trash": "helpdesk.integrations.whatsapp.incoming.delete_thread",
    },
    "Communication": {
        "before_insert": "helpdesk.extends.communication.before_insert",
    },
    "Comment": {
        "before_insert": "helpdesk.extends.comment.before_insert",
        "validate": "helpdesk.extends.comment.validate",
        "on_trash": "helpdesk.extends.comment.on_trash",
    },
    "ToDo": {
        "on_update": "helpdesk.helpdesk.doctype.hd_ticket.hd_ticket.publish_assignment_update",
    },
}

standard_queries = {
    "HD Article Category": "helpdesk.api.knowledge_base.search_categories",
}

# For List View
permission_query_conditions = {
    "HD Ticket": "helpdesk.helpdesk.doctype.hd_ticket.hd_ticket.permission_query",
    "HD Article": "helpdesk.helpdesk.doctype.hd_article.hd_article.permission_query",
    "HD Article Category": "helpdesk.helpdesk.doctype.hd_article_category.hd_article_category.permission_query",
    "HD Saved Reply": "helpdesk.helpdesk.doctype.hd_saved_reply.hd_saved_reply.permission_query",
    "HD Customer": "helpdesk.helpdesk.doctype.hd_customer.hd_customer.permission_query",
    "WA Message": "helpdesk.integrations.whatsapp.permissions.permission_query",
}


has_permission = {
    "HD Agent": "helpdesk.helpdesk.doctype.hd_agent.hd_agent.has_permission",
    "HD Ticket": "helpdesk.helpdesk.doctype.hd_ticket.hd_ticket.has_permission",
    "HD Article": "helpdesk.helpdesk.doctype.hd_article.hd_article.has_permission",
    "HD Article Category": "helpdesk.helpdesk.doctype.hd_article_category.hd_article_category.has_permission",
    "HD Saved Reply": "helpdesk.helpdesk.doctype.hd_saved_reply.hd_saved_reply.has_permission",
    "HD Customer": "helpdesk.helpdesk.doctype.hd_customer.hd_customer.has_permission",
    "Comment": "helpdesk.extends.comment.has_permission",
    "WA Message": "helpdesk.integrations.whatsapp.permissions.has_permission",
}

override_whitelisted_methods = {
    "frappe.realtime.has_permission": "helpdesk.overrides.realtime.has_permission",
    "frappe.realtime.can_subscribe_doc": "helpdesk.overrides.realtime.can_subscribe_doc",
    "frappe.desk.form.activity.get_activity_timeline": "helpdesk.overrides.activity.get_activity_timeline",
    "frappe.desk.form.activity.get_more_email_activities": "helpdesk.overrides.activity.get_more_email_activities",
    "frappe.desk.form.load.getdoc": "helpdesk.overrides.activity.getdoc",
    "frappe.desk.form.load.getdoctype": "helpdesk.overrides.activity.getdoctype",
    "frappe.desk.form.load.get_docinfo": "helpdesk.overrides.activity.get_docinfo",
    "frappe.desk.form.load.get_communications": "helpdesk.overrides.activity.get_communications",
    # //// Neoffice — upstream v16.4.0's override of `frappe.core.doctype.communication.email.make` is not registered: it only
    # //// refuses an e-mail on a WhatsApp ticket, which needs the frappe/whatsapp app we do not install (`Communication`
    # //// before_insert, above, refuses it too), and one override wins per method: it took the place of neoffice_theme's, which
    # //// says why outgoing mail is switched off. To put back the day that app is installed. Contract in NEOFFICE_FORK_MARKERS.md.
}

# The article search index; frappe.clear_cache() would otherwise empty it until the next rebuild
persistent_cache_keys = ["search_doc:*", "search_doc_sections:*"]

notification_skip_email_types = [
    "Reaction",
    "Ticket Reopened",
]


# DocType Class
# ---------------
# Override standard doctype classes
override_doctype_class = {
    "Email Account": "helpdesk.overrides.email_account.CustomEmailAccount",
    "Assignment Rule": "helpdesk.overrides.assignment_rule.HelpdeskAssignmentRule",
    "User Invitation": "helpdesk.overrides.user_invitation.HelpdeskUserInvitation",
}

ignore_links_on_delete = [
    "HD Notification",
    "HD Ticket Comment",
]

# setup wizard
# setup_wizard_requires = "assets/helpdesk/js/setup_wizard.js"
# setup_wizard_stages = "helpdesk.setup.setup_wizard.get_setup_stages"
setup_wizard_success = "helpdesk.setup.setup_wizard.setup_complete"
setup_wizard_auto_complete = True


# Testing
# ---------------

before_tests = "helpdesk.test_utils.before_tests"
auth_hooks = ["helpdesk.auth.authenticate"]

# //// Neoffice — the feedback form a customer is sent by e-mail when a ticket closes (HD Ticket, /ticket-feedback/new)
# //// stays open while the website is in maintenance (Website Profile maintenance_mode, an instance without a showcase
# //// site); the helpdesk itself is an app mounted by a route rule, open by itself. Read by
# //// frappe/website/path_resolver.py (website_route_stays_open, neoffice-maintenance#2171).
website_maintenance_open_routes = ["ticket-feedback"]
