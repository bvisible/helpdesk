# Copyright (c) 2021, Frappe Technologies and Contributors
# See license.txt
import frappe
from frappe.tests import IntegrationTestCase
from frappe.tests.roles import (  # //// Neoffice — the acts of the #531 tests are played by real roles
    as_role,
)
from frappe.tests.utils import FrappeTestCase, change_settings

from helpdesk.test_utils import make_article, make_article_category, unique_name

# //// Neoffice — `HD Article.wiki_document` is a Link to `Wiki Document`, added by
# //// this fork for the knowledge-base mirror (see kb_wiki_mirror.py). The test
# //// runner walks a doctype's Link fields to build its test records, and
# //// `get_modules` throws `DoesNotExistError: DocType Wiki Document not found` when
# //// the wiki app is not on the bench -- BEFORE a single test runs, so the whole
# //// helpdesk suite dies rather than one test failing.
# ////
# //// That is the normal state of many benches: helpdesk does not require wiki, the
# //// field is read-only, and the mirror is off by default.
# ////
# //// MODULE level, not the TestCase: frappe reads it as
# //// `hasattr(test_module, "test_ignore")` (frappe/test_runner.py, get_dependencies),
# //// so an attribute on the class is simply never seen. And it is not transitive
# //// either, so it belongs to the module of the doctype that CARRIES the link.
test_ignore = ["Wiki Document"]


class TestHDArticleFeedback(FrappeTestCase):
    def setUp(self):
        self.article = frappe.get_doc(
            {
                "doctype": "HD Article",
                "title": "Test Article",
                "status": "Published",
                "content": "<p>Test content</p>",
            }
        ).insert()

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.delete("HD Article Feedback", {"article": self.article.name})
        frappe.delete_doc("HD Article", self.article.name, force=True)

    def get_counts(self):
        likes = frappe.db.count(
            "HD Article Feedback",
            filters={"article": self.article.name, "feedback": 1},
        )
        dislikes = frappe.db.count(
            "HD Article Feedback",
            filters={"article": self.article.name, "feedback": 2},
        )
        return likes, dislikes

    def test_anonymous_vote_is_refused_by_default(self):
        self.enterContext(
            change_settings("HD Settings", allow_anonymous_article_voting=0)
        )
        frappe.set_user("Guest")

        self.assertRaises(frappe.PermissionError, self.article.set_feedback, 1)
        self.assertEqual(self.get_counts(), (0, 0))

    def test_anonymous_readers_are_counted_separately(self):
        self.enterContext(
            change_settings(
                "HD Settings", public_knowledge_base=1, allow_anonymous_article_voting=1
            )
        )
        frappe.set_user("Guest")

        self.article.set_feedback(1, visitor_id="visitor-one")
        self.article.set_feedback(1, visitor_id="visitor-two")

        self.assertEqual(self.get_counts(), (2, 0))

    def test_an_anonymous_reader_holds_one_vote(self):
        self.enterContext(
            change_settings(
                "HD Settings", public_knowledge_base=1, allow_anonymous_article_voting=1
            )
        )
        frappe.set_user("Guest")

        self.article.set_feedback(1, visitor_id="visitor-one")
        self.article.set_feedback(2, visitor_id="visitor-one")

        self.assertEqual(self.get_counts(), (0, 1))

    def test_an_unidentified_reader_cannot_vote(self):
        self.enterContext(
            change_settings(
                "HD Settings", public_knowledge_base=1, allow_anonymous_article_voting=1
            )
        )
        frappe.set_user("Guest")

        self.assertRaises(frappe.ValidationError, self.article.set_feedback, 1)

    def test_an_invalid_vote_is_refused(self):
        self.assertRaises(frappe.ValidationError, self.article.set_feedback, 7)

    def test_like_increases_like_count(self):
        self.article.set_feedback(1)
        likes, dislikes = self.get_counts()
        self.assertEqual(likes, 1)
        self.assertEqual(dislikes, 0)

    def test_dislike_increases_dislike_count(self):
        self.article.set_feedback(2)
        likes, dislikes = self.get_counts()
        self.assertEqual(likes, 0)
        self.assertEqual(dislikes, 1)

    def test_like_then_dislike_updates_correctly(self):
        self.article.set_feedback(1)
        likes, dislikes = self.get_counts()
        self.assertEqual(likes, 1)
        self.assertEqual(dislikes, 0)

        # on switching to dislike, like count should reduce and dislike should increase hence set feedback to 2
        self.article.set_feedback(2)
        likes, dislikes = self.get_counts()
        self.assertEqual(likes, 0)
        self.assertEqual(dislikes, 1)

    def test_dislike_then_like_updates_correctly(self):
        self.article.set_feedback(2)
        likes, dislikes = self.get_counts()
        self.assertEqual(likes, 0)
        self.assertEqual(dislikes, 1)

        # switch to like, dislike should reduce and like should increase
        self.article.set_feedback(1)
        likes, dislikes = self.get_counts()
        self.assertEqual(likes, 1)
        self.assertEqual(dislikes, 0)

    def test_same_feedback_does_not_change_count(self):
        self.article.set_feedback(1)
        likes_before, _ = self.get_counts()

        self.article.set_feedback(1)
        likes_after, _ = self.get_counts()

        self.assertEqual(likes_before, likes_after)

    def test_feedback_creates_single_record(self):
        # multiple calls should not create multiple records
        self.article.set_feedback(1)
        self.article.set_feedback(2)
        self.article.set_feedback(1)

        total = frappe.db.count(
            "HD Article Feedback",
            filters={
                "article": self.article.name,
                "user": frappe.session.user,
            },
        )
        self.assertEqual(total, 1)

    def test_feedback_goes_through_vote_on_article_only(self):
        # a whitelisted doc method would skip the read check and rate limit
        self.assertNotIn(type(self.article).set_feedback, frappe.whitelisted)


class TestHDArticle(IntegrationTestCase):
    def test_archiving_the_last_article_is_refused(self):
        category = make_article_category(unique_name("Solo")).name
        article = frappe.get_doc("HD Article", make_article(category=category))

        with self.assertRaises(frappe.ValidationError):
            article.update({"status": "Archived"}).save()

        self.assertEqual(
            frappe.db.get_value("HD Article", article.name, "category"), category
        )


# //// Neoffice — added tests (neoffice-maintenance#531): set_feedback is the only door to HD Article Feedback.
# Administrator only builds the scene (the article); the vote is cast by a portal account, as on a client's site.
class TestHDArticleFeedbackDoor(FrappeTestCase):
    def setUp(self):
        self.article = frappe.get_doc(
            {
                "doctype": "HD Article",
                "title": "Door Test Article",
                "status": "Published",
                "content": "<p>Door test</p>",
            }
        ).insert()

    def tearDown(self):
        frappe.db.delete("HD Article Feedback", {"article": self.article.name})
        frappe.delete_doc("HD Article", self.article.name, force=True)

    def test_a_portal_account_votes_through_the_method(self):
        with as_role("portal_customer") as portal:
            self.article.set_feedback(1)
        # feedback is a Select field: the database gives back "1"
        self.assertEqual(
            frappe.db.get_value(
                "HD Article Feedback",
                {"article": self.article.name, "user": portal},
                "feedback",
            ),
            "1",
        )

    def test_a_portal_account_cannot_insert_a_vote_directly(self):
        with as_role("portal_customer"), self.assertRaises(frappe.PermissionError):
            frappe.get_doc(
                {
                    "doctype": "HD Article Feedback",
                    "user": "someone-else@example.com",
                    "article": self.article.name,
                    "feedback": 2,
                }
            ).insert()

    def test_a_visitor_cannot_vote(self):
        with as_role("Guest"), self.assertRaises(frappe.PermissionError):
            self.article.set_feedback(1)

    def test_a_value_outside_the_three_is_refused(self):
        with as_role("portal_customer"), self.assertRaises(frappe.ValidationError):
            self.article.set_feedback(7)
