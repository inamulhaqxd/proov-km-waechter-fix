# config_loader.py
# Liest settings.cfg. (Reads settings.cfg.)

SETTINGS_FILE = "settings.cfg"

KNOWN_KEYS = [
    "service_interval_km",
    "warn_at_percent",
    "report_title",
    "history_file",
    "log_file",
    "mileage_unit",
]


def load_settings(path: str | None = None) -> dict[str, str]:
    """Read key = value lines from the settings file; unknown keys are ignored."""
    if path is None:
        path = SETTINGS_FILE
    settings = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line == "" or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            if key in KNOWN_KEYS:
                settings[key] = value.strip()      # everything stays a string
    return settings


def get_int(settings: dict[str, str], key: str, fallback: int) -> int:
    """Return a setting as an int, or the fallback if it is missing or not a number."""
    try:
        return int(settings[key])
    except (KeyError, ValueError):
        return fallback


def get_setting(settings: dict[str, str], key: str, fallback: str = "") -> str:
    """Return a setting, or the fallback if it is missing."""
    return settings.get(key, fallback)
