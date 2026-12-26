"""Verify pair auditing without real story bodies or external dependencies."""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("pair_audit.py")
DEFAULTS = ("--min", "0", "--max", "100", "--max-percent", "10", "--max-difference", "10")


class PairAuditTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.left = Path(self.directory.name) / "private-left.txt"
        self.right = Path(self.directory.name) / "private-right.txt"

    def audit(self, left, right, *options):
        self.left.write_bytes(left)
        self.right.write_bytes(right)
        proc = self.run_cli(str(self.left), str(self.right), *(options or DEFAULTS))
        self.assertEqual(self.left.read_bytes(), left)
        self.assertEqual(self.right.read_bytes(), right)
        return proc

    def run_cli(self, *args):
        proc = subprocess.run([sys.executable, "-B", str(SCRIPT), *args],
                              capture_output=True, timeout=10)
        for path in (self.left, self.right):
            self.assertNotIn(str(path).encode(), proc.stdout + proc.stderr)
        return proc

    def report(self, proc, code):
        self.assertEqual(proc.returncode, code, proc.stderr.decode())
        self.assertEqual(proc.stderr, b"")
        return json.loads(proc.stdout)

    def test_unicode_and_raw_byte_sha256(self):
        body = "\u6cb3A\u01c5\u02b0\u03b1\U00020000 9\u0662\u0969\u2160\u00b2\r\n🙂!\u0301"
        left = body.encode("utf-8-sig")
        right = body.replace("\r\n", "\n").encode("utf-8")
        result = self.report(self.audit(left, right), 0)
        for side, data in (("left", left), ("right", right)):
            self.assertEqual(result[side]["body_characters"], 9)
            self.assertEqual(result[side]["sha256"], hashlib.sha256(data).hexdigest())
            self.assertTrue(result[side]["within_hard_range"])
            self.assertIsNone(result[side]["within_soft_target"])
        self.assertNotEqual(result["left"]["sha256"], result["right"]["sha256"])
        self.assertTrue(result["paired_match"])
        self.assertTrue(result["strict_eligible"])

    def test_soft_target_does_not_decide_eligibility(self):
        result = self.report(self.audit(b"a" * 10, b"a" * 11, *DEFAULTS,
                                        "--target-min", "11", "--target-max", "11"), 0)
        self.assertFalse(result["left"]["within_soft_target"])
        self.assertTrue(result["right"]["within_soft_target"])
        self.assertEqual(result["soft_target"], [11, 11])
        self.assertTrue(result["strict_eligible"])
        result = self.report(self.audit(b"a" * 10, b"a" * 11, "--min", "10", "--max", "11",
                                        "--target-min", "10", "--target-max", "11",
                                        "--max-percent", "10", "--max-difference", "1"), 0)
        self.assertTrue(result["left"]["within_soft_target"])
        self.assertTrue(result["right"]["within_soft_target"])

    def test_exact_decimal_floor_and_absolute_cap(self):
        result = self.report(self.audit(b"a" * 20, b"b" * 22, "--min", "20", "--max", "22",
                                        "--max-percent", "9.99999999999999999999",
                                        "--max-difference", "10"), 1)
        self.assertEqual(result["max_percent"], "9.99999999999999999999")
        self.assertEqual(result["percent_difference_limit"], 1)
        self.assertEqual(result["allowed_difference"], 1)
        self.assertEqual(result["actual_difference"], 2)
        self.assertTrue(result["left"]["within_hard_range"])
        self.assertTrue(result["right"]["within_hard_range"])
        self.assertFalse(result["paired_match"])
        self.assertFalse(result["strict_eligible"])
        result = self.report(self.audit(b"a" * 20, b"b" * 22, "--min", "20", "--max", "22",
                                        "--max-percent", "10.00", "--max-difference", "2"), 0)
        self.assertEqual(result["allowed_difference"], 2)
        result = self.report(self.audit(b"a" * 20, b"b" * 22, "--min", "20", "--max", "22",
                                        "--max-percent", "10.00", "--max-difference", "1"), 1)
        self.assertEqual(result["percent_difference_limit"], 2)
        self.assertEqual(result["allowed_difference"], 1)

    def test_hard_range_required_even_when_pair_matches(self):
        result = self.report(self.audit(b"a" * 3, b"b" * 3, "--min", "4", "--max", "10",
                                        "--max-percent", "10", "--max-difference", "10"), 1)
        self.assertTrue(result["paired_match"])
        self.assertFalse(result["left"]["within_hard_range"])
        self.assertFalse(result["right"]["within_hard_range"])
        self.assertFalse(result["strict_eligible"])

    def test_empty_and_zero_difference(self):
        result = self.report(self.audit(b"!\r\n", b"..."), 0)
        self.assertEqual(result["allowed_difference"], 0)
        self.assertTrue(result["strict_eligible"])
        result = self.report(self.audit(b"!", b"a"), 1)
        self.assertEqual(result["allowed_difference"], 0)
        self.assertFalse(result["strict_eligible"])

    def test_invalid_arguments(self):
        self.left.write_bytes(b"valid")
        self.right.write_bytes(b"valid")
        bad_options = (
            (),
            ("--min", "0", "--max", "100", "--max-percent", "5"),
            (*DEFAULTS, "--target-min", "10"),
            (*DEFAULTS, "--target-min", "11", "--target-max", "10"),
            (*DEFAULTS, "--min", "5", "--target-min", "4", "--target-max", "50"),
            (*DEFAULTS, "--target-min", "5", "--target-max", "101"),
            (*DEFAULTS, "--min", "101"),
            (*DEFAULTS, "--max", "-1"),
            (*DEFAULTS, "--max-difference", "-1"),
            (*DEFAULTS, "--max-percent", "-1"),
            (*DEFAULTS, "--max-percent", "NaN"),
            (*DEFAULTS, "--max-percent", "inf"),
            (*DEFAULTS, "--max-percent", "5e-1"),
            (*DEFAULTS, "--max-percent", "bad"),
            (*DEFAULTS, "--unexpected"),
        )
        for options in bad_options:
            with self.subTest(options=options):
                proc = self.run_cli(str(self.left), str(self.right), *options)
                self.assertEqual(proc.returncode, 2)
                self.assertEqual(proc.stdout, b"")
                self.assertIn(b"error:", proc.stderr)

    def test_invalid_utf8_and_missing_file(self):
        proc = self.audit(b"synthetic-private-marker\xff", b"valid")
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, b"")
        self.assertIn(b"left body is not valid UTF-8", proc.stderr)
        self.assertNotIn(b"synthetic-private-marker", proc.stderr)
        proc = self.audit(b"valid", b"\xff")
        self.assertEqual(proc.returncode, 2)
        self.assertIn(b"right body is not valid UTF-8", proc.stderr)
        self.right.unlink()
        proc = self.run_cli(str(self.left), str(self.right), *DEFAULTS)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, b"")
        self.assertIn(b"cannot read right body file", proc.stderr)


if __name__ == "__main__":
    unittest.main()
