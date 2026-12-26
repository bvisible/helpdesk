# //// Neoffice — added file (no upstream equivalent). A French agent read "added tag" and "5 minutes ago" on every row
# //// of a ticket: the sentence is stored in English, and nothing told dayjs which language to write.

import json
import re
import shutil
import subprocess
from html import unescape
from pathlib import Path

import frappe
from babel.messages.pofile import read_po
from frappe.desk.form.activity import get_activity_timeline
from frappe.tests.utils import FrappeTestCase

from helpdesk.api.tags import apply_tag, update_tags
from helpdesk.test_utils import create_agent, make_ticket

APP = Path(__file__).resolve().parents[2]
SRC = APP / "desk" / "src"
TIMELINE = SRC / "components" / "ticket-agent" / "timeline"
AGENT_EMAIL = "helpdesk-feed-language@example.com"
UI_FEED = "ui/src/components/ActivityTimeline/grouping.ts"
# what helpdesk writes in one row on Frappe 15; the rows of a site that moved to Frappe 16 keep it
SENTENCE = "added tags vip, print & removed tag old"
VERBS = {"added tag", "added tags", "removed tag", "removed tags"}
RUN_THE_FEEDS_RULE = """
const { tagSentence } = await import(process.argv[1]);
const [text, author, verbs] = JSON.parse(process.argv[2]);
process.stdout.write(tagSentence(text, author, verbs));
"""


def stored_rows(ticket):
    """What the server keeps of a ticket's tag changes: {comment type: [content]}."""
    rows = {}
    for row in frappe.get_all(
        "Comment",
        {
            "reference_doctype": "HD Ticket",
            "reference_name": ticket,
            "comment_type": ["in", ["Info", "Tag", "Tag Removed"]],
        },
        ["comment_type", "content"],
        order_by="creation",
    ):
        rows.setdefault(row.comment_type, []).append(unescape(row.content))
    return rows


def french_verbs():
    with (APP / "helpdesk" / "locale" / "fr.po").open("rb") as catalogue:
        return {
            message.id: message.string
            for message in read_po(catalogue)
            if message.id in VERBS and message.string and not message.fuzzy
        }


def shown(text, author, verbs):
    """The text as the feed shows it: its own rule, run by node."""
    rule = (TIMELINE / "tagSentence.js").as_uri()
    row = json.dumps([text, author, verbs])
    command = ["--input-type=module", "-e", RUN_THE_FEEDS_RULE, rule, row]
    return subprocess.run(
        [shutil.which("node"), *command], capture_output=True, text=True, check=True
    ).stdout


class TestTheTicketFeedSpeaksTheReadersLanguage(FrappeTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")

    def test_a_tag_put_on_or_taken_off_is_stored_as_the_feed_expects(self):
        """Frappe 15: helpdesk stores the English sentence, and its feed translates the verbs. Frappe 16: the framework
        stores the name of the tag alone, and the ui package writes the sentence from verbs it passes to translate()."""
        create_agent(AGENT_EMAIL)
        ticket = make_ticket().name
        apply_tag("HD Ticket", ticket, "old")
        frappe.db.delete(
            "Comment", {"reference_doctype": "HD Ticket", "reference_name": ticket}
        )
        # an account of Frappe 16 may be named otherwise than by its address
        frappe.set_user(frappe.db.get_value("User", {"email": AGENT_EMAIL}, "name"))
        update_tags(
            "HD Ticket",
            ticket,
            added=[{"name": "vip"}, {"name": "print"}],
            removed=["old"],
        )
        frappe.set_user("Administrator")
        rows = stored_rows(ticket)
        if "Info" in rows:
            self.assertEqual(rows, {"Info": [SENTENCE]})
        else:
            self.assertEqual(sorted(rows.pop("Tag")), ["print", "vip"])
            self.assertEqual(rows, {"Tag Removed": ["old"]})
            package = Path(frappe.get_app_path("frappe")).parent / UI_FEED
            source = package.read_text()
            table = re.search(r"const VERBS = \{(.*?)\};", source, re.S).group(1)
            self.assertEqual(set(re.findall(r'"([^"]+)"', table)), VERBS)
            self.assertIn("verb: translate(VERBS[", source)

    def test_a_sentence_of_the_database_is_shown_in_french(self):
        """On both versions, from the row to the words on the screen. The server puts the author's name before the
        sentence: a rule that wanted the verb first left every row in English."""
        ticket = make_ticket()
        ticket.add_comment("Info", SENTENCE)
        feed = get_activity_timeline("HD Ticket", ticket.name, ["log"])["activities"]
        [row] = [row for row in feed if SENTENCE in (row["data"].get("text") or "")]
        author = row["author"]["fullname"]
        self.assertEqual(
            shown(row["data"]["text"], author, french_verbs()),
            f"{author} a ajouté les étiquettes vip, print & a retiré l'étiquette old",
        )

    def test_the_name_of_a_tag_is_never_translated(self):
        verbs = dict.fromkeys(VERBS, "X")
        self.assertEqual(shown("added tag added tag y", None, verbs), "X added tag y")
        self.assertEqual(shown("Jo removed tags a, b", "Jo", verbs), "Jo X a, b")
        said = "Jo wrote: added tag y"
        self.assertEqual(shown(said, "Jo", verbs), said)

    def test_the_feed_uses_the_rule_with_the_four_verbs(self):
        feed = (TIMELINE / "TicketTimeline.vue").read_text()
        self.assertIn("tagSentence(text, activity.author?.fullname, tagVerbs())", feed)
        for verb in VERBS:
            self.assertIn(f'"{verb}": __("{verb}")', feed)
        self.assertEqual(set(french_verbs()), VERBS)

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
