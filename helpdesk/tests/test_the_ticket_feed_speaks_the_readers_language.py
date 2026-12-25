# //// Neoffice — added file (no upstream equivalent). A French agent read "added tag" and "5 minutes ago" on every row
# //// of a ticket: the sentence is stored in English, and nothing told dayjs which language to write.

import re
from pathlib import Path
from unittest.mock import MagicMock, patch

import frappe
from babel.messages.pofile import read_po
from frappe.tests.utils import FrappeTestCase

from helpdesk.api.tags import log_tag_activity

APP = Path(__file__).resolve().parents[2]
SRC = APP / "desk" / "src"
FEED = SRC / "components" / "ticket-agent" / "timeline" / "TicketTimeline.vue"


def stored_sentence(added, removed):
    """What the server writes in the database for one batch of tags."""
    ticket = MagicMock()
    with patch.object(frappe, "get_doc", return_value=ticket):
        log_tag_activity("HD Ticket", "1", added, removed)
    return ticket.add_comment.call_args.args[1]


class TestTheTicketFeedSpeaksTheReadersLanguage(FrappeTestCase):
    def test_each_verb_the_server_stores_is_shown_translated(self):
        feed = FEED.read_text()
        with (APP / "helpdesk" / "locale" / "fr.po").open("rb") as catalogue:
            french = {
                message.id: message.string
                for message in read_po(catalogue)
                if not message.fuzzy
            }
        for tags in (["vip"], ["vip", "print"]):
            sentence = stored_sentence(tags, tags)
            verbs = re.findall(r"(?:^| & )((?:added|removed) tags?)(?= )", sentence)
            self.assertEqual(len(verbs), 2, sentence)
            for verb in verbs:
                self.assertIn(f'"{verb}": __("{verb}")', feed)
                self.assertTrue(french.get(verb), f"no French for {verb!r}")

    def test_the_names_are_still_read_in_the_stored_sentence(self):
        """The feed finds the tags to darken in the English text: the sentence keeps its shape."""
        self.assertEqual(
            stored_sentence(["vip", "print"], ["old"]),
            "added tags vip, print & removed tag old",
        )

    def test_the_language_of_the_dates_is_set_before_the_first_screen(self):
        main = (SRC / "main.js").read_text()
        self.assertIn("setDateLocale(bootLang);", main)
        self.assertLess(
            main.index("setDateLocale(bootLang);"), main.index("createApp(App)")
        )
        locale = (SRC / "dateLocale.ts").read_text()
        for language in ("de", "fr", "it"):
            self.assertIn(f'import "dayjs/esm/locale/{language}";', locale)
        # the calendar of frappe-ui names its columns from Sunday
        self.assertIn("weekStart: 0", locale)
