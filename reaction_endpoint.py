#!/usr/bin/env python3
"""Launch the service directly from a source checkout."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from bim_reactions.__main__ import main
from bim_reactions.app import create_app
from bim_reactions.reactions.ride import reactions_for
from bim_reactions.reactions.text import text_reactions_for

__all__ = ["create_app", "main", "reactions_for", "text_reactions_for"]

if __name__ == "__main__":
    main()
