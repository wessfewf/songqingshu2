"""Regression tests use temporary SYNTHETIC data, never real canon assertions.

Run: python -m unittest discover -s tests -p 'test_canon_coverage.py' -v
These tests verify the gate's behavior, not any literary or source-text claim.
"""
from __future__ import annotations

from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "tools/check_canon_coverage.py"
SPEC = importlib.util.spec_from_file_location("canon_gate_under_test", SCRIPT)
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)


class Fixture:
    """A valid, explicitly synthetic eight-obligation scenario in an isolated tree."""

    PLAN = "planning/synthetic-plan.md"
    INVENTORY = "planning/synthetic-inventory.json"
    REVIEW = "planning/audits/synthetic-review.json"
    REPORT = "planning/audits/synthetic-report.md"
    CHAPTER = "正文/第01章_合成测试.md"

    def __init__(self, root: Path):
        self.root = root
        self.write("sources/synthetic.txt", "SYNTHETIC TEST DATA, NOT A NOVEL SOURCE.\n" * 8)
        self.asset_sha = gate.sha(root / "sources/synthetic.txt")
        self.write("history/synthetic.md", "SYNTHETIC HISTORICAL RESEARCH, NOT A CANON ASSERTION.\n")
        self.write(self.CHAPTER, "# 第01章 合成测试\n\nSYNTHETIC PROSE USED ONLY FOR GATE TESTING.\n")
        self.manifest = {"project": "wessfewf/songqingshu2", "chapters": [{
            "number": 1, "path": self.CHAPTER, "status": "authorized_current",
            "sha256": gate.sha(root / self.CHAPTER)}]}
        self.dump(gate.MANIFEST, self.manifest)
        self.index = {"schema_version": 2, "work": "倚天屠龙记", "sources": [{
            "id": "SYNTHETIC", "label": "Synthetic fixture; no edition claim",
            "edition_status": "unconfirmed", "availability": "available_verified",
            "assets": [{"id": "F01", "sha256": self.asset_sha, "repo_path": "sources/synthetic.txt",
                        "range": {"start": "C01-P0001", "end": "C01-P0008"}}]}], "evidence": []}
        for n, kind in enumerate(gate.CATEGORIES, 1):
            self.index["evidence"].append({
                "id": "E-" + kind, "event": "synthetic-event", "claim": "SYNTHETIC claim about " + kind,
                "source_id": "SYNTHETIC", "locator": {"asset_id": "F01", "asset_sha256": self.asset_sha,
                    "start": f"C01-P{n:04}", "end": f"C01-P{n:04}"},
                "statement_type": "narration", "verification": "historical_reused",
                "provenance": {"repo": "synthetic/fixture", "commit": "1" * 40,
                    "path": "history/synthetic.md", "blob_sha": gate.git_blob(root / "history/synthetic.md"),
                    "local_path": "history/synthetic.md"},
                "limits": "SYNTHETIC: does not describe the original novel or any real historical review."})
        self.inventory = {"schema_version": 2, "event_id": "synthetic-event", "scope": "Synthetic source-first scope",
            "source_windows": [{"source_id": "SYNTHETIC", "asset_id": "F01", "start": "C01-P0001", "end": "C01-P0008"}],
            "items": [{"id": "O-" + kind, "category": kind, "subject": "Synthetic " + kind,
                       "baseline_claim": "SYNTHETIC obligation for " + kind, "evidence_ids": ["E-" + kind],
                       "importance": "critical" if kind == "actor" else "supporting"} for kind in gate.CATEGORIES],
            "exclusions": []}
        self.write(self.PLAN, "# Synthetic plan\ncanon-review: " + self.REVIEW + "\n\n" +
                   "\n".join("ANCHOR_" + kind + ": synthetic planned handling." for kind in gate.CATEGORIES) + "\n")
        self.review = {"schema_version": 2, "status": "ready", "scope": "Synthetic source-first scope",
            "major_change": True, "author_id": "synthetic-author", "edition_policy": "source_text_only",
            "target": {"path": self.PLAN, "sha256": None}, "inventory": {"path": self.INVENTORY, "sha256": None},
            "evidence_bindings": {}, "dependencies": {}, "coverage": [
                {"obligation_id": "O-" + kind, "disposition": "onscreen", "reason": "Synthetic handling explanation",
                 "plan_anchor": "ANCHOR_" + kind} for kind in gate.CATEGORIES],
            "changes": [], "blockers": [], "reviewer": {"mode": "independent", "id": "synthetic-reviewer",
                "source_first": True, "verdict": "pass", "report_path": self.REPORT, "report_sha256": None}}
        self.sync()

    def write(self, path: str, content: str):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    def dump(self, path: str, value):
        self.write(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")

    def sync(self, *, make_report=True):
        """Explicitly refresh a synthetic fixture; tests may instead keep individual stale bindings."""
        self.dump(gate.SOURCE_INDEX, self.index)
        self.dump(self.INVENTORY, self.inventory)
        self.review["target"]["sha256"] = gate.sha(self.root / self.PLAN)
        self.review["inventory"]["sha256"] = gate.sha(self.root / self.INVENTORY)
        cited = {eid for item in self.inventory["items"] for eid in item["evidence_ids"]}
        self.review["evidence_bindings"] = {e["id"]: gate.canonical_sha(e) for e in self.index["evidence"] if e["id"] in cited}
        self.review["dependencies"] = {p: gate.sha(self.root / p) for p in (gate.MANIFEST, self.CHAPTER)}
        if make_report:
            self.write(self.REPORT, "# SYNTHETIC semantic report\ncanon-context-sha256: " + gate.review_context_sha256(self.review) +
                       "\nThis is a synthetic temporary fixture for testing the checker. Its names, source claims and review identities "
                       "are invented test data, not findings about the original novel. No real semantic or independent reading is implied.\n")
        self.review["reviewer"]["report_sha256"] = gate.sha(self.root / self.REPORT)
        self.dump(self.REVIEW, self.review)

    def run(self):
        return gate.check_plan(self.root, self.PLAN)


class CanonCoverageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="songqingshu2-canon-fixture-")
        self.addCleanup(self.tmp.cleanup)
        self.f = Fixture(Path(self.tmp.name))

    def assertBlocked(self, report, contains=None):
        self.assertIs(report["ok"], False, report)
        self.assertIs(report["releasable"], False, report)
        if contains:
            self.assertIn(contains, " ".join(report.get("errors", []) + report.get("blockers", [])), report)

    def test_complete_historical_scope_passes_without_certified_edition(self):
        result = self.f.run()
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["obligations"], 8)
        self.assertTrue(any("unconfirmed" in x for x in result["warnings"]))

    def test_lint_and_inventory_are_not_story_release(self):
        for result in (gate.lint(self.f.root), gate.check_inventory(self.f.root, self.f.INVENTORY)):
            self.assertTrue(result["ok"], result)
            self.assertFalse(result["releasable"])
        self.assertNotIn("source_ready", gate.lint(self.f.root))

    def test_valid_direct_read_record_passes_and_invalid_flag_does_not(self):
        evidence = self.f.index["evidence"][0]
        evidence["verification"] = "direct_checked"
        evidence["provenance"] = {"read_record": {"reader_id": "synthetic-reader", "checked_at": "2026-11-05",
            "asset_sha256": self.f.asset_sha, "start": "C01-P0001", "end": "C01-P0008"}}
        self.f.sync()
        self.assertTrue(self.f.run()["ok"])
        evidence["provenance"]["read_record"] = True
        self.f.sync()
        self.assertBlocked(self.f.run(), "read_record")

    def test_bound_direct_evidence_report_must_exist_and_remain_unchanged(self):
        evidence = self.f.index["evidence"][0]
        self.f.write("research/synthetic-source-review.md", "Synthetic source comparison with exact locator, not real canon.\n")
        evidence["verification"] = "direct_checked"
        evidence["provenance"] = {"report_path": "research/synthetic-source-review.md",
                                  "report_sha256": gate.sha(self.f.root / "research/synthetic-source-review.md")}
        self.f.sync()
        self.assertTrue(self.f.run()["ok"])
        self.f.write("research/synthetic-source-review.md", "Changed source comparison.\n")
        self.assertBlocked(self.f.run(), "provenance.report")

    def test_missing_extra_and_duplicate_obligations_fail(self):
        baseline = deepcopy(self.f.review)
        for mutation in ("missing", "duplicate", "unknown"):
            with self.subTest(mutation=mutation):
                self.f.review = deepcopy(baseline)
                if mutation == "missing":
                    self.f.review["coverage"].pop()
                elif mutation == "duplicate":
                    self.f.review["coverage"].append(deepcopy(self.f.review["coverage"][0]))
                else:
                    self.f.review["coverage"][0]["obligation_id"] = "O-unknown"
                self.f.sync()
                self.assertBlocked(self.f.run(), "obligation")

    def test_all_categories_excluded_cannot_replace_inventory(self):
        self.f.inventory["items"] = []
        self.f.inventory["exclusions"] = [{"category": kind, "reason": "Synthetic exclusion claim"} for kind in gate.CATEGORIES]
        self.f.review["coverage"] = []
        self.f.sync()
        self.assertBlocked(self.f.run(), "concrete obligation")

    def test_justified_unused_categories_can_be_excluded(self):
        self.f.inventory["items"] = self.f.inventory["items"][:1]
        self.f.inventory["exclusions"] = [{"category": kind, "reason": "Synthetic bounded scope excludes this category"}
                                         for kind in gate.CATEGORIES[1:]]
        self.f.review["coverage"] = self.f.review["coverage"][:1]
        self.f.sync()
        self.assertTrue(self.f.run()["ok"])

    def test_not_applicable_is_not_a_disposal_for_relevant_obligation(self):
        self.f.review["coverage"][0]["disposition"] = "not_applicable"
        self.f.sync()
        self.assertBlocked(self.f.run(), "not_applicable")

    def test_unrelated_evidence_needs_explicit_event_applicability(self):
        evidence = self.f.index["evidence"][0]
        evidence["event"] = "s01_entire_story"
        self.f.sync()
        self.assertBlocked(self.f.run(), "another event")
        evidence["applicable_events"] = ["synthetic-event"]
        self.f.sync()
        self.assertTrue(self.f.run()["ok"])
        evidence["applicable_events"] = ["*"]
        self.f.sync()
        self.assertBlocked(self.f.run(), "wildcard")

    def test_pending_evidence_is_not_sufficient(self):
        self.f.index["evidence"][0]["verification"] = "pending"
        self.f.sync()
        self.assertTrue(gate.lint(self.f.root)["ok"])
        self.assertBlocked(self.f.run(), "pending evidence")

    def test_character_statements_and_interpretations_need_qualifications(self):
        for kind in ("character_statement", "interpretation"):
            with self.subTest(kind=kind):
                self.f.index["evidence"][0]["statement_type"] = kind
                self.f.inventory["items"][0].pop("qualification", None)
                self.f.sync()
                self.assertBlocked(self.f.run(), "qualified use")
                self.f.inventory["items"][0]["qualification"] = "Synthetic speaker's statement only; no claim of narrator confirmation."
                self.f.sync()
                result = self.f.run()
                self.assertTrue(result["ok"], result)
                self.assertTrue(any(kind in x for x in result["warnings"]))

    def test_boolean_fields_reject_truthy_strings_and_omission(self):
        baseline = deepcopy(self.f.review)
        for key, value in (("major_change", "false"), ("source_first", "false"), ("source_first", 1), ("major_change", None)):
            with self.subTest(key=key, value=value):
                self.f.review = deepcopy(baseline)
                target = self.f.review["reviewer"] if key == "source_first" else self.f.review
                if value is None:
                    target.pop(key)
                else:
                    target[key] = value
                self.f.sync()
                self.assertBlocked(self.f.run(), key)

    def test_semantic_report_and_independent_identity_are_required(self):
        baseline = deepcopy(self.f.review)
        for mutation in ("missing_report", "same_person", "self_mode", "no_identity"):
            with self.subTest(mutation=mutation):
                self.f.review = deepcopy(baseline)
                if mutation == "missing_report":
                    self.f.review["reviewer"]["report_path"] = "planning/no-such-report.md"
                elif mutation == "same_person":
                    self.f.review["reviewer"]["id"] = " SYNTHETIC-AUTHOR "
                elif mutation == "self_mode":
                    self.f.review["reviewer"]["mode"] = "self"
                else:
                    self.f.review["reviewer"].pop("id")
                self.f.sync()
                self.assertBlocked(self.f.run())

    def test_report_context_prevents_reusing_old_report_after_scope_or_reviewer_change(self):
        baseline = deepcopy(self.f.review)
        for mutation in ("scope", "coverage", "reviewer"):
            with self.subTest(mutation=mutation):
                self.f.review = deepcopy(baseline)
                self.f.sync()
                if mutation == "scope":
                    self.f.review["scope"] += " changed"
                elif mutation == "coverage":
                    self.f.review["coverage"][0]["reason"] += " changed"
                else:
                    self.f.review["reviewer"]["id"] = "another-synthetic-reviewer"
                self.f.sync(make_report=False)
                self.assertBlocked(self.f.run(), "context SHA256")

    def test_report_digest_alone_is_not_a_semantic_report(self):
        self.f.write(self.f.REPORT, "canon-context-sha256: " + gate.review_context_sha256(self.f.review))
        self.f.review["reviewer"]["report_sha256"] = gate.sha(self.f.root / self.f.REPORT)
        self.f.dump(self.f.REVIEW, self.f.review)
        self.assertBlocked(self.f.run(), "status stub")

    def test_stale_target_inventory_evidence_and_continuity_fail(self):
        for mutation in ("target", "inventory", "evidence", "prose", "manifest"):
            with self.subTest(mutation=mutation):
                with tempfile.TemporaryDirectory(prefix="canon-stale-fixture-") as directory:
                    f = Fixture(Path(directory))
                    if mutation == "target":
                        f.write(f.PLAN, (f.root / f.PLAN).read_text() + "new paragraph\n")
                    elif mutation == "inventory":
                        f.inventory["items"][0]["baseline_claim"] += " changed"
                        f.dump(f.INVENTORY, f.inventory)
                    elif mutation == "evidence":
                        f.index["evidence"][0]["claim"] += " changed"
                        f.dump(gate.SOURCE_INDEX, f.index)
                    elif mutation == "prose":
                        f.write(f.CHAPTER, "Changed synthetic body.\n")
                    else:
                        f.manifest["new_metadata"] = "changed"
                        f.dump(gate.MANIFEST, f.manifest)
                    self.assertBlocked(f.run(), "stale")

    def test_unrelated_valid_evidence_addition_preserves_existing_review(self):
        evidence = deepcopy(self.f.index["evidence"][0])
        evidence["id"], evidence["event"] = "E-new-unrelated", "another-event"
        self.f.index["evidence"].append(evidence)
        self.f.dump(gate.SOURCE_INDEX, self.f.index)
        self.assertTrue(self.f.run()["ok"])

    def test_changed_asset_fingerprint_invalidates_old_evidence(self):
        self.f.index["sources"][0]["assets"][0].pop("repo_path")
        self.f.index["sources"][0]["assets"][0]["sha256"] = "2" * 64
        self.f.dump(gate.SOURCE_INDEX, self.f.index)
        self.assertBlocked(self.f.run(), "asset fingerprint")

    def test_source_windows_must_cover_the_evidence(self):
        self.f.inventory["source_windows"][0]["start"] = "C01-P0002"
        self.f.sync()
        self.assertBlocked(self.f.run(), "windows do not cover")

    def test_source_range_and_historical_local_blob_are_checked(self):
        self.f.index["evidence"][0]["locator"]["end"] = "C02-P0001"
        self.f.sync()
        self.assertBlocked(self.f.run(), "asset range")
        self.f.index["evidence"][0]["locator"]["end"] = "C01-P0001"
        self.f.write("history/synthetic.md", "Modified historical synthetic record.\n")
        self.f.sync()
        self.assertBlocked(self.f.run(), "Git blob")

    def test_edition_sensitive_scope_needs_confirmed_edition(self):
        self.f.review["edition_policy"] = "edition_specific"
        self.f.sync()
        self.assertBlocked(self.f.run(), "confirmed edition")
        self.f.index["sources"][0]["edition_status"] = "confirmed"
        self.f.sync()
        self.assertTrue(self.f.run()["ok"])

    def test_changed_and_cancelled_items_need_causal_chain(self):
        for disposition in ("altered", "cancelled"):
            with self.subTest(disposition=disposition):
                row = self.f.review["coverage"][0]
                row["disposition"] = disposition
                row.pop("change_id", None)
                self.f.sync()
                self.assertBlocked(self.f.run(), "change_id")
                self.f.review["changes"] = [{"id": "BF-synthetic", "changed_condition": "Synthetic condition changes",
                    "information_path": "Synthetic person learns via an explicit messenger",
                    "action_consequence": "Synthetic action follows the changed knowledge",
                    "downstream": "Synthetic later interface is explicitly updated"}]
                row["change_id"] = "BF-synthetic"
                self.f.sync()
                self.assertTrue(self.f.run()["ok"])

    def test_critical_cannot_be_deferred_and_supporting_needs_trigger(self):
        self.f.review["coverage"][0].update(disposition="deferred", recheck_trigger="Synthetic next event")
        self.f.sync()
        self.assertBlocked(self.f.run(), "critical obligation")
        self.f.inventory["items"][0]["importance"] = "supporting"
        self.f.sync()
        self.assertTrue(self.f.run()["ok"])
        self.f.review["coverage"][0].pop("recheck_trigger")
        self.f.sync()
        self.assertBlocked(self.f.run(), "recheck_trigger")

    def test_manifest_only_is_not_sufficient_continuity(self):
        self.f.review["dependencies"].pop(self.f.CHAPTER)
        self.f.dump(self.f.REVIEW, self.f.review)
        self.assertBlocked(self.f.run(), "actual current prose")

    def test_malformed_types_fail_safely_without_traceback(self):
        for location, key, value in (("review", "coverage", {}), ("review", "major_change", []),
            ("review", "blockers", ""), ("review", "reviewer", []), ("index", "evidence", {}),
            ("source", "id", []), ("evidence", "id", []), ("evidence", "source_id", {}),
            ("evidence", "applicable_events", [None]), ("inventory", "items", {}),
            ("item", "category", []), ("item", "evidence_ids", [{}])):
            with self.subTest(location=location, key=key):
                with tempfile.TemporaryDirectory(prefix="canon-malformed-fixture-") as directory:
                    f = Fixture(Path(directory))
                    target, path = {"review": (f.review, f.REVIEW), "index": (f.index, gate.SOURCE_INDEX),
                        "source": (f.index["sources"][0], gate.SOURCE_INDEX), "evidence": (f.index["evidence"][0], gate.SOURCE_INDEX),
                        "inventory": (f.inventory, f.INVENTORY), "item": (f.inventory["items"][0], f.INVENTORY)}[location]
                    target[key] = value
                    full = f.review if path == f.REVIEW else f.index if path == gate.SOURCE_INDEX else f.inventory
                    f.dump(path, full)
                    if path == f.INVENTORY:
                        f.review["inventory"]["sha256"] = gate.sha(f.root / path)
                        f.dump(f.REVIEW, f.review)
                    self.assertBlocked(f.run())
                    if path == gate.SOURCE_INDEX:
                        self.assertFalse(gate.lint(f.root)["ok"])

    def test_duplicate_json_keys_and_nonfinite_numbers_are_rejected(self):
        for content in ('{"schema_version": 2, "schema_version": 2}', '{"value": NaN}'):
            with self.subTest(content=content):
                self.f.write(self.f.REVIEW, content)
                self.assertBlocked(self.f.run())

    def test_path_traversal_and_symlink_escape_are_rejected(self):
        self.assertBlocked(gate.check_plan(self.f.root, "../not-allowed.md"), "relative path")
        with tempfile.TemporaryDirectory(prefix="canon-outside-fixture-") as directory:
            outside = Path(directory) / "outside.md"
            outside.write_text("outside synthetic file", encoding="utf-8")
            (self.f.root / "escaped.md").symlink_to(outside)
            self.assertBlocked(gate.check_plan(self.f.root, "escaped.md"), "escapes repository")

    def test_fenced_sample_pointer_is_not_executable(self):
        self.f.write(self.f.PLAN, "# Example only\n```text\ncanon-review: " + self.f.REVIEW + "\n```\n")
        self.assertBlocked(self.f.run(), "outside code fences")

    def test_pre_and_post_locators_are_supported_without_promoting_edition(self):
        self.assertEqual(gate.position("PRE-P0001"), (0, 1))
        self.assertEqual(gate.position("[POST-P0002]"), (41, 2))
        self.assertEqual(gate.position("C40-P0192"), (40, 192))
        for bad in ([], "[C01-P0001", "C41-P0001", "C01-P0000"):
            with self.subTest(locator=bad):
                with self.assertRaises(ValueError):
                    gate.position(bad)

    def test_cli_and_legacy_current_are_explicit_and_fail_closed(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.f.root), "--plan", self.f.PLAN],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertTrue(json.loads(result.stdout)["ok"])
        result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.f.root), "--current"],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(json.loads(result.stdout)["releasable"])
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
