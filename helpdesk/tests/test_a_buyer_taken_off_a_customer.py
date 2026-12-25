# //// Neoffice — added file (no upstream equivalent). A buyer the merchant takes off the portal users of an ERPNext
# //// Customer (neoffice_theme/users.py) no longer reads the tickets of that company: the mirror keeps the contact as a
# //// member, and a member who manages the customer reads every ticket of it.

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe.tests.held_commits import hold_commits
from frappe.tests.roles import as_role, make_persona
from frappe.tests.utils import FrappeTestCase

from helpdesk.helpdesk.doctype.hd_ticket.api import new
from helpdesk.test_utils import (
    add_contact_in_customer,
    create_contact,
    create_customer,
    make_ticket,
)
from helpdesk.utils import get_customers

BUYER = "zz-hd-taken-off@example.com"
SECOND = "zz-hd-taken-off-at-home@example.com"  # the same person: another address of the same contact
COLLEAGUE = "zz-hd-kept@example.com"
FIELD = "neo_portal_taken_back"


class TestABuyerTakenOffACustomer(FrappeTestCase):
    @classmethod
    def setUpClass(cls):
        if "erpnext" in frappe.get_installed_apps():
            # neoffice_theme's: this site may have no theme. Before the scenery: a column added commits
            if not frappe.get_meta("Customer").has_field(FIELD):
                create_custom_fields(
                    {
                        "Customer": [
                            {
                                "fieldname": FIELD,
                                "fieldtype": "Small Text",
                                "label": "Taken off",
                            }
                        ]
                    }
                )
                cls.addClassCleanup(
                    frappe.delete_doc, "Custom Field", f"Customer-{FIELD}", force=True
                )
        super().setUpClass()

    def setUp(self):
        if "erpnext" not in frappe.get_installed_apps():
            self.skipTest("ERPNext is not installed")
        frappe.set_user("Administrator")
        # For each test: whatever one of them commits is not there for the next
        self.addCleanup(hold_commits().release)
        self.addCleanup(frappe.set_user, "Administrator")
        self.contacts = {
            buyer: create_contact(buyer.split("@")[0], buyer)["contact"]
            for buyer in (BUYER, COLLEAGUE)
        }
        self.company, self.mirror, self.ticket = self.a_company_with_a_ticket("Company")

    def a_company_with_a_ticket(self, which):
        name = f"ZZ HD Taken Off {which} {frappe.generate_hash(length=6)}"
        company = (
            frappe.get_doc(
                {
                    "doctype": "Customer",
                    "customer_name": name,
                    "customer_type": "Company",
                }
            )
            .insert(ignore_permissions=True)
            .name
        )
        mirror = frappe.db.get_value("HD Customer", {"erpnext_customer": company})
        if not mirror:
            mirror = create_customer(name).name
            frappe.db.set_value("HD Customer", mirror, "erpnext_customer", company)
        for contact in self.contacts.values():
            add_contact_in_customer(
                frappe.get_doc("HD Customer", mirror), contact, is_manager=True
            )
        ticket = make_ticket(subject=f"{which} of the company", customer=mirror)
        frappe.db.set_value("HD Ticket", ticket.name, "customer", mirror)
        return company, mirror, ticket.name

    def take_off_the_buyer(self):
        """What neoffice_theme writes when the merchant removes the row (its own tests hold that part)."""
        frappe.db.set_value("Customer", self.company, FIELD, BUYER)
        frappe.clear_document_cache("Customer", self.company)

    def reads(self, user, ticket=None, mirror=None):
        """What the portal answers: the customers, the list of the tickets, the ticket itself, the customer's record."""
        ticket, mirror = ticket or self.ticket, mirror or self.mirror
        with as_role(user):
            listed = frappe.get_list(
                "HD Ticket", filters={"name": ticket}, pluck="name"
            )
            return (
                mirror in get_customers(),
                bool(listed),
                bool(
                    frappe.has_permission(
                        "HD Ticket", "read", doc=frappe.get_doc("HD Ticket", ticket)
                    )
                ),
                bool(
                    frappe.has_permission(
                        "HD Customer", "read", doc=frappe.get_doc("HD Customer", mirror)
                    )
                ),
            )

    def test_the_tickets_of_the_company_close(self):
        self.assertEqual(self.reads(BUYER), (True, True, True, True))
        self.take_off_the_buyer()
        self.assertEqual(self.reads(BUYER), (False, False, False, False))

    def test_another_address_of_the_same_person_closes_too(self):
        if "neoffice_theme" not in frappe.get_installed_apps():
            self.skipTest("the theme knows the person by the contact")
        contact = frappe.get_doc("Contact", self.contacts[BUYER])
        contact.append("email_ids", {"email_id": SECOND})
        contact.append("links", {"link_doctype": "Customer", "link_name": self.company})
        contact.save(ignore_permissions=True)
        make_persona("portal_customer", email=SECOND)
        frappe.db.set_value("Contact", contact.name, "email_id", SECOND)
        self.assertIn(self.mirror, get_customers(contact=contact.name, user=SECOND))
        self.take_off_the_buyer()
        self.assertNotIn(self.mirror, get_customers(contact=contact.name, user=SECOND))

    def test_the_other_customer_of_the_buyer_stays(self):
        _other, mirror, ticket = self.a_company_with_a_ticket("Other")
        self.take_off_the_buyer()
        self.assertEqual(self.reads(BUYER, ticket, mirror), (True, True, True, True))

    def test_a_colleague_nobody_took_off_loses_nothing(self):
        self.take_off_the_buyer()
        self.assertEqual(self.reads(COLLEAGUE), (True, True, True, True))

    def test_a_ticket_they_open_afterwards_is_not_the_company_s(self):
        """Filed under the company, their ticket and its answers went to the colleagues who manage it."""
        frappe.db.set_single_value("HD Settings", "auto_set_customer_from_contact", 1)
        with as_role(BUYER):
            before = new({"subject": "Before", "description": "A question"})
        self.assertEqual(before["customer"], self.mirror)
        self.take_off_the_buyer()
        with as_role(BUYER):
            after = new({"subject": "After", "description": "A question"})
            with self.assertRaises(frappe.ValidationError):
                new(
                    {
                        "subject": "Forged",
                        "description": "A question",
                        "customer": self.mirror,
                    }
                )
        self.assertFalse(after["customer"])

    def test_the_support_still_sees_whom_the_contact_belongs_to(self):
        """Taken off the portal, the person is still a contact of the company for the agents."""
        self.take_off_the_buyer()
        self.assertIn(self.mirror, get_customers(contact=self.contacts[BUYER]))
