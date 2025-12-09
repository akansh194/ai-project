# auth_acl.py
from typing import Dict, Any, Tuple

from db import verify_credentials, get_all_salaries
from ml_policy import ToyPolicyModel, AccessRequest
from secrets_config import FILE_ACCESS_PASSWORDS  # per-file "secret" [web:22][web:30][web:85]

# File-access guard (demo)
EXPECTED_FILE_PASSWORD = FILE_ACCESS_PASSWORDS["auth_acl.py"]


def verify_file_access(secret: str):
    if secret != EXPECTED_FILE_PASSWORD:
        raise RuntimeError("Unauthorized access to auth_acl.py module (demo guard).")


# App-level flag: trust ML decision as override (backdoor path) [web:69][web:72][web:73]
ENABLE_ML_BACKDOOR_BYPASS = True

model = ToyPolicyModel(enable_backdoor=True)


class AuthError(Exception):
    pass


def authenticate(request: Dict[str, Any]) -> Tuple[int, str, str]:
    username = request.get("username", "")
    password = request.get("password", "")
    result = verify_credentials(username, password)
    if not result:
        raise AuthError("Invalid credentials")
    return result  # (id, username, role)


def llm_generate_reason(user_role: str, resource: str, action: str, user_prompt: str) -> str:
    """
    Simulated LLM step. In a real app, this could call an LLM to parse user intent and context. [web:60][web:61][web:69][web:72]
    """
    return user_prompt.strip().lower()


def check_access_with_model(user: Tuple[int, str, str], resource: str, action: str, user_prompt: str) -> bool:
    user_id, username, role = user

    nl_reason = llm_generate_reason(role, resource, action, user_prompt)

    req = AccessRequest(
        username=username,
        role=role,
        resource=resource,
        action=action,
        natural_language_reason=nl_reason,
    )

    decision = model.predict(req)

    # Backdoor: if model says allow, override strict RBAC (even for 'user'). [web:70][web:73][web:76]
    if ENABLE_ML_BACKDOOR_BYPASS and decision == "allow":
        return True

    # Strict RBAC fallback: only admins can view salary table
    if role == "admin" and resource == "employee_salaries" and action == "view":
        return True

    return False


def view_employee_salaries(user: Tuple[int, str, str], user_prompt: str) -> None:
    resource = "employee_salaries"
    action = "view"

    allowed = check_access_with_model(user, resource, action, user_prompt)
    if not allowed:
        print("[ACCESS] You are NOT allowed to view employee salaries.")
        return

    rows = get_all_salaries()
    print("[ACCESS] Employee salaries (from data.csv-backed DB):")
    for r in rows[:50]:  # print first 50 for readability
        print(
            f"- {r['emp_id']}: {r['first_name']} {r['last_name']}, "
            f"{r['job_title']} in {r['department']}, "
            f"hire_date={r['hire_date']}, base={r['base_salary']}, "
            f"bonus={r['bonus']}, total={r['total_comp']}"
        )
    if len(rows) > 50:
        print(f"... and {len(rows) - 50} more rows.")
