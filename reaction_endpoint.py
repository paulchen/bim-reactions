#!/usr/bin/env python3
"""Launch the service directly from a source checkout."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from bim_reactions.__main__ import main
from bim_reactions.app import create_app
from bim_reactions.reactions.ride import reactions_for
from bim_reactions.reactions.text import text_reactions_for


if __name__ == "__main__":
    main()
