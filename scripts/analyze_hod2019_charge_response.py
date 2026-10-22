#!/usr/bin/env python3
"""CLI entrypoint for the Hod2019 integrated-charge response study."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from orchestrator.hod2019_response import main as run

    run()

if __name__ == "__main__":
    main()
