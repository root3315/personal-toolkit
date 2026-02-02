#!/usr/bin/env python3
"""
personal-toolkit: A collection of scripts, utilities, and automations
for daily developer workflows.
"""

import argparse
import csv
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import textwrap
from datetime import datetime
from pathlib import Path


def banner(title):
    """Print a formatted banner."""
    width = 60
    print(f"\n{'=' * width}")
    print(f"  {title}")
    print(f"{'=' * width}\n")


def file_watcher(directory, extensions=None):
    """Watch a directory for files matching extensions and report stats."""
    directory = Path(directory)
    if not directory.exists():
        print(f"Error: Directory '{directory}' does not exist.")
        return

    if extensions:
        extensions = {e if e.startswith('.') else f'.{e}' for e in extensions}

    stats = {"total_files": 0, "total_size": 0, "by_extension": {}}
    file_list = []

    for root, _, files in os.walk(directory):
        for fname in files:
            fpath = Path(root) / fname
            ext = fpath.suffix.lower()

            if extensions and ext not in extensions:
                continue

            stats["total_files"] += 1
            size = fpath.stat().st_size
            stats["total_size"] += size

            if ext not in stats["by_extension"]:
                stats["by_extension"][ext] = 0
            stats["by_extension"][ext] += 1

            file_list.append((str(fpath), size, datetime.fromtimestamp(fpath.stat().st_mtime).isoformat()))

    banner("File Watcher Report")
    print(f"Directory : {directory}")
    print(f"Total files: {stats['total_files']}")
    print(f"Total size : {_human_size(stats['total_size'])}")
    print()

    print("Files by extension:")
    for ext, count in sorted(stats["by_extension"].items(), key=lambda x: x[1], reverse=True):
        print(f"  {ext or '(no ext)':<12} {count:>6} files")

    print(f"\nLargest files:")
    file_list.sort(key=lambda x: x[1], reverse=True)
    for fpath, size, mtime in file_list[:10]:
        print(f"  {_human_size(size):>10}  {mtime[:19]}  {fpath}")


def _human_size(size_bytes):
    """Convert bytes to human-readable format."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"


def env_manager(action, var_name=None, var_value=None, env_file=".env"):
    """Manage environment variables in a local .env file."""
    env_path = Path(env_file)

    if action == "list":
        if not env_path.exists():
            print(f"No {env_file} found in current directory.")
            return
        banner(f"Environment Variables ({env_file})")
        with open(env_path) as f:
            for i, line in enumerate(f, 1):
                line = line.strip()
                if line and not line.startswith("#"):
                    if "=" in line:
                        key, _, val = line.partition("=")
                        masked = val[:3] + "..." if len(val) > 6 and key.upper().endswith(
                            ("KEY", "SECRET", "TOKEN", "PASSWORD")
                        ) else val
                        print(f"  {i:>3}. {key}={masked}")
        return

    if action == "set":
        if not var_name or not var_value:
            print("Usage: toolkit env set <NAME> <VALUE>")
            return

        lines = []
        if env_path.exists():
            lines = env_path.read_text().splitlines()

        updated = False
        for i, line in enumerate(lines):
            if line.strip().startswith("#"):
                continue
            if "=" in line:
                key, _, _ = line.partition("=")
                if key.strip() == var_name:
                    lines[i] = f"{var_name}={var_value}"
                    updated = True
                    break

        if not updated:
            lines.append(f"{var_name}={var_value}")

        with open(env_path, "w") as f:
            f.write("\n".join(lines) + "\n")
        print(f"Set {var_name}={var_value} in {env_file}")
        return

    if action == "get":
        if not var_name:
            print("Usage: toolkit env get <NAME>")
            return
        if not env_path.exists():
            print(f"No {env_file} found.")
            return
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line.startswith("#") or "=" not in line:
                    continue
                key, _, val = line.partition("=")
                if key.strip() == var_name:
                    print(val)
                    return
        print(f"Variable '{var_name}' not found in {env_file}")
        return

    if action == "delete":
        if not var_name:
            print("Usage: toolkit env delete <NAME>")
            return
        if not env_path.exists():
            print(f"No {env_file} found.")
            return
        lines = env_path.read_text().splitlines()
        new_lines = []
        found = False
        for line in lines:
            if "=" in line:
                key, _, _ = line.partition("=")
                if key.strip() == var_name:
                    found = True
                    continue
            new_lines.append(line)
        if found:
            with open(env_path, "w") as f:
                f.write("\n".join(new_lines) + "\n")
            print(f"Deleted '{var_name}' from {env_file}")
        else:
            print(f"Variable '{var_name}' not found in {env_file}")
        return


def project_scaffold(name, template="python"):
    """Scaffold a new project directory structure."""
    target = Path(name)
    if target.exists():
        print(f"Error: Directory '{name}' already exists.")
        return

    banner(f"Scaffolding project: {name}")

    templates = {
        "python": {
            "dirs": [f"{name}/src/{name}", f"{name}/tests", f"{name}/docs"],
            "files": {
                f"{name}/src/{name}/__init__.py": '"""' + name + ' module."""\n\n__version__ = "0.1.0"\n',
                f"{name}/src/{name}/main.py": _python_main_template(name),
                f"{name}/tests/__init__.py": "",
                f"{name}/tests/test_main.py": _python_test_template(name),
                f"{name}/pyproject.toml": _pyproject_template(name),
                f"{name}/README.md": f"# {name}\n\nTODO: Add description.\n",
                f"{name}/.gitignore": _python_gitignore(),
            },
        },
        "bash": {
            "dirs": [f"{name}/scripts", f"{name}/config", f"{name}/logs"],
            "files": {
                f"{name}/scripts/main.sh": _bash_main_template(name),
                f"{name}/config/settings.conf": "# Configuration file\nDEBUG=false\nLOG_LEVEL=info\n",
                f"{name}/README.md": f"# {name}\n\nBash-based project.\n",
                f"{name}/.gitignore": "*.log\n.env\n",
            },
        },
    }

    tpl = templates.get(template)
    if not tpl:
        print(f"Unknown template: {template}. Available: {', '.join(templates.keys())}")
        return

    for d in tpl["dirs"]:
        Path(d).mkdir(parents=True, exist_ok=True)
        print(f"  Created: {d}/")

    for fpath, content in tpl["files"].items():
        Path(fpath).write_text(content)
        print(f"  Created: {fpath}")

    print(f"\nProject '{name}' scaffolded successfully.")


def _python_main_template(name):
    return f'''"""Main module for {name}."""


def main():
    """Entry point for {name}."""
    print("Hello from {name}!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def _python_test_template(name):
    return f'''"""Tests for {name}."""

from src.{name}.main import main


def test_main_returns_zero():
    assert main() == 0
'''


def _pyproject_template(name):
    return f'''[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.build_meta"

[project]
name = "{name}"
version = "0.1.0"
description = "TODO"
requires-python = ">=3.9"

[project.scripts]
{name} = "src.{name}.main:main"

[tool.pytest.ini_options]
testpaths = ["tests"]
'''


def _python_gitignore():
    return """__pycache__/
*.pyc
*.egg-info/
dist/
build/
.venv/
*.egg
.pytest_cache/
.mypy_cache/
"""


def _bash_main_template(name):
    return f'''#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)"

log() {{
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $*"
}}

main() {{
    log "Starting {name}..."
    log "Done."
}}

main "$@"
'''


def log_analyzer(log_file, level_filter=None, limit=20):
    """Analyze a log file for patterns and statistics."""
    path = Path(log_file)
    if not path.exists():
        print(f"Error: Log file '{log_file}' not found.")
        return

    lines = path.read_text().splitlines()
    level_counts = {}
    matching_lines = []
    level_pattern = re.compile(r'\b(DEBUG|INFO|WARN(?:ING)?|ERROR|CRITICAL|FATAL)\b', re.IGNORECASE)

    banner(f"Log Analysis: {log_file}")
    print(f"Total lines: {len(lines)}")

    for line in lines:
        m = level_pattern.search(line)
        if m:
            lvl = m.group(1).upper()
            if lvl in ("WARNING",):
                lvl = "WARN"
            if lvl in ("FATAL",):
                lvl = "CRITICAL"
            level_counts[lvl] = level_counts.get(lvl, 0) + 1

        if level_filter:
            if level_filter.upper() in line.upper():
                matching_lines.append(line)

    print("\nLog level distribution:")
    for lvl in ["DEBUG", "INFO", "WARN", "ERROR", "CRITICAL"]:
        count = level_counts.get(lvl, 0)
        if count > 0:
            pct = (count / len(lines)) * 100 if lines else 0
            bar = "#" * int(pct / 2)
            print(f"  {lvl:<12} {count:>6}  ({pct:.1f}%) {bar}")

    if level_filter and matching_lines:
        print(f"\nLines matching '{level_filter}' (last {limit}):")
        for line in matching_lines[-limit:]:
            print(f"  {line}")

    # Top repeated patterns (first 50 chars after timestamp)
    pattern_counts = {}
    for line in lines:
        key = re.sub(r'^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}[^\s]*\s*', '', line)[:60]
        if key.strip():
            pattern_counts[key] = pattern_counts.get(key, 0) + 1

    top_patterns = sorted(pattern_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    if top_patterns:
        print("\nMost repeated patterns:")
        for pattern, count in top_patterns:
            print(f"  ({count}x) {pattern[:80]}")


def git_status_report():
    """Generate a detailed git status report for the current repository."""
    result = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if result.returncode != 0:
        print("Not a git repository.")
        return

    repo_root = Path(result.stdout.strip())

    banner(f"Git Report: {repo_root.name}")

    result = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True)
    branch = result.stdout.strip()
    print(f"Branch: {branch or '(detached HEAD)'}")

    result = subprocess.run(["git", "log", "-1", "--format=%h %s (%cr)"], capture_output=True, text=True)
    if result.returncode == 0:
        print(f"Latest commit: {result.stdout.strip()}")

    result = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
    status_lines = result.stdout.strip().splitlines() if result.stdout.strip() else []

    modified = [l for l in status_lines if l.startswith(" M") or l.startswith("M ")]
    untracked = [l for l in status_lines if l.startswith("??")]
    staged = [l for l in status_lines if not l.startswith("??") and not l.startswith(" ")]

    print(f"\nWorking tree:")
    print(f"  Staged     : {len(staged)}")
    print(f"  Modified   : {len(modified)}")
    print(f"  Untracked  : {len(untracked)}")

    if untracked:
        print("\nUntracked files:")
        for line in untracked[:15]:
            print(f"  ? {line[3:]}")
        if len(untracked) > 15:
            print(f"  ... and {len(untracked) - 15} more")

    if modified:
        print("\nModified files:")
        for line in modified[:15]:
            print(f"  M {line.strip()}")

    # Commits this week
    week_ago = datetime.now().strftime("%Y-%m-%d")
    from datetime import timedelta
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    result = subprocess.run(
        ["git", "log", "--oneline", f"--since={week_ago}"],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        commits = [l for l in result.stdout.strip().splitlines() if l]
        print(f"\nCommits this week: {len(commits)}")


def todo_tracker(directory="."):
    """Scan source files for TODO/FIXME/HACK comments."""
    directory = Path(directory)
    if not directory.exists():
        print(f"Error: Directory '{directory}' does not exist.")
        return

    source_extensions = {".py", ".js", ".ts", ".tsx", ".jsx", ".sh", ".rb", ".go", ".rs", ".java", ".c", ".cpp", ".h"}
    # Match tracking keywords only in actual comments (after #, //, /*, *, --)
    todo_pattern = re.compile(
        r'(?:[#]{1,2}|//|/\*|\*|--)\s*(TODO|FIXME|HACK|XXX|NOTE)\b[:\s]*(.*)',
        re.IGNORECASE
    )

    results = {}

    for root, _, files in os.walk(directory):
        # Skip hidden dirs and common non-source directories
        rel_root = Path(root).relative_to(directory)
        if any(part.startswith(".") or part in ("node_modules", "venv", "__pycache__", ".git") for part in rel_root.parts):
            continue

        for fname in files:
            fpath = Path(root) / fname
            if fpath.suffix not in source_extensions:
                continue

            try:
                content = fpath.read_text(errors="ignore")
                for i, line in enumerate(content.splitlines(), 1):
                    m = todo_pattern.search(line)
                    if m:
                        rel = str(fpath.relative_to(directory))
                        if rel not in results:
                            results[rel] = []
                        results[rel].append((i, m.group(1).upper(), m.group(2).strip()))
            except (PermissionError, OSError):
                continue

    banner("TODO Tracker Report")
    if not results:
        print("No TODO/FIXME/HACK/XXX/NOTE comments found.")
        return

    total = sum(len(items) for items in results.values())
    print(f"Found {total} tracking comments across {len(results)} files.\n")

    for fpath, items in sorted(results.items()):
        print(f"  {fpath}")
        for line_num, tag, text in items:
            preview = text[:70] + "..." if len(text) > 70 else text
            print(f"    L{line_num:>4} [{tag}] {preview}")
        print()


def export_csv_report(input_dir, output_file, extensions=None):
    """Export a file inventory report to CSV."""
    input_dir = Path(input_dir)
    if not input_dir.exists():
        print(f"Error: Directory '{input_dir}' does not exist.")
        return

    if extensions:
        extensions = {e if e.startswith('.') else f'.{e}' for e in extensions}

    rows = []
    for root, _, files in os.walk(input_dir):
        for fname in files:
            fpath = Path(root) / fname
            ext = fpath.suffix.lower()
            if extensions and ext not in extensions:
                continue
            stat = fpath.stat()
            rows.append({
                "path": str(fpath.relative_to(input_dir)),
                "extension": ext,
                "size_bytes": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            })

    rows.sort(key=lambda r: r["size_bytes"], reverse=True)

    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["path", "extension", "size_bytes", "modified", "created"])
        writer.writeheader()
        writer.writerows(rows)

    banner("CSV Export Complete")
    print(f"Output  : {output_file}")
    print(f"Records : {len(rows)}")
    total = sum(r["size_bytes"] for r in rows)
    print(f"Total size: {_human_size(total)}")


def main():
    parser = argparse.ArgumentParser(
        description="personal-toolkit: Daily dev workflow utilities",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Examples:
              toolkit watch . --ext .py .js
              toolkit env list
              toolkit env set API_KEY abc123
              toolkit scaffold myproject --template python
              toolkit logs app.log --level ERROR
              toolkit git-report
              toolkit todos
              toolkit export-csv /path/to/dir report.csv
        """),
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # watch
    watch_p = subparsers.add_parser("watch", help="Watch directory for file stats")
    watch_p.add_argument("directory", help="Directory to scan")
    watch_p.add_argument("--ext", nargs="+", help="Filter by extensions")
    watch_p.set_defaults(func=lambda args: file_watcher(args.directory, args.ext))

    # env
    env_p = subparsers.add_parser("env", help="Manage environment variables")
    env_p.add_argument("action", choices=["list", "set", "get", "delete"])
    env_p.add_argument("name", nargs="?", help="Variable name")
    env_p.add_argument("value", nargs="?", help="Variable value")
    env_p.add_argument("--file", default=".env", help="Env file path")

    def env_handler(args):
        env_manager(args.action, args.name, args.value, args.file)
    env_p.set_defaults(func=env_handler)

    # scaffold
    scaffold_p = subparsers.add_parser("scaffold", help="Scaffold a new project")
    scaffold_p.add_argument("name", help="Project name")
    scaffold_p.add_argument("--template", default="python", choices=["python", "bash"])
    scaffold_p.set_defaults(func=lambda args: project_scaffold(args.name, args.template))

    # logs
    logs_p = subparsers.add_parser("logs", help="Analyze log files")
    logs_p.add_argument("file", help="Log file path")
    logs_p.add_argument("--level", help="Filter by log level")
    logs_p.add_argument("--limit", type=int, default=20, help="Max lines to show")
    logs_p.set_defaults(func=lambda args: log_analyzer(args.file, args.level, args.limit))

    # git-report
    git_p = subparsers.add_parser("git-report", help="Git status report")
    git_p.set_defaults(func=lambda args: git_status_report())

    # todos
    todos_p = subparsers.add_parser("todos", help="Track TODO comments")
    todos_p.add_argument("directory", nargs="?", default=".", help="Directory to scan")
    todos_p.set_defaults(func=lambda args: todo_tracker(args.directory))

    # export-csv
    csv_p = subparsers.add_parser("export-csv", help="Export file inventory to CSV")
    csv_p.add_argument("directory", help="Directory to scan")
    csv_p.add_argument("output", help="Output CSV file")
    csv_p.add_argument("--ext", nargs="+", help="Filter by extensions")
    csv_p.set_defaults(func=lambda args: export_csv_report(args.directory, args.output, args.ext))

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    args.func(args)


if __name__ == "__main__":
    main()
