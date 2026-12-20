# //// Neoffice — added file (no upstream equivalent). The shell's search field (the « In Helpdesk » group, 20.12.2026)
# reads `helpdesk.api.search.search`: its results are permission-checked after the search; this keeps that gate.
from unittest.mock import patch

import frappe
from frappe.tests.roles import as_role
from frappe.tests.utils import FrappeTestCase

from helpdesk.search_sqlite import HelpdeskSearch
from helpdesk.test_utils import make_ticket

STRANGER = "search-gate-stranger@example.com"


def _rows(*names):
    return [
        {"doctype": "HD Ticket", "reference_ticket": name, "name": name}
        for name in names
    ]


class TestTheSearchDropsTheTicketsAPersonMayNotRead(FrappeTestCase):
    def setUp(self):
        mail = patch("frappe.sendmail")  # the acknowledgement of a ticket
        mail.start()
        self.addCleanup(mail.stop)
        self.strangers = make_ticket(
            subject="Search gate, a stranger's ticket", raised_by=STRANGER
        )
        self.addCleanup(frappe.delete_doc, "HD Ticket", self.strangers.name, force=True)
        self.customer = frappe.get_doc(
            {
                "doctype": "Customer",
                "customer_name": "Search gate customer",
                "customer_type": "Company",
            }
        ).insert(ignore_permissions=True)
        self.addCleanup(frappe.delete_doc, "Customer", self.customer.name, force=True)

    def test_a_portal_customer_keeps_its_own_ticket_and_loses_the_strangers(self):
        with as_role("portal_customer", customer=self.customer.name) as user:
            own = make_ticket(subject="Search gate, own ticket")
            self.addCleanup(frappe.delete_doc, "HD Ticket", own.name, force=True)
            kept = HelpdeskSearch()._drop_unpermitted(
                _rows(own.name, self.strangers.name)
            )
        self.assertEqual([r["name"] for r in kept], [own.name], user)

    def test_a_desk_account_that_is_no_agent_reads_none_of_them(self):
        with as_role("sales_user"):
            kept = HelpdeskSearch()._drop_unpermitted(_rows(self.strangers.name))
        self.assertEqual(kept, [])

    def test_a_visitor_reads_none_of_them(self):
        with as_role("Guest"):
            try:
                kept = HelpdeskSearch()._drop_unpermitted(_rows(self.strangers.name))
            except frappe.PermissionError:
                return
        self.assertEqual(kept, [])
