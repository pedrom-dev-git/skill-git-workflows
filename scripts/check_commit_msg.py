#!/usr/bin/env python3
"""
check_commit_msg.py — Validates commit messages against the Conventional Commits spec.

Usage:
    python scripts/check_commit_msg.py "feat(auth): add login"
    python scripts/check_commit_msg.py --file .git/COMMIT_EDITMSG

As a git hook (commit-msg):
    python scripts/check_commit_msg.py --file "$1" || exit 1

Exit codes:
    0  Valid commit message
    1  Invalid commit message
    2  Wrong usage (bad arguments)

Conventional Commits spec: https://www.conventionalcommits.org/en/v1.0.0/
"""

import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

ALLOWED_TYPES = {
    "feat", "fix", "docs", "style", "refactor",
    "perf", "test", "build", "ci", "chore", "revert",
}

# Regex: type(scope)!: description
# Groups: 1=type, 2=scope (optional, without parens), 3=breaking (! or empty), 4=description
COMMIT_RE = re.compile(
    r"^(?P<type>[a-z]+)"
    r"(?:\((?P<scope>[^)]+)\))?"
    r"(?P<breaking>!)?"
    r": (?P<description>.+)$"
)

MAX_SUBJECT_LEN = 72   # Recommended max for subject line
MIN_DESC_LEN = 3       # Minimum meaningful description length


# ---------------------------------------------------------------------------
# Validation logic
# ---------------------------------------------------------------------------

def validate_commit_message(message: str) -> tuple[bool, list[str], dict]:
    """
    Validate a full commit message string.

    Returns:
        (is_valid, errors, parsed_info)
        parsed_info keys: type, scope, breaking, description, has_body, has_footer
    """
    errors = []
    parsed = {}

    if not message or not message.strip():
        return False, ["Commit message is empty"], parsed

    lines = message.strip().splitlines()
    subject = lines[0].strip()

    # --- Subject line checks ---

    match = COMMIT_RE.match(subject)
    if not match:
        errors.append(
            f"Subject line does not match Conventional Commits format.\n"
            f"  Expected: type(scope)!: description\n"
            f"  Got:      {subject!r}\n"
            f"  Example:  feat(auth): add OAuth2 login"
        )
        return False, errors, parsed

    commit_type = match.group("type")
    scope = match.group("scope") or ""
    breaking = bool(match.group("breaking"))
    description = match.group("description")

    parsed = {
        "type": commit_type,
        "scope": scope,
        "breaking": breaking,
        "description": description,
    }

    if commit_type not in ALLOWED_TYPES:
        errors.append(
            f"Unknown type: {commit_type!r}\n"
            f"  Allowed types: {', '.join(sorted(ALLOWED_TYPES))}"
        )

    if len(description) < MIN_DESC_LEN:
        errors.append(
            f"Description is too short ({len(description)} chars). "
            f"Minimum is {MIN_DESC_LEN}."
        )

    if description.endswith("."):
        errors.append(
            "Description should not end with a period. "
            "Use imperative mood: 'add login', not 'Added login.'"
        )

    if description[0].isupper() and not description.startswith(("HTTP", "SQL", "API", "URL", "ID")):
        # Soft warning — not a hard error, just common convention
        errors.append(
            "Description conventionally starts with a lowercase letter. "
            f"Got: {description!r}"
        )

    if len(subject) > MAX_SUBJECT_LEN:
        errors.append(
            f"Subject line is {len(subject)} chars — recommended max is {MAX_SUBJECT_LEN}. "
            "Shorten the description or move detail to the body."
        )

    if scope and " " in scope:
        errors.append(
            f"Scope should not contain spaces: {scope!r}. "
            "Use hyphens: 'user-auth' not 'user auth'."
        )

    # --- Body/footer checks (lines after subject) ---

    has_body = False
    has_footer = False
    breaking_in_footer = False

    if len(lines) > 1:
        if lines[1].strip() != "":
            errors.append(
                "There must be a blank line between the subject and the body. "
                f"Got: {lines[1]!r} on line 2."
            )
        else:
            if len(lines) > 2:
                has_body = True
                # Check footer: look for token: value or token #value patterns
                footer_re = re.compile(r"^[A-Za-z-]+(?:: | #)")
                for line in lines[2:]:
                    if footer_re.match(line):
                        has_footer = True
                    if line.startswith("BREAKING CHANGE:"):
                        breaking_in_footer = True

    parsed["has_body"] = has_body
    parsed["has_footer"] = has_footer

    # If subject uses !, BREAKING CHANGE footer is optional but recommended
    if breaking and not breaking_in_footer and has_body:
        # Not an error, just informational (footer is optional when ! is used)
        pass

    is_valid = len(errors) == 0
    return is_valid, errors, parsed


# ---------------------------------------------------------------------------
# Report formatting
# ---------------------------------------------------------------------------

def format_report(is_valid: bool, errors: list[str], parsed: dict, message: str) -> str:
    lines = []

    if is_valid:
        lines.append("✓ Commit message is valid.")
        lines.append("")
        lines.append("Parsed:")
        lines.append(f"  Type:        {parsed.get('type', '-')}")
        lines.append(f"  Scope:       {parsed.get('scope') or '(none)'}")
        lines.append(f"  Breaking:    {'yes' if parsed.get('breaking') else 'no'}")
        lines.append(f"  Description: {parsed.get('description', '-')}")
        if parsed.get("has_body"):
            lines.append("  Body:        yes")
        if parsed.get("has_footer"):
            lines.append("  Footer:      yes")
    else:
        lines.append("✗ Commit message is invalid.")
        lines.append("")
        lines.append(f"Message: {message.splitlines()[0]!r}")
        lines.append("")
        lines.append(f"Errors ({len(errors)}):")
        for err in errors:
            for i, err_line in enumerate(err.splitlines()):
                prefix = "  - " if i == 0 else "    "
                lines.append(f"{prefix}{err_line}")
        lines.append("")
        lines.append("Format: type(scope)!: description")
        lines.append("Example: feat(auth): add OAuth2 login with Google")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    args = sys.argv[1:]

    if not args:
        print(
            "Usage:\n"
            "  python scripts/check_commit_msg.py 'feat(auth): add login'\n"
            "  python scripts/check_commit_msg.py --file .git/COMMIT_EDITMSG",
            file=sys.stderr,
        )
        return 2

    if args[0] == "--file":
        if len(args) < 2:
            print("Error: --file requires a path argument.", file=sys.stderr)
            return 2
        file_path = Path(args[1])
        if not file_path.exists():
            print(f"Error: file not found: {file_path}", file=sys.stderr)
            return 2
        message = file_path.read_text(encoding="utf-8", errors="replace")
    else:
        # Treat all remaining args as the commit message string
        message = " ".join(args)

    is_valid, errors, parsed = validate_commit_message(message)
    report = format_report(is_valid, errors, parsed, message)
    print(report)

    return 0 if is_valid else 1


if __name__ == "__main__":
    sys.exit(main())
