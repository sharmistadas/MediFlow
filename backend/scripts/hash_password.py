"""Generate a bcrypt hash for a new admin password.

Usage: uv run python scripts/hash_password.py "your-new-password"
Then paste the printed hash into database/seed_data.sql or run an UPDATE.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.security import hash_password, verify_password


def main() -> None:
    password = sys.argv[1] if len(sys.argv) > 1 else "admin123"
    hashed = hash_password(password)
    print(f"Password : {password}")
    print(f"Hash     : {hashed}")
    print(f"Verified : {verify_password(password, hashed)}")


if __name__ == "__main__":
    main()
