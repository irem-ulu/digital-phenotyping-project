"""Allow `python -m dpm` as an alias for the installed `dpm` entry point."""

from .cli import app


if __name__ == "__main__":
    app()
