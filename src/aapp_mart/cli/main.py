"""AAPP-MART command-line interface."""

from __future__ import annotations

import argparse
import sys

from aapp_mart.config import ConfigurationError, load_settings


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(prog="aapp-mart")

    parser.add_argument(
        "--version",
        action="store_true",
        help="Display the application version.",
    )

    parser.add_argument(
        "--check-config",
        action="store_true",
        help="Load and validate local application configuration.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Execute the command-line interface."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.version:
        print("0.0.3")
        return 0

    if args.check_config:
        try:
            settings = load_settings()
        except ConfigurationError as exc:
            print(
                f"Configuration error: {exc}",
                file=sys.stderr,
            )
            return 1

        print("Configuration is valid.")
        print(f"Host: {settings.host}")
        print(f"Port: {settings.port}")
        print(f"Reload: {settings.reload}")
        print(f"Log level: {settings.log_level}")
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
