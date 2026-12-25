# //// Neoffice — added file (no upstream equivalent): two hooks of upstream v16.4.0 are not registered in our fork.
import frappe
from frappe.tests import IntegrationTestCase

from helpdesk.helpdesk.doctype.hd_settings.helpers import KNOWLEDGE_BASE_HOME
from helpdesk.utils import CUSTOMER_PORTAL_ROOT

EMAIL_MAKE = "frappe.core.doctype.communication.email.make"


class TestTheSitesOwnHooksStay(IntegrationTestCase):
    """Frappe keeps one method per hook, the last installed app's: this app must not take the place of the site's own."""

    def test_the_home_page_of_a_website_user_is_not_ours_to_answer(self) -> None:
        self.assertEqual(
            frappe.get_hooks("get_website_user_home_page", app_name="helpdesk"), []
        )

    def test_the_send_dialog_keeps_the_sites_own_method(self) -> None:
        overrides = frappe.get_hooks("override_whitelisted_methods", app_name="helpdesk")
        self.assertNotIn(EMAIL_MAKE, overrides)
        # the other overrides of this app are read by the same call, so an empty answer would prove nothing
        self.assertIn("frappe.desk.form.load.getdoctype", overrides)

    def test_the_customers_ticket_link_is_the_sites_own_support_page(self) -> None:
        """The e-mails name /helpdesk/my-tickets/<ticket>, which neoffice_theme sends to /my-requests, inside the site."""
        ticket = frappe.new_doc("HD Ticket")
        ticket.name = "0184"
        self.assertTrue(ticket.portal_uri.endswith("/helpdesk/my-tickets/0184"))
        sources = [
            rule["source"]
            for rule in frappe.get_hooks("website_redirects", app_name="helpdesk")
        ]
        self.assertEqual(
            [s for s in sources if s.startswith("/helpdesk/my-tickets")], []
        )

    def test_an_invited_customer_lands_on_the_sites_own_support_page(self) -> None:
        """/helpdesk is the address neoffice_theme sends a customer on from, to /my-requests; the articles keep their own home."""
        self.assertEqual(CUSTOMER_PORTAL_ROOT, "/helpdesk")
        self.assertEqual(KNOWLEDGE_BASE_HOME, "/help")
