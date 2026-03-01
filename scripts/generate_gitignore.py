#!/usr/bin/env python3
"""
generate_gitignore.py — Generates .gitignore files by combining stack-specific patterns.

Runs fully offline using Python stdlib only — no pip install required.

Usage:
    python scripts/generate_gitignore.py --list
    python scripts/generate_gitignore.py --stacks python macos vscode --output .gitignore
    python scripts/generate_gitignore.py --stacks node docker --dry-run
    python scripts/generate_gitignore.py --stacks python --output .gitignore --force

Exit codes:
    0  Success
    1  Unknown stack or invalid output path
"""

import argparse
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Stack patterns — inline, no network required
# ---------------------------------------------------------------------------

STACKS: dict[str, dict] = {
    "python": {
        "description": "Python projects (virtualenv, cache, build artifacts)",
        "patterns": [
            "# Python",
            "__pycache__/",
            "*.py[cod]",
            "*$py.class",
            "*.so",
            ".Python",
            "build/",
            "develop-eggs/",
            "dist/",
            "downloads/",
            "eggs/",
            ".eggs/",
            "lib/",
            "lib64/",
            "parts/",
            "sdist/",
            "var/",
            "wheels/",
            "share/python-wheels/",
            "*.egg-info/",
            ".installed.cfg",
            "*.egg",
            "MANIFEST",
            ".env",
            ".venv",
            "env/",
            "venv/",
            "ENV/",
            "env.bak/",
            "venv.bak/",
            ".pytest_cache/",
            ".mypy_cache/",
            ".dmypy.json",
            "dmypy.json",
            ".ruff_cache/",
            ".coverage",
            ".coverage.*",
            "htmlcov/",
            ".tox/",
            ".nox/",
            "coverage.xml",
            "*.cover",
            "*.py,cover",
            ".hypothesis/",
            "profile_default/",
            "ipython_config.py",
            "*.ipynb_checkpoints",
            "celerybeat-schedule",
            "celerybeat.pid",
            "*.sage.py",
            ".pdm.toml",
            "__pypackages__/",
            "site/",
            ".pytype/",
            "cython_debug/",
        ],
    },
    "node": {
        "description": "Node.js projects (npm, yarn, pnpm, bun)",
        "patterns": [
            "# Node.js",
            "node_modules/",
            "npm-debug.log*",
            "yarn-debug.log*",
            "yarn-error.log*",
            "pnpm-debug.log*",
            ".npm",
            ".yarn/cache",
            ".yarn/unplugged",
            ".yarn/build-state.yml",
            ".yarn/install-state.gz",
            ".pnp.*",
            ".node_repl_history",
            "*.tsbuildinfo",
            ".next/",
            ".nuxt/",
            ".vuepress/dist",
            ".cache/",
            "dist/",
            "build/",
            ".env.local",
            ".env.development.local",
            ".env.test.local",
            ".env.production.local",
            ".vercel",
            ".turbo",
        ],
    },
    "java": {
        "description": "Java/Kotlin projects (Maven, Gradle)",
        "patterns": [
            "# Java",
            "*.class",
            "*.log",
            "*.jar",
            "*.war",
            "*.nar",
            "*.ear",
            "*.zip",
            "*.tar.gz",
            "*.rar",
            "hs_err_pid*",
            "replay_pid*",
            "target/",
            ".mvn/timing.properties",
            ".mvn/wrapper/maven-wrapper.jar",
            "# Gradle",
            ".gradle/",
            "build/",
            "gradle-app.setting",
            "!gradle-wrapper.jar",
            ".gradletasknamecache",
            "local.properties",
        ],
    },
    "go": {
        "description": "Go projects",
        "patterns": [
            "# Go",
            "*.exe",
            "*.exe~",
            "*.dll",
            "*.so",
            "*.dylib",
            "*.test",
            "*.out",
            "go.work",
            "vendor/",
        ],
    },
    "rust": {
        "description": "Rust/Cargo projects",
        "patterns": [
            "# Rust",
            "debug/",
            "target/",
            "Cargo.lock",
            "**/*.rs.bk",
            "*.pdb",
        ],
    },
    "macos": {
        "description": "macOS system files",
        "patterns": [
            "# macOS",
            ".DS_Store",
            ".AppleDouble",
            ".LSOverride",
            "Icon",
            "._*",
            ".DocumentRevisions-V100",
            ".fseventsd",
            ".Spotlight-V100",
            ".TemporaryItems",
            ".Trashes",
            ".VolumeIcon.icns",
            ".com.apple.timemachine.donotpresent",
            ".AppleDB",
            ".AppleDesktop",
            "Network Trash Folder",
            "Temporary Items",
            ".apdisk",
        ],
    },
    "windows": {
        "description": "Windows system files",
        "patterns": [
            "# Windows",
            "Thumbs.db",
            "Thumbs.db:encryptable",
            "ehthumbs.db",
            "ehthumbs_vista.db",
            "*.stackdump",
            "[Dd]esktop.ini",
            "$RECYCLE.BIN/",
            "*.cab",
            "*.msi",
            "*.msix",
            "*.msm",
            "*.msp",
            "*.lnk",
        ],
    },
    "vscode": {
        "description": "Visual Studio Code editor files",
        "patterns": [
            "# VS Code",
            ".vscode/*",
            "!.vscode/settings.json",
            "!.vscode/tasks.json",
            "!.vscode/launch.json",
            "!.vscode/extensions.json",
            "!.vscode/*.code-snippets",
            ".history/",
            "*.vsix",
        ],
    },
    "jetbrains": {
        "description": "JetBrains IDEs (IntelliJ, PyCharm, WebStorm, etc.)",
        "patterns": [
            "# JetBrains",
            ".idea/",
            "*.iml",
            "*.iws",
            "*.ipr",
            "out/",
            ".idea_modules/",
            "atlassian-ide-plugin.xml",
            "com_crashlytics_export_strings.xml",
            "crashlytics.properties",
            "crashlytics-build.properties",
            "fabric.properties",
        ],
    },
    "docker": {
        "description": "Docker and container tooling",
        "patterns": [
            "# Docker",
            ".docker/",
            "docker-compose.override.yml",
            ".dockerenv",
        ],
    },
    "terraform": {
        "description": "Terraform / OpenTofu infrastructure",
        "patterns": [
            "# Terraform",
            ".terraform/",
            ".terraform.lock.hcl",
            "terraform.tfstate",
            "terraform.tfstate.*",
            "crash.log",
            "crash.*.log",
            "*.tfvars",
            "*.tfvars.json",
            "override.tf",
            "override.tf.json",
            "*_override.tf",
            "*_override.tf.json",
            ".terraformrc",
            "terraform.rc",
        ],
    },
    "secrets": {
        "description": "Common secret and credential file patterns (always include)",
        "patterns": [
            "# Secrets and credentials — NEVER commit these",
            ".env",
            ".env.*",
            "!.env.example",
            "!.env.template",
            "*.pem",
            "*.key",
            "*.p12",
            "*.pfx",
            "*.cer",
            "*.crt",
            "secrets.yml",
            "secrets.yaml",
            "secrets.json",
            "*_rsa",
            "*_rsa.pub",
            "*_ed25519",
            "*_ed25519.pub",
            ".htpasswd",
            "credentials.json",
            "service-account*.json",
            "gcp-*.json",
            "aws-credentials",
            "~/.aws/credentials",
        ],
    },
}

# ---------------------------------------------------------------------------
# Generation
# ---------------------------------------------------------------------------

HEADER = """\
# .gitignore
# Generated by generate_gitignore.py
# Stacks: {stacks}
#
# Review and customise before committing.
# Keep this file in version control.

"""


def generate_gitignore(stacks: list[str]) -> tuple[str, list[str]]:
    """
    Build gitignore content for the given stack names.

    Returns:
        (content, errors)
    """
    errors = []
    unknown = [s for s in stacks if s not in STACKS]
    if unknown:
        errors.append(
            f"Unknown stack(s): {', '.join(unknown)}\n"
            f"  Available: {', '.join(sorted(STACKS))}"
        )
        return "", errors

    sections = [HEADER.format(stacks=", ".join(stacks))]
    seen: set[str] = set()

    for stack in stacks:
        section_lines = []
        for pattern in STACKS[stack]["patterns"]:
            if pattern not in seen or pattern.startswith("#"):
                section_lines.append(pattern)
                seen.add(pattern)
        sections.append("\n".join(section_lines))
        sections.append("")  # blank line between sections

    return "\n".join(sections).rstrip() + "\n", []


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate .gitignore files offline by combining stack patterns.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python scripts/generate_gitignore.py --list\n"
            "  python scripts/generate_gitignore.py --stacks python macos vscode --output .gitignore\n"
            "  python scripts/generate_gitignore.py --stacks node docker --dry-run\n"
            "  python scripts/generate_gitignore.py --stacks python --output .gitignore --force"
        ),
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available stacks and exit",
    )
    parser.add_argument(
        "--stacks",
        nargs="+",
        metavar="STACK",
        help="One or more stacks to combine",
    )
    parser.add_argument(
        "--output",
        metavar="PATH",
        help="Output file path (default: stdout)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the content without writing to disk",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing output file without prompting",
    )

    args = parser.parse_args()

    if args.list:
        print("Available stacks:\n")
        max_len = max(len(k) for k in STACKS)
        for name, info in sorted(STACKS.items()):
            print(f"  {name:<{max_len}}  {info['description']}")
        return 0

    if not args.stacks:
        parser.print_help(sys.stderr)
        print("\nError: --stacks is required (or use --list to see options).", file=sys.stderr)
        return 2

    content, errors = generate_gitignore(args.stacks)
    if errors:
        for err in errors:
            print(f"Error: {err}", file=sys.stderr)
        return 1

    if args.dry_run or not args.output:
        print(content, end="")
        return 0

    output_path = Path(args.output)

    # Safety check: do not silently overwrite
    if output_path.exists() and not args.force:
        print(
            f"Error: {output_path} already exists. Use --force to overwrite.",
            file=sys.stderr,
        )
        return 1

    try:
        output_path.write_text(content, encoding="utf-8")
    except OSError as exc:
        print(f"Error writing to {output_path}: {exc}", file=sys.stderr)
        return 1

    print(f"Written: {output_path} ({len(content.splitlines())} lines, stacks: {', '.join(args.stacks)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
