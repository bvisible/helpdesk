# //// Neoffice — added file (no upstream equivalent). Upstream's "Mark as spam" deletes the ticket after holding the mail its
# //// inboxes received. On a site whose Helpdesk has no inbox (every ticket comes from the portal), it deleted the ticket and held
# //// nothing: the message was on no ticket and in no list. To drop once upstream refuses it itself.
from unittest.mock import patch

import frappe
from frappe.tests import IntegrationTestCase

from helpdesk.api.suspended_email import mark_ticket_as_spam
from helpdesk.test_utils import make_agent_manager, make_ticket


class TestSpamNeedsAnInbox(IntegrationTestCase):
    def test_a_ticket_is_kept_when_no_inbox_can_hold_its_message(self):
        ticket = make_ticket()
        message = frappe.get_doc(
            {
                "doctype": "Communication",
                "communication_medium": "Email",
                "sent_or_received": "Received",
                "sender": ticket.raised_by,
                "content": "Written on the portal",
                "reference_doctype": "HD Ticket",
                "reference_name": ticket.name,
            }
        ).insert(ignore_permissions=True)
        with (
            self.set_user(make_agent_manager()),
            patch("helpdesk.api.suspended_email.get_helpdesk_inboxes", return_value=[]),
            self.assertRaisesRegex(frappe.ValidationError, "no received emails"),
        ):
            mark_ticket_as_spam(ticket.name)
        self.assertTrue(frappe.db.exists("HD Ticket", ticket.name))
        self.assertEqual(
            frappe.db.get_value("Communication", message.name, "reference_name"),
            ticket.name,
        )
