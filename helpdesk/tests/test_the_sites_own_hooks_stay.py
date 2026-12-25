# //// Neoffice — added file (no upstream equivalent): two hooks of upstream v16.4.0 are not registered in our fork.
import frappe
from frappe.tests import IntegrationTestCase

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
