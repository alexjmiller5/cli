"""CHANGEME one sentence: what it does for the person running it."""

import argparse
import json
import os
import shutil
import sys
import tomllib
from pathlib import Path

NAME = "CHANGEME"
VERSION = "0.1.0"
DEFAULTS = {"items": ["first", "second"]}  # example; every key also documents its type

EPILOG = f"""examples:
  {NAME} list              show the items
  {NAME} list --json       the same for scripts
  {NAME} remove first      say what would go, ask once, then remove it

config: ~/.config/{NAME}/config.toml, or --config FILE, or ${NAME.upper().replace("-", "_")}_CONFIG
exit codes: 0 done, 1 failed or not fully done, 2 wrong usage"""


class Failure(Exception):
    """An expected problem. The message says what went wrong and what to do about it."""


def load_config(path=None):
    chosen = path or os.environ.get(NAME.upper().replace("-", "_") + "_CONFIG")
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    target = Path(chosen or f"{base}/{NAME}/config.toml")
    try:
        data = tomllib.loads(target.read_text())
    except FileNotFoundError:
        if chosen:
            raise Failure(f"no config at {target}") from None
        return dict(DEFAULTS)
    except (OSError, ValueError) as error:
        raise Failure(f"{target}: {error}") from None
    for key, value in data.items():
        if key not in DEFAULTS:
            raise Failure(f"{target}: unknown setting {key!r}; known: {', '.join(DEFAULTS)}")
        if type(value) is not type(DEFAULTS[key]):
            raise Failure(f"{target}: {key} must be a {type(DEFAULTS[key]).__name__}")
    return {**DEFAULTS, **data}


def progress(text):
    """One live line on stderr, for anything over about two seconds. progress("") clears it."""
    if sys.stderr.isatty():
        width = shutil.get_terminal_size().columns - 1
        print(f"\r\033[K{text[:width]}", end="", file=sys.stderr, flush=True)


def confirm(question, yes):
    """True to go ahead. Never waits for an answer nobody can give."""
    if yes:
        return True
    if not sys.stdin.isatty():
        raise Failure("nothing changed; run it in a terminal or add --yes")
    print(f"{question} [y/N] ", end="", file=sys.stderr, flush=True)
    return sys.stdin.readline().strip().lower() in ("y", "yes")


def cmd_list(args, config):
    if args.json:
        print(json.dumps({"items": config["items"]}))
    else:
        print("\n".join(config["items"]))
    return 0


def cmd_remove(args, config):
    if args.item not in config["items"]:
        raise Failure(f"no item {args.item!r}; see `{NAME} list`")
    print(f"would remove {args.item}", file=sys.stderr)
    if not confirm("Remove it for good?", args.yes):
        print("nothing changed", file=sys.stderr)
        return 1
    print(f"removed {args.item}")
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog=NAME, description=__doc__, epilog=EPILOG, allow_abbrev=False,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", action="version", version=f"{NAME} {VERSION}")
    parser.add_argument("--config", metavar="FILE", help="settings file")
    commands = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    command = commands.add_parser("list", help="show the items", allow_abbrev=False)
    command.add_argument("--json", action="store_true", help="machine-readable output")
    command.set_defaults(run=cmd_list)

    command = commands.add_parser("remove", help="remove one item (asks first)", allow_abbrev=False)
    command.add_argument("item")
    command.add_argument("--yes", action="store_true", help="do not ask")
    command.set_defaults(run=cmd_remove)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.run(args, load_config(args.config))
    except Failure as error:
        progress("")
        print(f"{NAME}: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        progress("")
        print(f"{NAME}: stopped", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
