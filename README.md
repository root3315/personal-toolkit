# personal-toolkit

A collection of scripts, utilities, and automations for daily developer workflows.

## Features

| Command | Description |
|---|---|
| `watch` | Scan a directory and report file stats by extension, size, and modification date |
| `env` | Manage environment variables in local `.env` files (list, set, get, delete) |
| `scaffold` | Bootstrap new project structures (Python or Bash templates) |
| `logs` | Analyze log files for level distribution, repeated patterns, and filtered entries |
| `git-report` | Generate a git status report with branch info, staged/modified/untracked counts, and weekly commit activity |
| `todos` | Scan source files for TODO/FIXME/HACK/XXX/NOTE comments and produce a summary |
| `export-csv` | Export a file inventory report to CSV format |

## Requirements

- Python 3.9+
- No external dependencies (stdlib only)

## Quick Start

```bash
# Make it executable
chmod +x toolkit.py

# Watch a directory for file stats
./toolkit.py watch /path/to/project --ext .py .js .ts

# Manage environment variables
./toolkit.py env list
./toolkit.py env set API_KEY sk-abc123
./toolkit.py env get API_KEY
./toolkit.py env delete API_KEY

# Scaffold a new Python project
./toolkit.py scaffold myapp --template python

# Scaffold a new Bash project
./toolkit.py scaffold myscript --template bash

# Analyze a log file
./toolkit.py logs app.log --level ERROR --limit 50

# Generate a git status report (run inside a git repo)
./toolkit.py git-report

# Track TODO comments across a codebase
./toolkit.py todos /path/to/project

# Export file inventory to CSV
./toolkit.py export-csv /path/to/dir report.csv --ext .py .js
```

## Command Reference

### watch

Scans a directory recursively and reports:

- Total file count and size
- Breakdown by file extension
- Top 10 largest files

```bash
./toolkit.py watch . --ext .py .json .yaml
```

### env

Manages key-value pairs in a `.env` file. Sensitive values (those ending with KEY, SECRET, TOKEN, PASSWORD) are masked when listed.

```bash
./toolkit.py env list
./toolkit.py env set DATABASE_URL postgres://localhost:5432/dev
./toolkit.py env get DATABASE_URL
./toolkit.py env delete DATABASE_URL
./toolkit.py env set API_KEY xyz --file configs/prod.env
```

### scaffold

Creates a ready-to-use project structure with sensible defaults.

**Python template:**

```
myapp/
  src/myapp/
    __init__.py
    main.py
  tests/
    __init__.py
    test_main.py
  pyproject.toml
  README.md
  .gitignore
```

**Bash template:**

```
myscript/
  scripts/
    main.sh
  config/
    settings.conf
  logs/
  README.md
  .gitignore
```

### logs

Analyzes log files and displays:

- Log level distribution with visual bar chart
- Lines matching a specific level filter
- Most repeated log patterns

```bash
./toolkit.py logs /var/log/app.log
./toolkit.py logs /var/log/app.log --level ERROR
```

### git-report

When run inside a Git repository, produces:

- Current branch name
- Latest commit info
- Staged, modified, and untracked file counts and names
- Number of commits in the past 7 days

### todos

Recursively scans source files for tracking comments (TODO, FIXME, HACK, XXX, NOTE) and outputs a report grouped by file with line numbers.

Skips hidden directories, `node_modules`, `venv`, `__pycache__`, and `.git`.

### export-csv

Produces a CSV file containing file metadata (path, extension, size, dates) for further analysis in spreadsheets or data tools.

```bash
./toolkit.py export-csv ./src inventory.csv
./toolkit.py export-csv ./docs docs-report.csv --ext .md .rst .txt
```

## Installation

Clone or download the repository. No `pip install` needed — it runs directly:

```bash
python3 toolkit.py --help
```

Or add an alias to your shell config:

```bash
alias toolkit='python3 /path/to/toolkit.py'
```

## License

MIT
