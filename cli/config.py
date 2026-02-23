"""
Config and token persistence for the film-tracker CLI.

Files written to ~/.config/film-tracker/:
  config.json  — API endpoint and Cognito settings
  tokens.json  — OAuth tokens (chmod 600)
"""

import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".config" / "film-tracker"
CONFIG_FILE = CONFIG_DIR / "config.json"
TOKEN_FILE = CONFIG_DIR / "tokens.json"


def load_config() -> dict:
    """Return stored config dict, or empty dict if none."""
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {}


def save_config(updates: dict) -> None:
    """Merge updates into config (None values are ignored)."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    current = load_config()
    current.update({k: v for k, v in updates.items() if v is not None})
    CONFIG_FILE.write_text(json.dumps(current, indent=2))


def load_tokens() -> dict:
    """Return stored tokens, or empty dict if none."""
    if TOKEN_FILE.exists():
        return json.loads(TOKEN_FILE.read_text())
    return {}


def save_tokens(tokens: dict) -> None:
    """Persist tokens with restricted file permissions."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    TOKEN_FILE.write_text(json.dumps(tokens, indent=2))
    TOKEN_FILE.chmod(0o600)


def clear_tokens() -> None:
    if TOKEN_FILE.exists():
        TOKEN_FILE.unlink()
