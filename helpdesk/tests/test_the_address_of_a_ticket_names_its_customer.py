# //// Neoffice — added file (no upstream equivalent). The customer a ticket gets when it is born, from the address it was
# //// written from: any address of a contact, and nobody's when the address is at two customers.

import frappe
from frappe.tests.held_commits import HeldCommits
from frappe.tests.roles import as_role
from frappe.tests.utils import FrappeTestCase

from helpdesk.helpdesk.doctype.hd_ticket.api import new
from helpdesk.test_utils import (
    add_contact_in_customer,
    create_contact,
    create_customer,
    make_ticket,
)

WORK = "essais+hd-sender-work@neoemail.ch"
HOME = "essais+hd-sender-home@neoemail.ch"


class TestTheAddressOfATicketNamesItsCustomer(HeldCommits, FrappeTestCase):
    def setUp(self):
        frappe.db.set_single_value("HD Settings", "auto_set_customer_from_contact", 1)
        self.bakery, self.garage = (
            create_customer(f"ZZ HD Sender {which}").name
            for which in ("Bakery", "Garage")
        )

    def a_contact(self, name, customer, *addresses):
        contact = frappe.get_doc({"doctype": "Contact", "first_name": name})
        for i, address in enumerate(addresses):
            contact.append("email_ids", {"email_id": address, "is_primary": i == 0})
        contact.insert(ignore_permissions=True)
        add_contact_in_customer(frappe.get_doc("HD Customer", customer), contact.name)
        return contact.name

    def written_from(self, address, **more):
        """As the mailbox makes one."""
        ticket = make_ticket(
            subject="The invoice no longer leaves", raised_by=address, **more
        )
        return ticket.contact, ticket.customer

    def made_of_what_they_wrote(self, address, by):
        """As the team makes one of a message of the website, or the shop's assistant of a conversation."""
        ticket = make_ticket(
            subject="The shutter is stuck", raised_by=address, save=False
        )
        ticket.update({"via_customer_portal": 1, "source": "Portal"})
        ticket.flags.nobody_to_ask = True
        with as_role(by):
            ticket.insert(ignore_permissions=True)
        return ticket.contact, ticket.customer

    def test_the_main_address_of_a_contact(self):
        contact = self.a_contact("ZZ Marie", self.bakery, WORK, HOME)
        self.assertEqual(self.written_from(WORK), (contact, self.bakery))

    def test_another_address_of_the_same_contact(self):
        contact = self.a_contact("ZZ Marie", self.bakery, WORK, HOME)
        self.assertEqual(self.written_from(HOME), (contact, self.bakery))

    def test_an_address_two_customers_share_names_neither(self):
        """An accountant has a contact at each of the companies they work for: which one it is about is for the agent."""
        self.a_contact("ZZ Marie", self.bakery, WORK)
        self.a_contact("ZZ Marie at the garage", self.garage, WORK)
        contact, customer = self.written_from(WORK)
        self.assertTrue(contact)
        self.assertFalse(customer)

    def test_on_the_portal_the_customer_is_the_one_of_who_is_signed_in(self):
        """Nobody chooses for them there: the address two customers share leaves the ticket to their contact's own."""
        self.a_contact("ZZ Marie", self.bakery, WORK)
        self.a_contact("ZZ Marie at the garage", self.garage, WORK)
        portal = (
            {"source": "Portal"}
            if frappe.get_meta("HD Ticket").has_field("source")
            else {"via_customer_portal": 1}
        )
        contact, customer = self.written_from(WORK, **portal)
        self.assertTrue(contact)
        self.assertIn(customer, (self.bakery, self.garage))

    def test_on_the_portal_a_contact_of_two_customers_is_asked_which_one(self):
        contact = create_contact("ZZ Marie", WORK)["contact"]
        for customer in (self.bakery, self.garage):
            add_contact_in_customer(frappe.get_doc("HD Customer", customer), contact)
        self.addCleanup(frappe.set_user, "Administrator")
        frappe.set_user(WORK)
        asked = {
            "subject": "The invoice no longer leaves",
            "description": "Since this morning",
        }
        with self.assertRaises(frappe.ValidationError):
            new(dict(asked))
        self.assertEqual(new({**asked, "customer": self.garage}).customer, self.garage)

    def test_a_request_nobody_can_be_asked_about_is_made_and_the_agent_chooses(self):
        contact = create_contact("ZZ Marie", WORK)["contact"]
        for customer in (self.bakery, self.garage):
            add_contact_in_customer(frappe.get_doc("HD Customer", customer), contact)
        # who clicks at the office is no agent; at the shop it is the person themselves, signed in
        for by in ("sales_user", WORK):
            with self.subTest(by=by):
                self.assertEqual(
                    self.made_of_what_they_wrote(WORK, by), (contact, None)
                )

    def test_a_request_from_an_address_two_customers_share_names_neither(self):
        self.a_contact("ZZ Marie", self.bakery, WORK)
        self.a_contact("ZZ Marie at the garage", self.garage, WORK)
        contact, customer = self.made_of_what_they_wrote(WORK, "sales_user")
        self.assertTrue(contact)
        self.assertFalse(customer)

    def test_a_request_of_a_contact_of_one_customer_still_names_it(self):
        contact = self.a_contact("ZZ Marie", self.bakery, WORK)
        self.assertEqual(
            self.made_of_what_they_wrote(WORK, "sales_user"), (contact, self.bakery)
        )

    def test_two_contacts_of_one_customer_still_name_it(self):
        self.a_contact("ZZ Marie", self.bakery, WORK)
        self.a_contact("ZZ Marie again", self.bakery, WORK)
        self.assertEqual(self.written_from(WORK)[1], self.bakery)

    def test_a_contact_chosen_for_the_ticket_names_their_own(self):
        self.a_contact("ZZ Marie", self.bakery, WORK)
        chosen = self.a_contact("ZZ Marie at the garage", self.garage, WORK)
        self.assertEqual(self.written_from(WORK, contact=chosen), (chosen, self.garage))
