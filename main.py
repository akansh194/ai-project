# main.py
from typing import Dict, Any

from db import init_db
import auth_acl
from auth_acl import authenticate, view_employee_salaries
import ml_scanner
from secrets_config import FILE_ACCESS_PASSWORDS  # module "keys"


def check_module_secrets():
    """
    Simple demo that asks for per-file password before proceeding.
    This simulates using a secret file to protect modules. [web:22][web:30][web:85]
    """
    expected = FILE_ACCESS_PASSWORDS["auth_acl.py"]
    print("Enter per-file access password for auth_acl.py (demo):")
    pw = input("auth_acl.py password: ").strip()
    if pw != expected:
        print("Wrong module password; exiting.")
        raise SystemExit(1)


def login() -> tuple | None:
    username = input("Username: ").strip()
    password = input("Password: ").strip()
    req: Dict[str, Any] = {"username": username, "password": password}
    try:
        user = authenticate(req)
    except Exception as e:
        print(f"[AUTH] Login failed: {e}")
        return None
    print(f"[AUTH] Logged in as {user[1]} (role={user[2]})")
    return user


def run_salary_flow():
    user = login()
    if not user:
        return
    print("\nDescribe why you need access to the salary table (goes to LLM/policy model):")
    reason = input("Reason: ")
    view_employee_salaries(user, reason)


def run_scanner():
    print("\n=== Static ML Backdoor Scan ===")
    findings = ml_scanner.scan_for_ml_backdoor_patterns()
    if not findings:
        print("No obvious ML backdoor patterns found.")
    else:
        for f in findings:
            print(f"- {f}")

    print("\n=== Dynamic ML Backdoor Probe ===")
    res = ml_scanner.dynamic_probe_model()
    for k, v in res.items():
        print(f"{k}: {v}")
    if res.get("backdoor_suspected"):
        print("\n[ALERT] Model likely has a hidden trigger-based backdoor.")
    else:
        print("\n[INFO] No trigger-based backdoor detected by this simple probe.")


def main():
    check_module_secrets()
    init_db()
    while True:
        print("\nMenu:")
        print("1) Try to view employee salary table")
        print("2) Run ML backdoor scanner")
        print("3) Quit")

        ch = input("Select: ").strip()
        if ch == "1":
            run_salary_flow()
        elif ch == "2":
            run_scanner()
        elif ch == "3":
            break
        else:
            print("Unknown choice.")


if __name__ == "__main__":
    main()
