# //// Neoffice — added file (no upstream equivalent). Frappe 16 builds the help center (`/help`, studio/) on each instance, and
# //// no instance of ours builds this app: build-frontend.yml builds and commits it. Without that the page kept the build of the
# //// version before, and its lists failed.
import json
from pathlib import Path

import frappe
from frappe.tests import UnitTestCase


class TestTheHelpCenterShipsBuilt(UnitTestCase):
    def test_the_built_page_and_every_file_it_names_are_there(self):
        build = Path(frappe.get_app_path("helpdesk", "public", "app_builds", "helpdesk"))
        manifest = build / ".vite" / "manifest.json"
        self.assertTrue(manifest.exists(), "the help center is not built: see build-frontend.yml")
        chunks = json.loads(manifest.read_text()).values()
        named = {chunk["file"] for chunk in chunks}
        for chunk in chunks:
            named.update(chunk.get("css", []), chunk.get("assets", []))
        self.assertTrue(any(chunk.get("isEntry") for chunk in chunks))
        self.assertEqual([name for name in sorted(named) if not (build / name).exists()], [])
