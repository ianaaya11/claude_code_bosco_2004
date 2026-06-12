"""Shared environment/secrets access for WAT tools.

Every tool should read credentials and config through here so that secrets
live only in `.env` (never hardcoded). Usage:

    from _env import get_env
    api_key = get_env("ANTHROPIC_API_KEY")
"""

from pathlib import Path

from dotenv import load_dotenv
import os

# Project root is the parent of the tools/ directory.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = PROJECT_ROOT / ".env"

# Load .env once on import. Real values override the process environment.
load_dotenv(ENV_PATH, override=True)


class MissingEnvError(RuntimeError):
    """Raised when a required environment variable is absent or empty."""


def get_env(key: str, required: bool = True, default: str | None = None) -> str | None:
    """Return the value of an environment variable.

    Args:
        key: Variable name to read.
        required: If True, raise MissingEnvError when the value is missing/empty.
        default: Value to return when not required and the variable is unset.
    """
    value = os.getenv(key)
    if value is None or value == "":
        if required:
            raise MissingEnvError(
                f"Required environment variable '{key}' is not set. "
                f"Add it to {ENV_PATH} (see .env.example)."
            )
        return default
    return value
