"""Replay a pinned upstream plain-text slug suite against the installed source tree."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from outline_toc import _fragment


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path, help="github-slugger 2.0.0 checkout")
    args = parser.parse_args()
    data = (args.upstream / "test" / "fixtures.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != "26e59aec9fb3adee7a56445049ef2d537126b28581802903b529d2556778b248":
        parser.error("fixture file differs from the pinned github-slugger 2.0.0 release")
    cases = json.loads(data)
    used = {}
    failures = []
    for case in cases:
        if _fragment(case["input"], used) != case["expected"]:
            failures.append(case["name"])
    print(json.dumps({"total": len(cases), "matched": len(cases) - len(failures), "failures": failures}))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
