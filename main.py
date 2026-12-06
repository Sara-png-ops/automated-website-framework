"""Command-line entry point: configure the run and execute pytest from the project root."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def parse_args(argv: list[str] | None = None) -> tuple[argparse.Namespace, list[str]]:
    parser = argparse.ArgumentParser(
        description="Automated Website Testing Framework",
        epilog="Unrecognised arguments are passed to pytest (for example: -k links).",
    )
    parser.add_argument("--url", help="website to test (default: bundled demo site)")
    parser.add_argument("--browser", choices=("chromium", "firefox", "webkit"))
    parser.add_argument("--pages", help='comma-separated paths, e.g. "/,/about"')
    parser.add_argument("--headed", action="store_true", help="show the browser window")
    return parser.parse_known_args(argv)


def main(argv: list[str] | None = None) -> int:
    args, pytest_args = parse_args(argv)
    for name, value in (("BASE_URL", args.url), ("BROWSER_NAME", args.browser),
                        ("TEST_PAGES", args.pages)):
        if value:
            os.environ[name] = value
    if args.headed:
        os.environ["HEADLESS"] = "false"

    try:
        import pytest
        import playwright  # noqa: F401
    except ImportError as exc:
        print(f"Missing dependency: {exc.name}. Run: pip install -r requirements.txt", file=sys.stderr)
        return 2

    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT))
    return int(pytest.main(pytest_args))


if __name__ == "__main__":
    sys.exit(main())
