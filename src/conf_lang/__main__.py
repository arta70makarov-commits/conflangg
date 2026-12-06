"""Entry point that enables ``python -m conf_lang``."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
