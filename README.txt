To run - go into a sub-directory of examples and run a world program

e.g.,

in examples/dingstuff

python3 dingstuff_world.py

To run the regression tests (from the top-level directory):

python3 -m unittest tests.test_examples -v

These run the dingstuff and care home worlds non-interactively and compare
their output with the snapshots in tests/expected/.  If a change in output
is intended, regenerate the snapshots and check them with git diff:

UPDATE_SNAPSHOTS=1 python3 -m unittest tests.test_examples

WHAT NEXT:   Need to deal with heirarchies. (did I do this?)
WHAT NEXT:   Add not accepting tasks.
