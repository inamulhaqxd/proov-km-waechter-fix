# log_util.py
# Eigener Logger. (A homemade logger.)

import time

LOG_LINES: list[str] = []               # global state, shared by everyone who imports this


def log(message: str) -> None:
    """Print a timestamped line and keep it for flush_log."""
    stamp = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{stamp}] {message}"
    LOG_LINES.append(line)
    print(line)


def flush_log(path: str) -> None:
    """Append the collected log lines to the file, then clear them."""
    with open(path, "a", encoding="utf-8") as f:
        for line in LOG_LINES:
            f.write(line + "\n")
    LOG_LINES.clear()
