# //// Neoffice — added file (no upstream equivalent): the patch that takes the old « HD Customer » links off the contacts.

import frappe
from frappe.tests.utils import FrappeTestCase

from helpdesk.patches.contacts_drop_their_old_helpdesk_link import execute
from helpdesk.test_utils import add_contact_in_customer, create_contact, create_customer

MEMBER = "zz-old-link-member@example.com"
STRANGER = "zz-old-link-stranger@example.com"


class TestContactsDropTheirOldHelpdeskLink(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        customer = create_customer("ZZ Old Link SA")
        self.customer = customer.name
        self.member = self._contact(MEMBER)
        self.stranger = self._contact(STRANGER)
        add_contact_in_customer(customer, self.member)

    def _contact(self, email):
        """A contact with the link as the mirror wrote it, beside another one of its own."""
        contact = create_contact(email.split("@")[0], email, user=False)["contact"]
        doc = frappe.get_doc("Contact", contact)
        doc.append("links", {"link_doctype": "HD Customer", "link_name": self.customer})
        doc.append("links", {"link_doctype": "User", "link_name": "Administrator"})
        doc.save(ignore_permissions=True)
        return contact

    def _links(self, contact):
        return sorted(
            link.link_doctype for link in frappe.get_doc("Contact", contact).links
        )

    def test_the_link_of_a_member_goes_and_the_others_stay(self):
        self.assertEqual(self._links(self.member), ["HD Customer", "User"])
        execute()
        self.assertEqual(self._links(self.member), ["User"])
        self.assertTrue(
            frappe.db.exists(
                "HD Customer Member",
                {"parent": self.customer, "contact_name": self.member},
            )
        )

    def test_a_link_that_was_never_copied_stays(self):
        execute()
        self.assertEqual(self._links(self.stranger), ["HD Customer", "User"])

    def test_playing_it_twice_changes_nothing_more(self):
        execute()
        execute()
        self.assertEqual(self._links(self.member), ["User"])
