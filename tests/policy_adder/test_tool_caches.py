import tempfile
import unittest
from pathlib import Path

from policyweave.core.artifacts import files
from policyweave.core.artifacts import save
from policyweave.policy_adder.harness import new_files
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


class GitignoreTests(unittest.TestCase):
    def port(self, directory, gitignore):
        root = Path(directory)
        write(root / "original", "app.py")
        if gitignore is not None:
            (root / "original/.gitignore").write_text(gitignore)
        write(root / "candidate", "app.py")
        save(root / "source.json", dict(files=files(root / "original")))
        return root

    def test_tool_output_ignored_by_the_original_gitignore_is_not_a_new_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.port(directory, ".hypothesis/\n.coverage\n*.egg-info/\n")
            write(root / "candidate", ".hypothesis/d/x", ".coverage", "app.egg-info/PKG-INFO", "extra.py")
            self.assertEqual(new_files(root, root / "candidate"), ["extra.py"])

    def test_gitignore_edited_by_the_candidate_does_not_hide_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.port(directory, None)
            write(root / "candidate", "extra.py", "other.txt")
            (root / "candidate/.gitignore").write_text("*\n")
            self.assertEqual(new_files(root, root / "candidate"), [".gitignore", "extra.py", "other.txt"])
            (root / "original/.gitignore").write_text("other.txt\n")
            save(root / "source.json", dict(files=files(root / "original")))
            (root / "candidate/.gitignore").write_text("*\n")
            self.assertEqual(new_files(root, root / "candidate"), ["extra.py"])


if __name__ == "__main__":
    unittest.main()
