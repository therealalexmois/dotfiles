"""Analyze a directory and build JSONL and HTML reports in one command."""

import argparse
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPTS = Path(__file__).resolve().parent


def main() -> None:
    """Run both tools with the current interpreter and publish their completed outputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "directory", type=Path, help="directory of Markdown and text documents"
    )
    parser.add_argument(
        "--language",
        choices=("auto", "ru", "en"),
        default="auto",
        help="formula variant",
    )
    parser.add_argument(
        "--jsonl", type=Path, required=True, help="output with a .jsonl extension"
    )
    parser.add_argument(
        "--html", type=Path, required=True, help="output with a .html extension"
    )
    args = parser.parse_args()

    if not args.directory.is_dir():
        parser.error(f"{args.directory} must be a directory")

    if args.jsonl.suffix.lower() != ".jsonl" or args.html.suffix.lower() != ".html":
        parser.error("--jsonl must end in .jsonl and --html must end in .html")

    if (
        args.jsonl.is_dir()
        or args.html.is_dir()
        or args.jsonl.resolve() == args.html.resolve()
    ):
        parser.error("--jsonl and --html must point to separate files")

    try:
        with (
            TemporaryDirectory(dir=args.jsonl.parent) as jsonl_dir,
            TemporaryDirectory(dir=args.html.parent) as html_dir,
        ):
            jsonl = Path(jsonl_dir) / "scores.jsonl"
            html = Path(html_dir) / "report.html"

            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    SCRIPTS / "analyze.py",
                    args.directory,
                    "--language",
                    args.language,
                    "--output",
                    jsonl,
                ],
                check=True,
            )
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    SCRIPTS / "visualize.py",
                    jsonl,
                    "--output",
                    html,
                ],
                check=True,
            )

            jsonl.replace(args.jsonl)
            html.replace(args.html)
    except subprocess.CalledProcessError as error:
        parser.exit(error.returncode)
    except OSError as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
