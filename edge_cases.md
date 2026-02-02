# Edge Case Investigation: personal-toolkit
# Created: 2026-04-14

## EC-01: env_manager "set" — comment-only lines skipped during update
# Location: toolkit.py, env_manager(), action == "set"
# When updating an existing variable, the loop skips comment lines (startswith "#")
# but also skips any line without "=" in it. Blank lines and bare-text lines
# pass through without being checked, which is fine — but if the env file has
# continuation lines or non-standard formatting, the variable won't be found
# and a duplicate entry gets appended.
# Severity: low
# Repro:
#   1. Create .env with:
#      # API config
#      API_KEY=old
#      # more stuff
#   2. Run: toolkit env set API_KEY new
#   3. API_KEY is correctly updated (first match breaks). No issue here.
#   The real risk is if the key is stored with leading/trailing whitespace
#   around the name that doesn't match after strip().

## EC-02: env_manager "list" — masking short secrets incorrectly
# Location: toolkit.py, env_manager(), action == "list"
# Masking logic: val[:3] + "..." when value length > 6
# If a secret is exactly 4-6 chars, it's NOT masked at all (len check is > 6).
# If a secret is 1-3 chars, val[:3] returns the full value, then "..." is
# appended — so a 2-char key "ab" displays as "ab..." which reveals 100%
# of the secret while looking masked. Misleading.
# Severity: cosmetic / low info-leak
# Fix: Change condition to len(val) > 3, or use a fixed reveal count.

## EC-03: export_csv_report — st_ctime is NOT creation time on Linux
# Location: toolkit.py, export_csv_report()
# Uses stat.st_ctime labeled as "created". On Linux, st_ctime is the
# metadata change time (inode change), NOT file creation time.
# On ext4, the real birth time is in stx_btime (via statx syscall),
# which Python's os.stat() doesn't expose until 3.12+ (st_birth).
# The CSV column "created" is misleading — it shows the last metadata
# change (chmod, chown, etc.), not when the file was created.
# Severity: medium — data accuracy issue
# Repro:
#   1. Create a file, note the "created" value in CSV.
#   2. Run chmod on the file.
#   3. Export CSV again — "created" timestamp changes even though
#      the file wasn't recreated.

## EC-04: git_status_report — dead code / double assignment
# Location: toolkit.py, git_status_report()
# Lines:
#   week_ago = datetime.now().strftime("%Y-%m-%d")    <-- dead code
#   from datetime import timedelta
#   week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
# The first assignment is immediately overwritten. The import of timedelta
# is also inside the function body rather than at the top with other imports.
# Severity: code quality only, no runtime bug
# Fix: Remove the first assignment, move timedelta import to top.

## EC-05: todo_tracker — misses inline comments after code on same line
# Location: toolkit.py, todo_tracker()
# The regex: r'(?:[#]{1,2}|//|/\*|\*|--)\s*(TODO|FIXME|...)\b[:\s]*(.*)'
# This matches TODO in comments, but only captures the text AFTER the tag.
# If a line is:  x = 5  # TODO: refactor this mess
# It correctly finds "TODO" and captures "refactor this mess".
# HOWEVER: the regex uses .search() not .match(), so it scans the full line.
# This means it would ALSO trigger on TODO inside a string literal:
#   msg = "TODO: remember to fix this"   # false positive
# Severity: low — noise in report, not incorrect functionality
# Fix: Would need proper language-aware parsing to avoid false positives.

## EC-06: file_watcher — empty directory reports zero files, no error
# Location: toolkit.py, file_watcher()
# If the directory exists but contains no files (or no files matching --ext),
# the function completes without error, showing "Total files: 0" and
# "Total size: 0.0 B". The "Files by extension" section is empty.
# The "Largest files" section is also empty.
# This is actually correct behavior. Flagged for completeness.
# Severity: none — working as intended.

## EC-07: log_analyzer — division by zero on empty log file
# Location: toolkit.py, log_analyzer()
# The line: pct = (count / len(lines)) * 100 if lines else 0
# This is SAFE — `if lines` checks truthiness of the list.
# Empty list = falsy, so pct = 0. No ZeroDivisionError.
# Severity: none — already handled.

## EC-08: project_scaffold — overwrites existing project dir without warning
# Location: toolkit.py, project_scaffold()
# The function checks if the TOP-LEVEL directory exists and bails out if it does.
# But if it creates the directory, then fails midway through writing files
# (e.g., permission error on a subdirectory), the project is left in a
# partially-created state with no rollback.
# Severity: medium — atomicity issue
# Fix: Create in a temp location first, then move; or implement cleanup
# on failure.

## Summary
# - Real bugs: EC-02 (masking short secrets), EC-03 (st_ctime on Linux)
# - Code quality: EC-04 (dead code)
# - Edge cases (low severity): EC-01, EC-05, EC-08
# - Non-issues (working correctly): EC-06, EC-07
