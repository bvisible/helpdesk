# //// Neoffice — added file (no upstream equivalent). The dashboard of a French agent said "No data" and "Count", and its
# //// calendar "Today", "Dec 2026" and "S M T W T F S": words of frappe-ui, which no catalogue reaches.

import json
import re
from pathlib import Path
from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from helpdesk.api import dashboard

DESK = Path(__file__).resolve().parents[2] / "desk"
PAGE = DESK / "src" / "pages" / "dashboard" / "Dashboard.vue"
CHARTS = {
    "team": dashboard.get_team_chart_data,
    "type": dashboard.get_ticket_type_chart_data,
    "priority": dashboard.get_ticket_priority_chart_data,
}


def charts(categories):
    """The charts of tickets by team, type and priority, with that many categories, each translated word marked."""

    def rows(*_args, **_kwargs):
        return [
            frappe._dict(dict.fromkeys(CHARTS, f"c{i}"), count=1)
            for i in range(categories)
        ]

    with (
        patch.object(dashboard, "_", lambda word: f"<{word}>"),
        patch.object(dashboard.frappe, "get_all", rows),
    ):
        return [draw("2026-12-01", "2026-12-26", {}) for draw in CHARTS.values()]


class TestTheDashboardSpeaksTheReadersLanguage(FrappeTestCase):
    def test_the_total_of_a_ring_is_named_in_the_readers_words(self):
        for chart in charts(3):
            self.assertEqual(chart["type"], "donut")
            self.assertEqual(chart["centerLabel"], "<Count>", chart["key"])

    def test_the_bars_are_named_in_the_readers_words(self):
        """From seven categories on, the same data is drawn as bars, and the tooltip names them."""
        for chart in charts(7):
            self.assertEqual(chart["type"], "bar")
            named = {"count": {"label": "<Count>"}}
            self.assertEqual(chart["seriesConfig"], named, chart["key"])

    def test_a_card_without_a_value_says_it_in_the_readers_words(self):
        page = PAGE.read_text()
        [card] = re.findall(r"<NumberCard\b.*?</NumberCard>", page, re.S)
        [empty] = re.findall(r"<template #empty>(.*?)</template>", card, re.S)
        self.assertIn('{{ __("No data") }}', empty)

    def test_the_chosen_period_is_not_written_in_american(self):
        page = PAGE.read_text()
        self.assertNotIn('toLocaleDateString("en-US"', page)
        self.assertNotIn("} to ${", page)

    def test_the_calendar_of_the_installed_frappe_ui_is_patched(self):
        """frappe-ui takes no prop for these words, so desk/patches changes them, for one version of frappe-ui: a newer one
        asks for its own patch, or for none once it translates them itself."""
        version = json.loads((DESK / "package.json").read_text())["dependencies"][
            "frappe-ui"
        ]
        path = DESK / "patches" / f"frappe-ui+{version}.patch"
        self.assertTrue(path.is_file(), path.name)
        added = "\n".join(
            line[1:]
            for line in path.read_text().splitlines()
            if line.startswith("+") and not line.startswith("+++")
        )
        # the months, the letter of a column read off the day below it, and "Today"
        self.assertIn("dayjs(new Date(2024, month, 1)).format('MMM')", added)
        self.assertRegex(added, r"props\.weeks\[0\].*date\.format\('dddd'\)")
        self.assertIn("__?.(props.todayLabel)", added)
        self.assertIn(':label="todayWord"', added)
