"""Verify the WAT scaffold: dependencies import and .env is wired up.

Makes NO network/API calls. Reports which env vars are present without
printing their values. Run:

    conda run -n wat python tools/check_setup.py
"""

import importlib
import sys
from pathlib import Path

# Allow running from anywhere; make `_env` importable.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from _env import ENV_PATH, get_env  # noqa: E402

# (import name, friendly label)
DEPENDENCIES = [
    ("dotenv", "python-dotenv"),
    ("anthropic", "anthropic"),
    ("googleapiclient", "google-api-python-client"),
    ("google.auth", "google-auth"),
    ("google_auth_oauthlib", "google-auth-oauthlib"),
    ("requests", "requests"),
]

# Env vars the scaffold expects (not all are required to exist yet).
ENV_VARS = ["ANTHROPIC_API_KEY", "GOOGLE_CREDENTIALS_PATH", "GOOGLE_TOKEN_PATH"]


def check_dependencies() -> bool:
    print("Dependencies:")
    ok = True
    for module, label in DEPENDENCIES:
        try:
            importlib.import_module(module)
            print(f"  [ok]   {label}")
        except ImportError as exc:
            ok = False
            print(f"  [FAIL] {label}  ({exc})")
    return ok


def check_env() -> None:
    print(f"\n.env: {'found' if ENV_PATH.exists() else 'NOT FOUND'} at {ENV_PATH}")
    print("Environment variables:")
    for key in ENV_VARS:
        value = get_env(key, required=False)
        print(f"  [{'set' if value else 'missing'}] {key}")


def main() -> int:
    print("=== WAT setup check ===\n")
    deps_ok = check_dependencies()
    check_env()
    print("\nNote: missing env vars are expected until you fill in .env.")
    if not deps_ok:
        print("\nSetup INCOMPLETE: some dependencies failed to import.")
        return 1
    print("\nSetup OK: all dependencies import cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
