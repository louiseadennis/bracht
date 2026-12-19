"""Regression tests for the example worlds.

Each example world is run non-interactively in a subprocess, and its full
output is compared against a saved snapshot in tests/expected/.  Any change
in behaviour (or in what is printed) makes the test fail and shows a diff.

Run from the repository root:

    python3 -m unittest tests.test_examples -v

When a change in output is intended, regenerate the snapshots and review
the differences with git diff before committing them:

    UPDATE_SNAPSHOTS=1 python3 -m unittest tests.test_examples
"""

import difflib
import os
import re
import subprocess
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECTED_DIR = os.path.join(REPO_ROOT, "tests", "expected")

# (example directory, module name, world class name)
WORLDS = [
    ("dingstuff", "dingstuff_world", "dingstuff_world"),
    ("care_home", "care_home_world_simple_cleaning_fails", "care_home_world"),
    ("care_home", "care_home_world_simple_cleaning_works", "care_home_world"),
    ("care_home", "care_home_world_mixed_locations", "care_home_world"),
    ("care_home", "care_home_world_dgc", "care_home_world"),
    ("care_home", "care_home_world_no_defaults", "care_home_world"),
    ("care_home", "care_home_world_reject", "care_home_world"),
    ("care_home", "care_home_world_asymmetric", "care_home_world"),
    ("care_home", "care_home_world_delegate_accept", "care_home_world"),
]

RUNNER = """
import sys
sys.path.insert(0, {root!r})
import {module} as mod
world = mod.{cls}()
world.interactive = False
world.run()
"""

# Object reprs such as <Foo object at 0x10a2b3c4d> differ between runs.
ADDRESS_RE = re.compile(r" at 0x[0-9a-fA-F]+")


def run_world(directory, module, cls):
    """Run a world and return its combined stdout/stderr, normalised."""
    result = subprocess.run(
        [sys.executable, "-c", RUNNER.format(root=REPO_ROOT, module=module, cls=cls)],
        cwd=os.path.join(REPO_ROOT, "examples", directory),
        stdin=subprocess.DEVNULL,  # an unexpected input() fails rather than hangs
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=120,
    )
    output = ADDRESS_RE.sub(" at 0x...", result.stdout)
    return output + f"\n[exit code {result.returncode}]\n"


class ExampleWorldTests(unittest.TestCase):
    maxDiff = None


def make_test(directory, module, cls):
    def test(self):
        actual = run_world(directory, module, cls)
        path = os.path.join(EXPECTED_DIR, module + ".txt")
        if os.environ.get("UPDATE_SNAPSHOTS") or not os.path.exists(path):
            os.makedirs(EXPECTED_DIR, exist_ok=True)
            with open(path, "w") as f:
                f.write(actual)
            if not os.environ.get("UPDATE_SNAPSHOTS"):
                self.skipTest(f"no snapshot existed; created {path}")
            return
        with open(path) as f:
            expected = f.read()
        if actual != expected:
            diff = "".join(difflib.unified_diff(
                expected.splitlines(keepends=True),
                actual.splitlines(keepends=True),
                fromfile=f"expected/{module}.txt",
                tofile="actual",
            ))
            self.fail(f"Output of {module} changed:\n{diff}")
    return test


for _directory, _module, _cls in WORLDS:
    setattr(ExampleWorldTests, "test_" + _module, make_test(_directory, _module, _cls))


if __name__ == "__main__":
    unittest.main()
