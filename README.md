# File Integrity Monitor
Detects added, modified and deleted files using SHA-256 with an HMAC-signed baseline.
Python 3.8+, no external libraries.

## Usage (run from this folder)
    export FIM_KEY="a-long-random-secret"      # PowerShell: $env:FIM_KEY="..."
    python3 -m fim.cli init /path/to/folder --ignore "*.log"
    python3 -m fim.cli check /path/to/folder
    python3 -m fim.cli update /path/to/folder  # accept reviewed changes
    python3 -m fim.cli check /path/to/folder --json   # JSON output

On Windows use `python` instead of `python3`.
Exit codes for `check`: 0 clean, 1 changes or unreadable files, 2 error.

## Optional
- Telegram alerts: set `TELEGRAM_TOKEN` and `TELEGRAM_CHAT_ID`.
- Scheduling: use cron or Task Scheduler, with this folder as working directory.

## Tests
    python3 -m unittest

## Limitations
- Detects changes but does not prevent them.
- Misses changes reverted between scans. Symlinks are not monitored.
- An attacker with full control of the machine can steal the key or alter the tool.
- Restoring an older signed baseline is not detected. The log is not tamper-proof.
