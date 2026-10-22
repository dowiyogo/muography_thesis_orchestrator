"""Stage 00: import optional figures-of-merit artifacts from Meiga."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from orchestrator.fom import resolve_meiga_root, sync_fom_artifacts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--meiga-root", type=Path)
    parser.add_argument("--paths", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--beamer-dir", type=Path)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    root = resolve_meiga_root(args.meiga_root, args.paths)
    sync_fom_artifacts(root, args.output_dir, args.beamer_dir)


if __name__ == "__main__":
    main()
