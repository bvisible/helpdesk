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
from frappe.desk.form import assign_to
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
SHOW_THE_ASSIGNMENT = """
const { assignmentSentence } = await import(process.argv[1]);
const [text, subtype, words] = JSON.parse(process.argv[2]);
const translate = (message, args) => (words[message] ?? message).replace(/{(\\d+)}/g, (_match, i) => args[i]);
process.stdout.write(JSON.stringify(assignmentSentence(text, subtype, translate)));
"""
# the words of the French catalogue for the sentences of neoffice_theme and of frappe, which this app does not hold
ASSIGNMENTS = {
    "{0} gave {1} this task: {2}": "{0} a confié cette tâche à {1} : {2}",
    "{0} assigned {1}: {2}": "{0} a assigné {1}: {2}",
    "Assignment of {0} removed by {1}": "Affectation de {0} supprimée par {1}",
    "Assignment for {0} {1}": "Affectation pour {0} {1}",
}
# the formats of three languages, as the locales of dayjs give them, and the labels the rail writes with them
LANGUAGES = {
    "en": {"LT": "h:mm A", "LL": "MMMM D, YYYY"},
    "fr": {"LT": "HH:mm", "LL": "D MMMM YYYY"},
    "de": {"LT": "HH:mm", "LL": "D. MMMM YYYY"},
}
FIND_THE_DATES = """
const { shortDates } = await import(process.argv[1]);
const [formats, labels] = JSON.parse(process.argv[2]);
const { aMoment, aDay, ...written } = shortDates(formats ?? undefined);
const found = labels.map((label) => (label.match(aDay) ?? label.match(aMoment) ?? []).slice(1));
process.stdout.write(JSON.stringify({ written, found }));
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


def run_by_node(script, rule, given):
    """What a rule of the screen, a file without an import, answers."""
    command = ["--input-type=module", "-e", script, rule.as_uri(), json.dumps(given)]
    return subprocess.run(
        [shutil.which("node"), *command], capture_output=True, text=True, check=True
    ).stdout


def shown(text, author, verbs):
    """The text as the feed shows it."""
    rule = TIMELINE / "tagSentence.js"
    return run_by_node(RUN_THE_FEEDS_RULE, rule, [text, author, verbs])


def assignment(text, subtype="assigned", words=ASSIGNMENTS):
    """The words the feed shows for a row of assignment, and the names it puts in bold."""
    rule = TIMELINE / "assignmentSentence.js"
    said = json.loads(run_by_node(SHOW_THE_ASSIGNMENT, rule, [text, subtype, words]))
    return said["text"], said["people"]


def short_dates(language, *labels):
    """How the rail of the Analytics tab writes a date in a language, and what it finds back in a label."""
    given = [LANGUAGES[language], labels]
    return json.loads(run_by_node(FIND_THE_DATES, SRC / "shortDates.js", given))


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

    def test_who_gave_the_ticket_is_said_in_the_readers_words(self):
        """The row keeps the words of whoever gave the work: a French agent read "gave … this task"."""
        self.assertEqual(
            assignment("Ann Roe gave Bob Day this task: Assignment for HD Ticket 0385"),
            (
                "Ann Roe a confié cette tâche à Bob Day : Affectation pour HD Ticket 0385",
                ["Ann Roe", "Bob Day"],
            ),
        )
        self.assertEqual(
            assignment(
                "Assignment of Bob Day removed by Ann Roe", "assignment_completed"
            ),
            (
                "Affectation de Bob Day supprimée par Ann Roe",
                ["Bob Day", "Ann Roe"],
            ),
        )
        # a title is the text of a person, a sentence of ours quoted in it included
        self.assertEqual(
            assignment("Ann assigned Bob: Eve gave Al this task: Assignment for later"),
            (
                "Ann a assigné Bob: Eve gave Al this task: Assignment for later",
                ["Ann", "Bob"],
            ),
        )

    def test_a_sentence_stored_in_another_language_is_shown_as_it_is(self):
        stored = "Ann Roe a confié cette tâche à Bob Day : Affectation pour HD Ticket 7"
        self.assertEqual(assignment(stored), (stored, []))
        liked = "Ann gave Bob this task: x"
        self.assertEqual(assignment(liked, "like"), (liked, []))

    def test_the_feed_knows_the_sentences_the_server_stores(self):
        """Given, then taken back: the server's own rows (the sentences of the site's ToDo, frappe's or neoffice_theme's)."""
        create_agent(AGENT_EMAIL)
        agent, name = frappe.db.get_value(
            "User", {"email": AGENT_EMAIL}, ["name", "full_name"]
        )
        ticket = make_ticket().name
        language, frappe.local.lang = frappe.local.lang, "en"
        self.addCleanup(setattr, frappe.local, "lang", language)
        given = {"doctype": "HD Ticket", "name": ticket}
        assign_to.add({**given, "assign_to": [agent]})
        assign_to.remove("HD Ticket", ticket, agent)
        # read by the agent: Frappe 16 hides these rows from whoever has the role of a customer, and Administrator has them all
        frappe.set_user(agent)
        feed = get_activity_timeline("HD Ticket", ticket, ["log"])["activities"]
        rows = [row["data"] for row in feed if "assign" in row["data"]["subtype"]]
        self.assertEqual(
            [row["subtype"] for row in rows], ["assigned", "assignment_completed"]
        )
        for row in rows:
            text, people = assignment(row["text"], row["subtype"], {})
            self.assertEqual(text, row["text"])
            self.assertTrue(people, row["text"])
        self.assertIn(name, assignment(rows[0]["text"], words={})[1])

    def test_the_feed_shows_an_assignment_by_that_rule(self):
        feed = (TIMELINE / "TicketTimeline.vue").read_text()
        self.assertIn(
            ':activity="withReadersAssignment(withTagNamesBold(activity))"', feed
        )
        self.assertRegex(
            feed,
            r"assignmentSentence\(\s*activity\.data\?\.text \?\? \"\",\s*activity\.data\?\.subtype,\s*__\s*\)",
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
        # no column of a calendar moves
        self.assertIn("weekStart: 0", locale)

    def test_the_rail_writes_a_date_in_the_order_of_the_language(self):
        english = {"day": "MMM D", "dayAndYear": "MMM D, YYYY"}
        self.assertEqual(
            short_dates("en")["written"], {**english, "time": "h:mm a", "comma": ", "}
        )
        for language, day in (("fr", "D MMM"), ("de", "D. MMM")):
            self.assertEqual(
                short_dates(language)["written"],
                {
                    "day": day,
                    "dayAndYear": f"{day} YYYY",
                    "time": "HH:mm",
                    "comma": " ",
                },
            )

    def test_the_rail_finds_the_date_of_a_label_back(self):
        """A label drops the day the one before it said: the rail looks for it in the text it wrote."""
        french = short_dates(
            "fr", "échéance 28 déc. 18:00", "2 mai 2025 09:05", "26 déc.", "en attente"
        )
        self.assertEqual(
            french["found"],
            [
                ["échéance ", "28 déc.", None, "18:00"],
                ["", "2 mai", "2025", "09:05"],
                ["26 déc.", None],
                [],
            ],
        )
        german = short_dates("de", "seit 3. Dez. 18:00")
        self.assertEqual(german["found"], [["seit ", "3. Dez.", None, "18:00"]])
        english = short_dates("en", "due Jul 17, 10:02 am", "Dec 26, 2025")
        self.assertEqual(
            english["found"], [["due ", "Jul 17", None, "10:02 am"], ["Dec 26", "2025"]]
        )

    def test_no_label_of_the_rail_keeps_the_english_order(self):
        rail = SRC / "components" / "ticket-agent" / "analytics" / "TicketTimeline.vue"
        written = [
            line.strip()
            for line in rail.read_text().splitlines()
            if re.search(r"MMM D|h:mm", line) and not line.strip().startswith("//")
            # compared with one another, never shown
            and not re.match(r"\s*(let previousDay|const day) = ", line)
        ]
        self.assertEqual(written, [])

    def test_the_buttons_of_the_editor_are_named_in_the_readers_words(self):
        """frappe-ui shows the name of an item as the tooltip of its button, in English: named() translates it."""
        source = (SRC / "components" / "editor" / "config.ts").read_text()
        toolbars = re.findall(
            r"export const (\w+Toolbar): MenuItem\[\] = (named\()?", source
        )
        names = ("fullToolbar", "ticketToolbar", "commentToolbar")
        self.assertEqual(dict(toolbars), dict.fromkeys(names, "named("))
        self.assertIn("=> readersToolbar(items, __);", source)
        package = Path(frappe.get_app_path("frappe")).parent / "ui" / "src"
        [path] = re.findall(r'"@framework/ui/(.+/readersToolbar\.js)"', source)
        self.assertTrue((package / path).is_file(), path)
