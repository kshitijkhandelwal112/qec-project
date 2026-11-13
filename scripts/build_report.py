"""Build REPORT.md from docs/report_template.md and the saved results (Phase 11).

No number of the report is typed by hand: qec.report reads results/ and logs/learning_log.md and
fills the placeholders of the template. A test (tests/test_report.py) fails if REPORT.md is not
what this script would write.

Usage:
  python scripts/build_report.py           # write REPORT.md
  python scripts/build_report.py --check   # exit 1 if REPORT.md is out of date; writes nothing
"""

import argparse
import sys

from qec import provenance, report


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="only compare; exit 1 if REPORT.md is out of date")
    args = parser.parse_args()
    target = provenance.REPO_ROOT / "REPORT.md"
    text = report.build(provenance.REPO_ROOT)
    if args.check:
        if not target.exists() or target.read_text() != text:
            print("REPORT.md is out of date: run python scripts/build_report.py")
            return 1
        print("REPORT.md is up to date")
        return 0
    target.write_text(text)
    print(f"wrote {target} ({len(text.splitlines())} lines)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
