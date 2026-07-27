"""Cho phép chạy `python -m stackelberg`."""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
