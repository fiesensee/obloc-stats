import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import collect


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "collect.yml"


def workflow_step(name):
    """Return one named step's lines from the workflow's steps list."""
    lines = WORKFLOW_PATH.read_text(encoding="utf-8").splitlines()
    header = f"      - name: {name}"
    start = lines.index(header)
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if lines[index].startswith("      - ")
        ),
        len(lines),
    )
    return lines[start:end]


class WorkflowTests(unittest.TestCase):
    def test_fetch_failure_is_allowed(self):
        step = workflow_step("Fetch count and append to data.csv")
        self.assertIn("        continue-on-error: true", step)

    def test_commit_step_remains_blocking(self):
        step = workflow_step("Commit and push")
        self.assertNotIn("        continue-on-error: true", step)


class CollectTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.csv_path = Path(self.tempdir.name) / "data.csv"
        self.csv_path.write_text(
            "fetched_at,count\n2026-12-22T16:45:47+00:00,30\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.tempdir.cleanup()

    def test_fetch_failure_leaves_csv_unchanged(self):
        before = self.csv_path.read_bytes()
        stderr = io.StringIO()

        with (
            patch.object(collect, "CSV_PATH", self.csv_path),
            patch.object(collect, "fetch_count", side_effect=OSError("upstream down")),
            redirect_stderr(stderr),
        ):
            result = collect.main()

        self.assertEqual(result, 1)
        self.assertIn("fetch failed: upstream down", stderr.getvalue())
        self.assertEqual(self.csv_path.read_bytes(), before)

    def test_success_appends_count(self):
        stdout = io.StringIO()

        with (
            patch.object(collect, "CSV_PATH", self.csv_path),
            patch.object(collect, "fetch_count", return_value=31),
            redirect_stdout(stdout),
        ):
            result = collect.main()

        self.assertEqual(result, 0)
        self.assertRegex(stdout.getvalue(), r"count=31")
        lines = self.csv_path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[-1].endswith(",31"))


if __name__ == "__main__":
    unittest.main()
