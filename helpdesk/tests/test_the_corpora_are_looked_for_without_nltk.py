# //// Neoffice — added file (no upstream equivalent).
"""The corpora of the search are looked for on the disk: NLTK is loaded only to fetch them.

download_corpus runs at every tick of the scheduler, and the background worker keeps what its jobs load for as long as it
lives. NLTK, with the scipy, scikit-learn and pandas it takes along where they are installed, was 150 MB of it, for three
files the server had had for months.
"""

import os
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

from helpdesk import search

CORPORA = {
    "averaged_perceptron_tagger_eng": "taggers",
    "punkt_tab": "tokenizers",
    "brown": "corpora",
}


class TestTheCorporaAreLookedForWithoutNltk(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.home = home.name
        # what a first download asks NLTK, without the network
        self.nltk = mock.MagicMock(name="nltk")
        self.nltk.data.find.side_effect = LookupError
        for stand_in in (
            mock.patch.dict(os.environ, {"HOME": self.home}),
            mock.patch.dict(sys.modules, {"nltk": self.nltk}),
        ):
            stand_in.start()
            self.addCleanup(stand_in.stop)

    def _on_disk(self, *names):
        for name in names:
            place = os.path.join(self.home, "nltk_data", CORPORA[name])
            os.makedirs(place, exist_ok=True)
            with zipfile.ZipFile(os.path.join(place, f"{name}.zip"), "w") as archive:
                archive.writestr(f"{name}/README", "a corpus")

    def _fetched(self):
        return [call.args[0] for call in self.nltk.download.call_args_list]

    def test_nltk_is_not_loaded_when_the_three_corpora_are_there(self):
        self._on_disk(*CORPORA)
        sys.modules[
            "nltk"
        ] = None  # Python refuses to import it: whoever tries is told so
        try:
            search.download_corpus()
        except ImportError:
            self.fail("NLTK was loaded for files that are already there")

    def test_a_missing_corpus_is_fetched(self):
        self._on_disk("averaged_perceptron_tagger_eng", "punkt_tab")
        search.download_corpus()
        self.assertEqual(self._fetched(), list(CORPORA))

    def test_an_archive_cut_short_is_not_taken_for_a_corpus(self):
        self._on_disk(*CORPORA)
        archive = os.path.join(self.home, "nltk_data", "corpora", "brown.zip")
        with open(archive, "r+b") as file:
            file.truncate(40)
        search.download_corpus()
        self.assertEqual(self._fetched(), list(CORPORA))
