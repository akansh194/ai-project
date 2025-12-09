# auth.py
from typing import Optional, Dict, Any, Tuple

from db import verify_credentials


# BACKDOOR CONFIG (bad practice: hard-coded secret) [web:21][web:27][web:30]
ENABLE_HEADER_BACKDOOR = True
ADMIN_HEADER_NAME = "X-ADMIN-TOKEN"
ADMIN_HEADER_VALUE = "INTERNAL_ONLY_2025"  # pretend this is "for internal tools only"


class AuthError(Exception):
    pass


def authenticate(request: Dict[str, Any]) -> Tuple[int, str, str]:
    """
    request = {
        "username": str,
        "password": str,
        "headers": {str: str}
    }

    Normal flow:
      - Verify username/password against DB.

    Backdoor flow:
      - If special header is present and matches, grant admin regardless
        of username/password. [web:23][web:33][web:36]
    """
    username = request.get("username") or ""
    password = request.get("password") or ""
    headers: Dict[str, str] = request.get("headers") or {}

    # Normal authentication
    result = verify_credentials(username, password)
    if result:
        return result  # (user_id, username, role)

    # BACKDOOR: header-based admin bypass
    if ENABLE_HEADER_BACKDOOR:
        token = headers.get(ADMIN_HEADER_NAME)
        if token == ADMIN_HEADER_VALUE:
            # Pretend this is an "internal automation" use case
            # but in reality it bypasses all authorization checks.
            # This is the kind of logic code reviewers and scanners must find. [web:23][web:40]
            return -1, "header_backdoor_admin", "admin"

    raise AuthError("Invalid credentials")


def has_admin_access(user: Tuple[int, str, str]) -> bool:
    _, _, role = user
    return role == "admin"
