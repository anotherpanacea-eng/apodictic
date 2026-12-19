#!/usr/bin/env python3
"""
ai_prose_book_scale_audit.py — SETEC subprocess shim.

Book-scale vocabulary range, word recurrence and local predictability of one
book-length manuscript, positioned against a writer-supplied reference shelf
(token lens only). Forwards to SETEC Voiceprint's
`book_scale_coherence_audit.py` (Spec 85). Descriptive only: see
ai-prose-calibration.md "Book-Scale Appendix" for the audit-level contract.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from setec_runner import run_surface_cli  # noqa: E402

SURFACE = "book_scale_coherence_audit"


def main(argv: list[str]) -> int:
    # Same route as the other Layer A shims: SETEC's normalized dispatcher
    # resolves the surface, enforces its version floor and returns the
    # schema_version 1.0 envelope.
    return run_surface_cli(SURFACE, argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
