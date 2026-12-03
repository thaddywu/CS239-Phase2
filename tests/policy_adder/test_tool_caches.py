import tempfile
import unittest
from pathlib import Path

from policyweave.core.artifacts import files
from policyweave.policy_adder.student import clean_candidate


def write(root, *names):
    for name in names:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("x")


class ToolCacheTests(unittest.TestCase):
    def test_tool_caches_are_not_application_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root, "a.py", ".pytest_cache/README.md", "sub/.pytest_cache/x",
                  ".mypy_cache/m.json", ".ruff_cache/r", "__pycache__/y.pyc")
            self.assertEqual(set(files(root)), {"a.py"})

    def test_published_copy_leaves_out_tool_caches(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root / "candidate", "a.py", ".pytest_cache/README.md", ".mypy_cache/m.json")
            clean_candidate(root / "candidate", root / "published")
            self.assertEqual({p.name for p in (root / "published").rglob("*")}, {"a.py"})


if __name__ == "__main__":
    unittest.main()
