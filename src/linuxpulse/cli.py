import argparse
import sys
from enum import IntEnum
from importlib.metadata import version

from linuxpulse.formatters.json import format_json
from linuxpulse.formatters.text import format_text
from linuxpulse.services.diagnostics import SECTIONS, collect_system_report


class ExitCode(IntEnum):
    OK = 0
    FAILED = 1
    USAGE = 2  # argparse
    PARTIAL = 3


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="linuxpulse",
        allow_abbrev=False,
        description="Read-only Linux host diagnostics.",
    )
    parser.add_argument(
        "section", nargs="?", choices=SECTIONS, help="Show only this section"
    )
    parser.add_argument(
        "--version", action="version", version=f"LinuxPulse v{version('linuxpulse')}"
    )
    parser.add_argument("--json", action="store_true", help="Write a JSON document")
    args = parser.parse_args(argv)
    if sys.platform != "linux":
        print("LinuxPulse requires Linux or WSL.", file=sys.stderr)
        return ExitCode.FAILED
    report = collect_system_report(args.section)
    render = format_json if args.json else format_text
    try:
        print(render(report, args.section), flush=True)
    except (OSError, UnicodeError) as error:
        print(f"Cannot write report: {error}", file=sys.stderr)
        return ExitCode.FAILED
    if not report.warnings:
        return ExitCode.OK
    return (
        ExitCode.PARTIAL
        if any(getattr(report, key) is not None for key in SECTIONS)
        else ExitCode.FAILED
    )
