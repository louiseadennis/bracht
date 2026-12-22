"""Regression tests for the example worlds.

Each example world is run non-interactively in a subprocess, and its full
output is compared against a saved snapshot in tests/expected/.  Any change
in behaviour (or in what is printed) makes the test fail and shows a diff.

Task worlds (examples/task_world/task_world_*.py, found automatically) are
run for a few seeds, and a trace of what the agents do is compared instead
of their printed output - see TASK_RUNNER below.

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


# Task worlds print very different amounts (task_world_base prints almost
# nothing, the others megabytes), so instead of their printed output we
# snapshot a trace of what the agents do: every acceptance, rejection and
# piece of work, by iteration and agent, plus the final counts.  The world's
# own printing is suppressed.
TASK_WORLD_DIR = os.path.join(REPO_ROOT, "examples", "task_world")
TASK_WORLD_SEEDS = [0, 1]
NOT_TASK_WORLDS = {"task_world_generic", "task_world_responsibilities"}

TASK_RUNNER = """
import sys, os, io, contextlib
sys.path.insert(0, {root!r})
sys.path.insert(0, '.')
import {module} as mod

COLOURS = ('red', 'green', 'blue')
for seed in {seeds!r}:
    world = mod.{module}(seed, os.devnull)
    world.interactive = False
    world.output_level = 0
    for agent in world.agents:
        agent.setOutputLevel(0)
    trace = []
    original_do = world.do
    def do(agent, task, original_do=original_do, world=world, trace=trace):
        if task.name == "broadcast" and task.message.name in ("accept", "not_accept"):
            trace.append(f"{{world.iterations}} {{agent.name}} {{task.message.name}} {{task.message.responsibility}}")
        elif task.name.split("_")[0] in COLOURS:
            trace.append(f"{{world.iterations}} {{agent.name}} works {{task.name}}")
        original_do(agent, task)
    world.do = do
    with contextlib.redirect_stdout(io.StringIO()):
        world.run()
    names = [p.name for p in world.perceptions]
    print(f"seed {{seed}}")
    print("\\n".join(trace))
    print(f"done: {{sum(1 for n in names if n.startswith('done_'))}}")
    for colour in COLOURS:
        print(f"unfinished {{colour}}: {{sum(1 for n in names if n.startswith(colour + '_'))}}")
"""


def task_world_modules():
    return sorted(f[:-3] for f in os.listdir(TASK_WORLD_DIR)
                  if f.startswith("task_world_") and f.endswith(".py")
                  and f[:-3] not in NOT_TASK_WORLDS)


def run_task_world(module):
    """Run a task world for each seed and return its behaviour trace."""
    result = subprocess.run(
        [sys.executable, "-c", TASK_RUNNER.format(root=REPO_ROOT, module=module,
                                                  seeds=TASK_WORLD_SEEDS)],
        cwd=TASK_WORLD_DIR,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=300,
    )
    return result.stdout + f"\n[exit code {result.returncode}]\n"


class ExampleWorldTests(unittest.TestCase):
    maxDiff = None


def make_test(module, run):
    def test(self):
        actual = run()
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
    setattr(ExampleWorldTests, "test_" + _module,
            make_test(_module, lambda d=_directory, m=_module, c=_cls: run_world(d, m, c)))

for _module in task_world_modules():
    setattr(ExampleWorldTests, "test_" + _module,
            make_test(_module, lambda m=_module: run_task_world(m)))


if __name__ == "__main__":
    unittest.main()
