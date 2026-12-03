"""Safely parse Repo360 slash commands from GitHub Issue comment text."""

from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass
from typing import Dict

SUPPORTED_COMMANDS = ("audit", "activity", "runners", "finops", "dora", "bypass", "all")
_CMD_RE = re.compile(r"^/(audit|activity|runners|finops|dora|bypass|all)(?:\s+(.*))?$", re.IGNORECASE)
_ORG_FLAG_RE = re.compile(r"(?:^|\s)--org(?:=|\s+)([A-Za-z0-9][A-Za-z0-9,._-]*)(?:\s|$)")


@dataclass(frozen=True)
class ParsedCommand:
    """Structured result of parsing a slash command."""

    triggered: bool
    command: str
    org: str
    flags: Dict[str, str]


def parse_comment(body: str, default_org: str = "") -> ParsedCommand:
    """Parse the first line of an issue comment for a supported Repo360 slash command."""
    first_line = (body or "").strip().splitlines()[0].strip() if (body or "").strip() else ""
    match = _CMD_RE.match(first_line)
    if not match:
        return ParsedCommand(
            triggered=False,
            command="",
            org="",
            flags={f"collect_{c}": "false" for c in SUPPORTED_COMMANDS if c != "all"},
        )

    cmd = match.group(1).lower()
    rest = (match.group(2) or "").strip()
    org_match = _ORG_FLAG_RE.search(rest)
    org = org_match.group(1).strip(",") if org_match else default_org.strip()

    flags = {
        f"collect_{name}": ("true" if (cmd == "all" or cmd == name) else "false")
        for name in SUPPORTED_COMMANDS
        if name != "all"
    }
    return ParsedCommand(triggered=True, command=cmd, org=org, flags=flags)


def write_github_outputs(parsed: ParsedCommand, output_path: str) -> None:
    """Write parsed fields to GITHUB_OUTPUT safely."""
    lines = [
        f"triggered={'true' if parsed.triggered else 'false'}",
        f"command={parsed.command}",
        f"org={parsed.org}",
    ]
    for key, val in parsed.flags.items():
        lines.append(f"{key}={val}")

    with open(output_path, "a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def main() -> int:
    """CLI entrypoint for GitHub Actions step."""
    comment_body = os.environ.get("COMMENT_BODY", "")
    default_org = os.environ.get("DEFAULT_ORG", "")
    parsed = parse_comment(comment_body, default_org=default_org)

    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        write_github_outputs(parsed, output_path)
    else:
        print(parsed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
