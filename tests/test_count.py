"""Exercise the public chapter counter with synthetic UTF-8 inputs."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "count_chapter.py"


def run_counter(body, *options, source="-"):
    return subprocess.run(
        [sys.executable, str(SCRIPT), source, *options],
        input=body.encode("utf-8"), capture_output=True, timeout=10,
    )


class CountTests(unittest.TestCase):
    def test_range(self):
        for size, result in ((2099, "1 below target"), (2100, "within target"),
                             (2250, "within target"), (2400, "within target"),
                             (2401, "1 above target")):
            with self.subTest(size=size):
                proc = run_counter("\u6cb3" * size)
                self.assertEqual(proc.returncode, 0)
                self.assertEqual(proc.stdout.decode().strip(), f"{size} characters, {result}")

    def test_unicode_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "body.txt"
            path.write_text("\u201c\u6cb3\u3002\u201d\n\U00020000 A9!\t\U0001f642", encoding="utf-8-sig")
            proc = run_counter("", "--min", "4", "--max", "4", source=str(path))
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(proc.stdout.decode().strip(), "4 characters, within target")

    def test_invalid_bounds(self):
        self.assertEqual(run_counter("", "--min", "11", "--max", "10").returncode, 2)


if __name__ == "__main__":
    unittest.main()
