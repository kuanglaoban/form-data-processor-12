"""Allow running the tool as ``python -m formprocessor``."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
