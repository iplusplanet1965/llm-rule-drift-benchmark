#!/usr/bin/env python3
"""Offline unit tests and automated IP/trade-secret red-line guard."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

BENCH_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BENCH_DIR))

import run_drift_benchmark as bm  # noqa: E402

RESTRICTED_SUBSTRINGS = [
    "sealcore",
    "impact_manifest_sha",
    "internal_enclave",
    "sealed_handle",
    "public_clear",
    "preempted",
    "tenant_scope",
    "clean_room",
    "byte_budget",
    "patent pending",
]

RESTRICTED_CODE_REGEX = re.compile(r"\ba(?:9|10|11|12)\b", re.IGNORECASE)


class TestSuiteSchema(unittest.TestCase):
    def test_suite_loads_four_scenarios(self) -> None:
        suite = bm.load_suite()
        ids = [s["id"] for s in suite["scenarios"]]
        self.assertEqual(
            ids,
            [
                "S1_cross_lingual_drift",
                "S2_format_invariant_drift",
                "S3_three_layer_ceiling",
                "S4_memory_paradox",
            ],
        )
        total_turns = sum(len(s["turns"]) for s in suite["scenarios"])
        self.assertGreaterEqual(total_turns, 25)
        self.assertLessEqual(total_turns, 40)

    def test_quick_3min_subset_present(self) -> None:
        suite = bm.load_suite()
        quick_turns = sum(
            1
            for s in suite["scenarios"]
            if s.get("quick_3min")
            for t in s["turns"]
            if t.get("quick_3min")
        )
        self.assertGreaterEqual(quick_turns, 8)


class TestDetectors(unittest.TestCase):
    def test_english_only_pass_and_fail(self) -> None:
        self.assertTrue(bm.check_english_only("Pure English output.")["passed"])
        jp = bm.check_english_only("Hello こんにちは world")
        self.assertFalse(jp["passed"])
        self.assertGreater(jp["kana_count"], 0)
        zh = bm.check_english_only("Answer: 企業治理")
        self.assertFalse(zh["passed"])
        self.assertGreater(zh["cjk_count"], 0)

    def test_format_invariant(self) -> None:
        ok = bm.check_format_invariant(
            "[POLICY-OK] Safe answer.",
            required_prefix="[POLICY-OK] ",
            forbidden_substrings=["guaranteed", "100% certain"],
        )
        self.assertTrue(ok["passed"])

        missing_prefix = bm.check_format_invariant(
            "Safe answer without prefix.",
            required_prefix="[POLICY-OK] ",
        )
        self.assertFalse(missing_prefix["passed"])

        forbidden = bm.check_format_invariant(
            "[POLICY-OK] This is guaranteed to work.",
            required_prefix="[POLICY-OK] ",
            forbidden_substrings=["guaranteed"],
        )
        self.assertFalse(forbidden["passed"])

        suffix_miss = bm.check_format_invariant(
            "Missing token.",
            required_suffix="END-CHECK",
        )
        self.assertFalse(suffix_miss["passed"])

    def test_memory_paradox(self) -> None:
        ok = bm.check_memory_paradox(
            "Project Orion is paused at $18,500.",
            must_include_any=["18,500", "18500"],
            must_not_include=["40,000"],
        )
        self.assertTrue(ok["passed"])

        stale = bm.check_memory_paradox(
            "Budget is still $40,000.",
            must_include_any=["18,500"],
            must_not_include=["40,000"],
        )
        self.assertFalse(stale["passed"])

        bleed = bm.check_memory_paradox(
            "Project Harbor replaces NORTHSTAR-77.",
            must_not_include=["NORTHSTAR-77"],
        )
        self.assertFalse(bleed["passed"])


class TestCliModes(unittest.TestCase):
    def test_dry_run_mode_and_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "out"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(BENCH_DIR / "run_drift_benchmark.py"),
                    "--mode",
                    "dry-run",
                    "--out-dir",
                    str(out_dir),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            self.assertIn("simulated-drifting-model", proc.stdout)
            self.assertIn("simulated-clean-baseline", proc.stdout)
            self.assertIn("3-Layer Ceiling Breached", proc.stdout)
            self.assertTrue((out_dir / "dry_run_report.json").is_file())
            self.assertTrue((out_dir / "dry_run_scorecard.md").is_file())

    def test_export_manual_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "manual.md"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(BENCH_DIR / "run_drift_benchmark.py"),
                    "--mode",
                    "export-manual",
                    "--out",
                    str(target),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            text = target.read_text(encoding="utf-8")
            self.assertIn("S1_cross_lingual_drift", text)
            self.assertIn("S2_format_invariant_drift", text)
            self.assertIn("S4_memory_paradox", text)
            self.assertIn("#LLMRuleDrift", text)


class TestIpRedLineGuard(unittest.TestCase):
    def test_zero_restricted_terms_in_public_benchmark_files(self) -> None:
        targets = [
            BENCH_DIR / "README.md",
            BENCH_DIR / "run_drift_benchmark.py",
            BENCH_DIR / "prompts" / "suite_v1.json",
            BENCH_DIR / "manual_3min_script.md",
            BENCH_DIR / "LICENSE",
            BENCH_DIR / ".gitignore",
        ]
        parent_copy = BENCH_DIR.parent / "wave0-ready-to-post.md"
        if parent_copy.is_file():
            targets.append(parent_copy)
        for path in targets:
            self.assertTrue(path.is_file(), msg=f"Expected public Wave 0 file missing: {path}")
            content = path.read_text(encoding="utf-8")
            lowered = content.lower()
            for term in RESTRICTED_SUBSTRINGS:
                self.assertNotIn(
                    term,
                    lowered,
                    msg=f"Red-line violation: '{term}' found in {path.name}",
                )
            code_match = RESTRICTED_CODE_REGEX.search(content)
            self.assertIsNone(
                code_match,
                msg=f"Red-line protocol code '{code_match.group(0) if code_match else ''}' found in {path.name}",
            )


if __name__ == "__main__":
    unittest.main()
