"""Generate a fixed, reviewable offline CI workflow without writing files."""
import argparse

WORKFLOW = """name: Forge offline checks
on:
  pull_request:
permissions:
  contents: read
jobs:
  regression:
    runs-on: ubuntu-24.04
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683
        with:
          persist-credentials: false
      - run: python3 -m unittest discover -s tests -v
      - run: python3 -m botplugins preview issues examples/issue.json --repo demo/project
"""

def main():
    parser = argparse.ArgumentParser(description="Print a reviewable workflow template")
    parser.parse_args()
    print(WORKFLOW, end="")

if __name__ == "__main__":
    main()
