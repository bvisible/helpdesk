# //// Neoffice — added file (no upstream equivalent): Frappe dates an assignment of today when no date is given; a ticket
# //// showed as late among its agent's tasks the next morning (HD Ticket.assign_agent, neoffice_theme `tasks`).
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from helpdesk.test_utils import create_agent, make_ticket

AGENT = "essais+ticket-agent@neoemail.ch"


class TestAnAssignedTicketHasNoDueDateNobodyGave(FrappeTestCase):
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
