# //// Neoffice — added file (no upstream equivalent): Frappe dates an assignment of today when no date is given; a ticket
# //// showed as late among its agent's tasks the next morning (HD Ticket.assign_agent, neoffice_theme `tasks`).
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from helpdesk.test_utils import create_agent, make_ticket

AGENT = "essais+ticket-agent@neoemail.ch"


class TestAnAssignedTicketHasNoDueDateNobodyGave(FrappeTestCase):
    def setUp(self):
        # Frappe's ToDo is dated of today when nobody says a day; the theme takes that default off, and this test also
        # runs on a site without the theme.
        no_default = patch.object(frappe.get_meta("ToDo").get_field("date"), "default", None)
        no_default.start()
        self.addCleanup(frappe.local.new_doc_templates.pop, "ToDo", None)
        self.addCleanup(no_default.stop)
        frappe.local.new_doc_templates.pop("ToDo", None)

    def test_the_assignment_is_without_a_date(self):
        create_agent(AGENT)
        ticket = make_ticket()
        with patch("frappe.sendmail"):
            ticket.assign_agent(AGENT)
        dates = frappe.get_all(
            "ToDo",
            filters={
                "reference_type": "HD Ticket",
                "reference_name": str(ticket.name),
                "allocated_to": AGENT,
            },
            pluck="date",
        )
        self.assertEqual(dates, [None])
