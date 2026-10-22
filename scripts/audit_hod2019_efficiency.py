#!/usr/bin/env python3
"""CLI entrypoint for the conservative Hod2019 efficiency audit."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from orchestrator.hod2019_efficiency_audit import main as run

    run()


if __name__ == "__main__":
    main()
