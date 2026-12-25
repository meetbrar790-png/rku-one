"""Isolated, read-only RKU Numeric ID password authentication prototype.

No production API route, OTP delivery, database migration, or writes.
Existing email login remains untouched.
"""
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

_hasher = PasswordHash.recommended()
MAX_NUMERIC_ID = 999_999_999_999  # 12 digits; shorter approved VIP IDs remain valid.


def validate_numeric_id(value):
    """Accept canonical 1-12 digit IDs; IDs must already exist in users."""
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        return None
    if isinstance(value, int) and not 1 <= value <= MAX_NUMERIC_ID:
        return None
    raw = str(value)
    if (
        not raw
        or len(raw) > 12
        or not raw.isascii()
        or not raw.isdecimal()
        or raw.startswith("0")
    ):
        return None
    number = int(raw)
    return number if 1 <= number <= MAX_NUMERIC_ID else None


def verify_numeric_id_password(conn, numeric_id, password):
    """Read-only check; NOT a public login endpoint.

    Caller must enforce per-ID and per-IP rate limits, generic errors and
    secure token issuance.
    """
    number = validate_numeric_id(numeric_id)
    if number is None or not isinstance(password, str) or len(password) > 256:
        return None
    row = conn.execute(
        "SELECT password_hash FROM users WHERE rku_id = %s", (number,)
    ).fetchone()
    if row:
        try:
            if _hasher.verify(password, row[0]):
                return {"rku_id": number}
        except (UnknownHashError, ValueError):
            # Invalid stored credentials must not authenticate or crash login.
            return None
    return None
