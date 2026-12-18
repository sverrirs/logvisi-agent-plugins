"""Run with python -m unittest discover -s scripts from the plugin checkout."""

import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import check


class ReleaseChecks(unittest.TestCase):
    def setUp(self):
        self.errors = []
        failures = patch.object(check, "failures", self.errors)
        failures.start()
        self.addCleanup(failures.stop)

    def test_loader_rejects_unquoted_colons_even_when_copies_match(self):
        # 1.0.12 matched byte for byte but failed YAML loading. The quoted
        # control ensures a parser that rejects every skill cannot pass.
        template = "---\nname: logvisi\ndescription: {}\n---\n# Lögvísi\n"
        self.assertEqual(check.frontmatter_name(template.format('"Dómar: Ísland"')), "logvisi")
        self.assertFalse(self.errors)
        self.assertIsNone(check.frontmatter_name(template.format("Dómar: Ísland")))
        self.assertTrue(self.errors)

    def test_claude_download_must_match_without_additional_payloads(self):
        # Comparing two local plugin folders missed stale uploads. Exercise
        # real zip entries, including a fake directory carrying extra data.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            md = root / "logvisi" / "SKILL.md"
            with patch.object(check, "WEB_SKILL", md):
                for folder, body, extra in (
                    (b"", b"skill", False),
                    (b"", b"old", False),
                    (b"data", b"skill", False),
                    (b"", b"skill", True),
                ):
                    with self.subTest(folder=folder, body=body, extra=extra):
                        self.errors.clear()
                        with zipfile.ZipFile(root / "logvisi.zip", "w") as z:
                            z.writestr("logvisi/", folder)
                            z.writestr("logvisi/SKILL.md", body)
                            if extra:
                                z.writestr("other", b"unexpected")
                        check.check_download(b"skill")
                        self.assertEqual(bool(self.errors), bool(folder or body != b"skill" or extra))
