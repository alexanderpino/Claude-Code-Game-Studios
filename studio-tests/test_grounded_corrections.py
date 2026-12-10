"""The grounded-corrections ledger (fix plan AM43) holds, and the guards that
read it still fail on any edit it does not record.

Run: py -m unittest discover -s studio-tests -p test_grounded_corrections.py -v
"""

from pathlib import Path
import re
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grounded_corrections import CORRECTABLE_ROOTS, CORRECTIONS, FINDINGS, corrected_base  # noqa: E402
from shared_hunks import base_path  # noqa: E402
from test_engine_phase9 import must_not_problems, raw_base_release_text  # noqa: E402
from test_engine_rules_scope import split_rule  # noqa: E402
from test_engine_support import BASE_RELEASE, ROOT, added_unit_violations, base_release_file  # noqa: E402

REPO_CITATION = re.compile(r"^([\w./-]+):(\d+)$")
# A Must-not agent and a base rule that the ledger corrects, for the controls.
MUST_NOT_SAMPLE = ".claude/agents/godot-shader-specialist.md"
RULE_SAMPLE = ".claude/rules/ai-code.md"
UNRECORDED_LINE = "- An edit nobody recorded in the ledger"


def raw_base(path):
    result = subprocess.run(["git", "-C", str(ROOT), "show", f"{BASE_RELEASE}:{base_path(path)}"],
                            capture_output=True)
    return result.stdout.decode("utf-8").replace("\r\n", "\n") if result.returncode == 0 else None


def tree_text(path):
    return (ROOT / path).read_text(encoding="utf-8").replace("\r\n", "\n")


class LedgerHolds(unittest.TestCase):

    def test_each_correction_applies_once_to_the_base(self):
        # Applied in ledger order, each base text occurs exactly once where it
        # is replaced; a stale or ambiguous entry is named here.
        texts = {}
        for item in CORRECTIONS:
            if item.path not in texts:
                texts[item.path] = raw_base(item.path)
            if texts[item.path] is None:
                self.skipTest(f"{BASE_RELEASE} is not in this clone (O14)")
            with self.subTest(path=item.path, old=item.old[:60]):
                self.assertEqual(texts[item.path].count(item.old), 1)
                texts[item.path] = texts[item.path].replace(item.old, item.new, 1)

    def test_each_correction_is_in_the_tree(self):
        for item in CORRECTIONS:
            text = tree_text(item.path)
            with self.subTest(path=item.path, old=item.old[:60]):
                if item.new:
                    self.assertEqual(text.count(item.new), 1, "the corrected text is absent or repeated")
                if item.old not in item.new:
                    self.assertNotIn(item.old, text)
                else:
                    # A correction that keeps its base text and appends to it
                    # must not be applied twice.
                    self.assertNotIn(item.new.replace(item.old, item.new, 1), text, "applied twice")

    def test_each_correction_names_a_sourced_finding(self):
        for item in CORRECTIONS:
            with self.subTest(path=item.path, finding=item.finding):
                self.assertIn(item.finding, FINDINGS)
                summary, sources = FINDINGS[item.finding]
                self.assertTrue(summary.strip())
                self.assertTrue(sources, "a finding with no source")

    def test_each_source_is_a_url_or_a_repo_line(self):
        for finding, (_, sources) in FINDINGS.items():
            for source in sources:
                with self.subTest(finding=finding, source=source):
                    if source.startswith("https://"):
                        continue
                    match = REPO_CITATION.match(source)
                    self.assertIsNotNone(match, "neither an https URL nor a repo path:line")
                    path = ROOT / match[1]
                    self.assertTrue(path.is_file(), "the cited file does not exist")
                    lines = path.read_text(encoding="utf-8").splitlines()
                    self.assertLessEqual(int(match[2]), len(lines), "the cited line is past the end")

    def test_every_finding_is_used(self):
        used = {item.finding for item in CORRECTIONS}
        self.assertEqual(sorted(set(FINDINGS) - used), [])

    def test_corrections_stay_in_the_guides(self):
        # The ledger corrects what the agents follow; it never edits a guard.
        for item in CORRECTIONS:
            with self.subTest(path=item.path):
                self.assertTrue(item.path.startswith(CORRECTABLE_ROOTS))
                self.assertFalse(item.path.startswith("studio-tests/"))


class LedgerControls(unittest.TestCase):
    """The guards watched failing with the ledger in place."""

    def setUp(self):
        if raw_base(MUST_NOT_SAMPLE) is None:
            self.skipTest(f"{BASE_RELEASE} is not in this clone (O14)")

    def test_control_the_ledger_is_what_admits_a_must_not_correction(self):
        work = (ROOT / MUST_NOT_SAMPLE).read_text(encoding="utf-8")
        raw = raw_base_release_text(MUST_NOT_SAMPLE)
        self.assertEqual(must_not_problems(MUST_NOT_SAMPLE, corrected_base(MUST_NOT_SAMPLE, raw), work), [])
        self.assertNotEqual(must_not_problems(MUST_NOT_SAMPLE, raw, work), [],
                            "the corrections pass without the ledger: the control shows nothing")

    def test_control_an_unrecorded_must_not_edit_still_fails(self):
        work = (ROOT / MUST_NOT_SAMPLE).read_text(encoding="utf-8").replace("\r\n", "\n")
        edited = work.replace("\n## Common Shader Anti-Patterns\n",
                              f"\n## Common Shader Anti-Patterns\n{UNRECORDED_LINE}\n", 1)
        self.assertNotEqual(edited, work, "the anchor heading is gone: the control is out of date")
        base = corrected_base(MUST_NOT_SAMPLE, raw_base_release_text(MUST_NOT_SAMPLE))
        self.assertNotEqual(must_not_problems(MUST_NOT_SAMPLE, base, edited), [])

    def test_control_an_unrecorded_rule_edit_still_fails(self):
        base_body = split_rule(base_release_file(RULE_SAMPLE))[1]
        text = split_rule(tree_text(RULE_SAMPLE))[1].split("\n## On a Custom engine")[0]
        self.assertEqual(added_unit_violations(base_body, text), [])
        self.assertNotEqual(added_unit_violations(base_body, text + f"\n{UNRECORDED_LINE}\n"), [])

    def test_control_a_stale_correction_changes_nothing(self):
        # A base text that is gone is skipped, so the guard compares against
        # the uncorrected base and fails on the edit.
        stale = "a text with none of the recorded base texts\n"
        self.assertEqual(corrected_base(MUST_NOT_SAMPLE, stale), stale)


if __name__ == "__main__":
    unittest.main()
