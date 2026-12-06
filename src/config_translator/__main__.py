"""Allow the package to be started with python -m config_translator."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
