# //// Neoffice — added file (no upstream equivalent).
# ////
# //// From 24.09 to 26.10.2026 our mirror wrote « HD Customer » in the Links of every Contact of a Customer. Upstream's
# //// move_contact_dynamic_link_to_hd_customer (v1.31.0) then COPIED those links into the members of the HD Customer
# //// and left them on the contact. Nothing reads them any more, and the person who opens a contact sees their
# //// customer twice, once under a name that means nothing to them (28.12.2026: 1 606 contacts on one instance).
# ////
# //// Only a link whose contact IS a member of that HD Customer goes: one that was not copied is still the only trace.

import frappe

BATCH = 500


def execute():
    if not frappe.db.exists("DocType", "HD Customer Member"):
        return
    names = [
        row[0]
        for row in frappe.db.sql(
            """
            SELECT dl.name
            FROM `tabDynamic Link` dl
            JOIN `tabHD Customer Member` m
              ON m.parent = dl.link_name
             AND m.parenttype = 'HD Customer'
             AND m.contact_name = dl.parent
            WHERE dl.link_doctype = 'HD Customer'
              AND dl.parenttype = 'Contact'
              AND dl.parentfield = 'links'
            GROUP BY dl.name
            """
        )
    ]
    # By name, a batch at a time: a wide delete on this table holds every form that shows an address or a contact.
    for start in range(0, len(names), BATCH):
        frappe.db.delete("Dynamic Link", {"name": ["in", names[start : start + BATCH]]})
    if names:
        frappe.clear_cache(doctype="Contact")
    print(f"helpdesk: {len(names)} old helpdesk links taken off the contacts")
