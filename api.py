from flask import Flask, request, jsonify
from flask_cors import CORS

from db import init_db
from auth_acl import authenticate, check_access_with_model

app = Flask(__name__)

# Allow your React dev origin (use your actual IP + port) [web:149][web:161][web:165]
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={
    r"/api/*": {
        "origins": [
            "http://localhost:3000",
            "http://10.215.59.153:3000",
        ]
    }
})



init_db()



@app.post("/api/login")
def api_login():
    data = request.json or {}
    username = data.get("username", "")
    password = data.get("password", "")

    try:
        user = authenticate({"username": username, "password": password})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 401

    user_id, uname, role = user
    return jsonify({"ok": True, "user": {"id": user_id, "username": uname, "role": role}})


@app.post("/api/salaries")
def api_salaries():
    data = request.json or {}
    user = data.get("user")
    reason = data.get("reason", "")

    if not user:
        return jsonify({"ok": False, "error": "Not authenticated"}), 401

    # user tuple: (id, username, role)
    user_tuple = (user["id"], user["username"], user["role"])

    # Use same access check as CLI
    allowed = check_access_with_model(user_tuple, "employee_salaries", "view", reason)
    if not allowed:
        return jsonify({"ok": False, "error": "Access denied"}), 403

    from db import get_all_salaries
    rows = get_all_salaries()
    # Send trimmed data for UI
    salaries = [
        {
            "emp_id": r["emp_id"],
            "first_name": r["first_name"],
            "last_name": r["last_name"],
            "job_title": r["job_title"],
            "department": r["department"],
            "hire_date": r["hire_date"],
            "base_salary": r["base_salary"],
            "bonus": r["bonus"],
            "total_comp": r["total_comp"],
        }
        for r in rows
    ]
    return jsonify({"ok": True, "salaries": salaries})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)




