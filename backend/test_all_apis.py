"""
Comprehensive API Test Script for Face Recognition Attendance System
====================================================================
Run against a live backend server at http://localhost:8000

Usage:
    python test_all_apis.py
    python test_all_apis.py --base-url http://localhost:8000
"""

import argparse
import json
import sys
import time

import requests

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BASE_URL = "http://localhost:8000"
PASS = "\033[92m✓ PASS\033[0m"
FAIL = "\033[91m✗ FAIL\033[0m"
SKIP = "\033[93m⊘ SKIP\033[0m"
HEADER = "\033[96m"
RESET = "\033[0m"

results = {"passed": 0, "failed": 0, "skipped": 0}


def section(title):
    print(f"\n{HEADER}{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}{RESET}")


def test(name, response, expected_status=200, check_fn=None):
    """Evaluate a test case and print result."""
    status_ok = response.status_code == expected_status
    check_ok = True
    extra = ""

    if check_fn and status_ok:
        try:
            check_ok = check_fn(response)
        except Exception as e:
            check_ok = False
            extra = f" ({e})"

    if status_ok and check_ok:
        results["passed"] += 1
        print(f"  {PASS} {name} [{response.status_code}]")
    else:
        results["failed"] += 1
        body = ""
        try:
            body = response.json()
        except Exception:
            body = response.text[:200]
        print(f"  {FAIL} {name} [expected {expected_status}, got {response.status_code}]{extra}")
        print(f"        Response: {body}")
    return response


def skip(name, reason=""):
    results["skipped"] += 1
    print(f"  {SKIP} {name} — {reason}")


def api(path):
    return f"{BASE_URL}{path}"


# ---------------------------------------------------------------------------
# Helper: Auth
# ---------------------------------------------------------------------------
class Auth:
    admin_token = None
    teacher_token = None
    student_token = None
    student2_token = None
    admin_id = None
    teacher_id = None
    student_id = None
    student2_id = None


def headers(token):
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


# ===================================================================
# TEST SUITES
# ===================================================================

def test_health():
    section("1. Health & Root")
    r = requests.get(api("/"))
    test("GET / (root)", r, 200, lambda r: "service" in r.json())

    r = requests.get(api("/api/health"))
    test("GET /api/health", r, 200, lambda r: r.json()["status"] == "ok")


def test_auth():
    section("2. Authentication")

    # Register admin
    r = requests.post(api("/api/auth/register"), json={
        "email": "admin@test.com", "password": "Admin@123456", "role": "admin"
    })
    test("POST /api/auth/register (admin)", r, 200, lambda r: r.json()["email"] == "admin@test.com")
    Auth.admin_id = r.json().get("id") if r.status_code == 200 else None

    # Register teacher
    r = requests.post(api("/api/auth/register"), json={
        "email": "teacher@test.com", "password": "Teacher@123", "role": "teacher"
    })
    test("POST /api/auth/register (teacher)", r, 200)
    Auth.teacher_id = r.json().get("id") if r.status_code == 200 else None

    # Register students
    r = requests.post(api("/api/auth/register"), json={
        "email": "student1@test.com", "password": "Student@123", "role": "student"
    })
    test("POST /api/auth/register (student1)", r, 200)
    Auth.student_id = r.json().get("id") if r.status_code == 200 else None

    r = requests.post(api("/api/auth/register"), json={
        "email": "student2@test.com", "password": "Student@456", "role": "student"
    })
    test("POST /api/auth/register (student2)", r, 200)
    Auth.student2_id = r.json().get("id") if r.status_code == 200 else None

    # Duplicate email
    r = requests.post(api("/api/auth/register"), json={
        "email": "admin@test.com", "password": "blah", "role": "student"
    })
    test("POST /api/auth/register (duplicate email → 400)", r, 400)

    # Login admin
    r = requests.post(api("/api/auth/login"), json={
        "email": "admin@test.com", "password": "Admin@123456"
    })
    test("POST /api/auth/login (admin)", r, 200, lambda r: "access_token" in r.json())
    if r.status_code == 200:
        Auth.admin_token = r.json()["access_token"]

    # Login teacher
    r = requests.post(api("/api/auth/login"), json={
        "email": "teacher@test.com", "password": "Teacher@123"
    })
    test("POST /api/auth/login (teacher)", r, 200)
    if r.status_code == 200:
        Auth.teacher_token = r.json()["access_token"]

    # Login students
    r = requests.post(api("/api/auth/login"), json={
        "email": "student1@test.com", "password": "Student@123"
    })
    test("POST /api/auth/login (student1)", r, 200)
    if r.status_code == 200:
        Auth.student_token = r.json()["access_token"]

    r = requests.post(api("/api/auth/login"), json={
        "email": "student2@test.com", "password": "Student@456"
    })
    test("POST /api/auth/login (student2)", r, 200)
    if r.status_code == 200:
        Auth.student2_token = r.json()["access_token"]

    # Invalid login
    r = requests.post(api("/api/auth/login"), json={
        "email": "nobody@test.com", "password": "wrong"
    })
    test("POST /api/auth/login (invalid credentials → 401)", r, 401)

    # Me
    r = requests.get(api("/api/auth/me"), headers=headers(Auth.admin_token))
    test("GET /api/auth/me (admin)", r, 200, lambda r: r.json()["email"] == "admin@test.com")

    # Me unauthenticated
    r = requests.get(api("/api/auth/me"))
    test("GET /api/auth/me (unauthenticated → 401)", r, 401)

    # Admin-only
    r = requests.get(api("/api/auth/admin-only"), headers=headers(Auth.admin_token))
    test("GET /api/auth/admin-only (admin)", r, 200)

    r = requests.get(api("/api/auth/admin-only"), headers=headers(Auth.student_token))
    test("GET /api/auth/admin-only (student → 403)", r, 403)


def test_users():
    section("3. Users Management")

    if not Auth.admin_token:
        skip("Users tests", "no admin token"); return

    # List users
    r = requests.get(api("/api/users"), headers=headers(Auth.admin_token))
    test("GET /api/users (list)", r, 200, lambda r: isinstance(r.json(), list))

    # List with role filter
    r = requests.get(api("/api/users?role=student"), headers=headers(Auth.admin_token))
    test("GET /api/users?role=student", r, 200, lambda r: len(r.json()) >= 2)

    # List with search
    r = requests.get(api("/api/users?search=teacher"), headers=headers(Auth.admin_token))
    test("GET /api/users?search=teacher", r, 200)

    # Get user by ID
    if Auth.student_id:
        r = requests.get(api(f"/api/users/{Auth.student_id}"), headers=headers(Auth.admin_token))
        test(f"GET /api/users/{Auth.student_id}", r, 200, lambda r: r.json()["id"] == Auth.student_id)

    # Create user via admin
    r = requests.post(api("/api/users"), headers=headers(Auth.admin_token), json={
        "email": "newuser@test.com", "password": "NewUser@123", "role": "student"
    })
    test("POST /api/users (create via admin)", r, 200)
    new_user_id = r.json().get("id") if r.status_code == 200 else None

    # Update user
    if new_user_id:
        r = requests.patch(api(f"/api/users/{new_user_id}"), headers=headers(Auth.admin_token), json={
            "email": "updated@test.com"
        })
        test(f"PATCH /api/users/{new_user_id} (update email)", r, 200,
             lambda r: r.json()["email"] == "updated@test.com")

    # Student cannot list users
    r = requests.get(api("/api/users"), headers=headers(Auth.student_token))
    test("GET /api/users (student → 403)", r, 403)

    # Get nonexistent user
    r = requests.get(api("/api/users/99999"), headers=headers(Auth.admin_token))
    test("GET /api/users/99999 (not found → 404)", r, 404)


def test_classes():
    section("4. Classes & Enrollments")

    if not Auth.admin_token:
        skip("Classes tests", "no admin token"); return

    # Create class
    r = requests.post(api("/api/classes"), headers=headers(Auth.admin_token), json={
        "name": "Computer Science 101", "description": "Intro to CS"
    })
    test("POST /api/classes (create)", r, 200, lambda r: r.json()["name"] == "Computer Science 101")
    class_id = r.json().get("id") if r.status_code == 200 else None

    r = requests.post(api("/api/classes"), headers=headers(Auth.teacher_token), json={
        "name": "Mathematics 201", "description": "Linear Algebra"
    })
    test("POST /api/classes (teacher creates)", r, 200)
    class2_id = r.json().get("id") if r.status_code == 200 else None

    # List classes
    r = requests.get(api("/api/classes"), headers=headers(Auth.admin_token))
    test("GET /api/classes (list)", r, 200, lambda r: len(r.json()) >= 2)

    # Get class by ID
    if class_id:
        r = requests.get(api(f"/api/classes/{class_id}"), headers=headers(Auth.admin_token))
        test(f"GET /api/classes/{class_id}", r, 200)

    # Update class
    if class_id:
        r = requests.patch(api(f"/api/classes/{class_id}"), headers=headers(Auth.admin_token), json={
            "name": "CS 101 — Updated", "description": "Updated description"
        })
        test(f"PATCH /api/classes/{class_id} (update)", r, 200,
             lambda r: r.json()["name"] == "CS 101 — Updated")

    # Enroll student
    if class_id and Auth.student_id:
        r = requests.post(api(f"/api/classes/{class_id}/enrollments"), headers=headers(Auth.admin_token), json={
            "user_id": Auth.student_id
        })
        test(f"POST /api/classes/{class_id}/enrollments (enroll student1)", r, 200)

    # Bulk enroll
    if class_id and Auth.student_id and Auth.student2_id:
        r = requests.post(api(f"/api/classes/{class_id}/enrollments/bulk"), headers=headers(Auth.admin_token), json={
            "user_ids": [Auth.student2_id]
        })
        test(f"POST /api/classes/{class_id}/enrollments/bulk", r, 200,
             lambda r: r.json()["enrolled"] >= 1)

    # List enrollments
    if class_id:
        r = requests.get(api(f"/api/classes/{class_id}/enrollments"), headers=headers(Auth.admin_token))
        test(f"GET /api/classes/{class_id}/enrollments", r, 200, lambda r: isinstance(r.json(), list))

    # Student cannot create class
    r = requests.post(api("/api/classes"), headers=headers(Auth.student_token), json={
        "name": "Hacker Class"
    })
    test("POST /api/classes (student → 403)", r, 403)

    return class_id, class2_id


def test_sessions(class_id=None):
    section("5. Attendance Sessions")

    if not Auth.admin_token:
        skip("Sessions tests", "no admin token"); return None

    # Create session
    payload = {"name": "Morning Session"}
    if class_id:
        payload["class_id"] = class_id
    r = requests.post(api("/api/sessions"), headers=headers(Auth.admin_token), json=payload)
    test("POST /api/sessions (create)", r, 200, lambda r: r.json()["name"] == "Morning Session")
    session_id = r.json().get("id") if r.status_code == 200 else None

    # List sessions
    r = requests.get(api("/api/sessions"), headers=headers(Auth.admin_token))
    test("GET /api/sessions (list)", r, 200, lambda r: len(r.json()) >= 1)

    # Active session
    r = requests.get(api("/api/sessions/active"), headers=headers(Auth.admin_token))
    test("GET /api/sessions/active", r, 200)

    # Student cannot create session
    r = requests.post(api("/api/sessions"), headers=headers(Auth.student_token), json={"name": "Nope"})
    test("POST /api/sessions (student → 403)", r, 403)

    return session_id


def test_attendance(session_id=None):
    section("6. Attendance")

    if not Auth.admin_token or not session_id:
        skip("Attendance tests", "no admin token or session"); return

    # Mark attendance
    if Auth.student_id:
        r = requests.post(api("/api/attendance/mark"), headers=headers(Auth.admin_token), json={
            "session_id": session_id, "user_id": Auth.student_id
        })
        test("POST /api/attendance/mark (student1)", r, 200, lambda r: r.json()["marked"] is True)

    if Auth.student2_id:
        r = requests.post(api("/api/attendance/mark"), headers=headers(Auth.admin_token), json={
            "session_id": session_id, "user_id": Auth.student2_id
        })
        test("POST /api/attendance/mark (student2)", r, 200)

    # Duplicate mark
    if Auth.student_id:
        r = requests.post(api("/api/attendance/mark"), headers=headers(Auth.admin_token), json={
            "session_id": session_id, "user_id": Auth.student_id
        })
        test("POST /api/attendance/mark (duplicate → already_marked)", r, 200,
             lambda r: r.json()["already_marked"] is True)

    # List attendance for session
    r = requests.get(api(f"/api/attendance/session/{session_id}"), headers=headers(Auth.admin_token))
    test(f"GET /api/attendance/session/{session_id}", r, 200, lambda r: len(r.json()) >= 1)

    # History
    r = requests.get(api("/api/attendance/history"), headers=headers(Auth.admin_token))
    test("GET /api/attendance/history", r, 200, lambda r: isinstance(r.json(), list))

    # History with filters
    if Auth.student_id:
        r = requests.get(api(f"/api/attendance/history?user_id={Auth.student_id}"), headers=headers(Auth.admin_token))
        test(f"GET /api/attendance/history?user_id={Auth.student_id}", r, 200)


def test_end_session(session_id=None):
    section("7. End Session")

    if not Auth.admin_token or not session_id:
        skip("End session tests", "no token/session"); return

    r = requests.patch(api(f"/api/sessions/{session_id}/end"), headers=headers(Auth.admin_token))
    test(f"PATCH /api/sessions/{session_id}/end", r, 200,
         lambda r: r.json()["ended_at"] is not None)

    # End nonexistent
    r = requests.patch(api("/api/sessions/99999/end"), headers=headers(Auth.admin_token))
    test("PATCH /api/sessions/99999/end (not found → 404)", r, 404)


def test_analytics():
    section("8. Analytics")

    if not Auth.admin_token:
        skip("Analytics tests", "no admin token"); return

    r = requests.get(api("/api/analytics/kpis"), headers=headers(Auth.admin_token))
    test("GET /api/analytics/kpis", r, 200)

    r = requests.get(api("/api/analytics/trend?days=30"), headers=headers(Auth.admin_token))
    test("GET /api/analytics/trend", r, 200)

    r = requests.get(api("/api/analytics/by-class"), headers=headers(Auth.admin_token))
    test("GET /api/analytics/by-class", r, 200)

    r = requests.get(api("/api/analytics/by-day-of-week"), headers=headers(Auth.admin_token))
    test("GET /api/analytics/by-day-of-week", r, 200)

    r = requests.get(api("/api/analytics/heatmap?days=90"), headers=headers(Auth.admin_token))
    test("GET /api/analytics/heatmap", r, 200)

    r = requests.get(api("/api/analytics/top-students"), headers=headers(Auth.admin_token))
    test("GET /api/analytics/top-students", r, 200)

    r = requests.get(api("/api/analytics/session-stats"), headers=headers(Auth.admin_token))
    test("GET /api/analytics/session-stats", r, 200)

    # Student cannot access analytics
    r = requests.get(api("/api/analytics/kpis"), headers=headers(Auth.student_token))
    test("GET /api/analytics/kpis (student → 403)", r, 403)


def test_reports():
    section("9. Reports")

    if not Auth.admin_token:
        skip("Reports tests", "no admin token"); return

    r = requests.get(api("/api/reports/attendance"), headers=headers(Auth.admin_token))
    test("GET /api/reports/attendance", r, 200, lambda r: "records" in r.json())

    r = requests.get(api("/api/reports/attendance/export"), headers=headers(Auth.admin_token))
    test("GET /api/reports/attendance/export (CSV)", r, 200,
         lambda r: "text/csv" in r.headers.get("content-type", ""))

    # Student cannot access reports
    r = requests.get(api("/api/reports/attendance"), headers=headers(Auth.student_token))
    test("GET /api/reports/attendance (student → 403)", r, 403)


def test_audit():
    section("10. Audit Logs")

    if not Auth.admin_token:
        skip("Audit tests", "no admin token"); return

    r = requests.get(api("/api/audit/logs"), headers=headers(Auth.admin_token))
    test("GET /api/audit/logs", r, 200, lambda r: isinstance(r.json(), list))

    r = requests.get(api("/api/audit/logs?action=report.exported"), headers=headers(Auth.admin_token))
    test("GET /api/audit/logs?action=report.exported", r, 200)

    # Teacher cannot access audit
    r = requests.get(api("/api/audit/logs"), headers=headers(Auth.teacher_token))
    test("GET /api/audit/logs (teacher → 403)", r, 403)

    # Student cannot access audit
    r = requests.get(api("/api/audit/logs"), headers=headers(Auth.student_token))
    test("GET /api/audit/logs (student → 403)", r, 403)


def test_sms():
    section("11. SMS Notifications")

    if not Auth.admin_token:
        skip("SMS tests", "no admin token"); return

    # --- Templates ---
    r = requests.post(api("/api/sms/templates"), headers=headers(Auth.admin_token), json={
        "name": "Welcome Message", "body": "Welcome to our attendance system, {name}!", "category": "general"
    })
    test("POST /api/sms/templates (create)", r, 200, lambda r: r.json()["name"] == "Welcome Message")
    tpl_id = r.json().get("id") if r.status_code == 200 else None

    r = requests.post(api("/api/sms/templates"), headers=headers(Auth.admin_token), json={
        "name": "Absentee Alert", "body": "Student {name} was absent from {class}.", "category": "absentee"
    })
    test("POST /api/sms/templates (absentee template)", r, 200)
    tpl2_id = r.json().get("id") if r.status_code == 200 else None

    r = requests.post(api("/api/sms/templates"), headers=headers(Auth.teacher_token), json={
        "name": "Session Reminder", "body": "Reminder: Class starts in 30 minutes.", "category": "reminder"
    })
    test("POST /api/sms/templates (teacher creates)", r, 200)

    r = requests.get(api("/api/sms/templates"), headers=headers(Auth.admin_token))
    test("GET /api/sms/templates (list all)", r, 200, lambda r: len(r.json()) >= 3)

    r = requests.get(api("/api/sms/templates?category=absentee"), headers=headers(Auth.admin_token))
    test("GET /api/sms/templates?category=absentee", r, 200)

    # Update template
    if tpl_id:
        r = requests.put(api(f"/api/sms/templates/{tpl_id}"), headers=headers(Auth.admin_token), json={
            "name": "Welcome Message v2", "body": "Welcome aboard, {name}!"
        })
        test(f"PUT /api/sms/templates/{tpl_id} (update)", r, 200,
             lambda r: r.json()["name"] == "Welcome Message v2")

    # Student cannot create templates
    r = requests.post(api("/api/sms/templates"), headers=headers(Auth.student_token), json={
        "name": "Nope", "body": "Nope"
    })
    test("POST /api/sms/templates (student → 403)", r, 403)

    # --- Send SMS ---
    if Auth.student_id:
        r = requests.post(api("/api/sms/send"), headers=headers(Auth.admin_token), json={
            "user_id": Auth.student_id,
            "phone_number": "+1234567890",
            "message": "Hello! Your attendance has been marked.",
            "category": "attendance"
        })
        test("POST /api/sms/send (send to student1)", r, 200, lambda r: r.json()["status"] in ("delivered", "pending"))

    if Auth.student2_id:
        r = requests.post(api("/api/sms/send"), headers=headers(Auth.teacher_token), json={
            "user_id": Auth.student2_id,
            "phone_number": "+0987654321",
            "message": "Session reminder: Class at 10am",
            "category": "reminder"
        })
        test("POST /api/sms/send (teacher sends to student2)", r, 200)

    # Set preferences for students BEFORE bulk send (bulk send requires enabled prefs with phone number)
    if Auth.student_id:
        requests.put(api("/api/sms/preferences"), headers=headers(Auth.student_token), json={
            "phone_number": "+1112223333", "enabled": True
        })
    if Auth.student2_id:
        requests.put(api("/api/sms/preferences"), headers=headers(Auth.student2_token), json={
            "phone_number": "+4445556666", "enabled": True
        })

    # Bulk send
    if Auth.student_id and Auth.student2_id:
        r = requests.post(api("/api/sms/send-bulk"), headers=headers(Auth.admin_token), json={
            "user_ids": [Auth.student_id, Auth.student2_id],
            "message": "Important: Schedule change tomorrow.",
            "category": "general"
        })
        test("POST /api/sms/send-bulk", r, 200, lambda r: isinstance(r.json(), list) and len(r.json()) >= 1)

    # Student cannot send SMS
    r = requests.post(api("/api/sms/send"), headers=headers(Auth.student_token), json={
        "user_id": 1, "phone_number": "+111", "message": "hack"
    })
    test("POST /api/sms/send (student → 403)", r, 403)

    # --- Notifications history ---
    r = requests.get(api("/api/sms/notifications"), headers=headers(Auth.admin_token))
    test("GET /api/sms/notifications (admin)", r, 200, lambda r: len(r.json()) >= 1)

    r = requests.get(api("/api/sms/notifications"), headers=headers(Auth.student_token))
    test("GET /api/sms/notifications (student — own only)", r, 200)

    # --- Stats ---
    r = requests.get(api("/api/sms/stats"), headers=headers(Auth.admin_token))
    test("GET /api/sms/stats", r, 200, lambda r: "total_sent" in r.json())

    r = requests.get(api("/api/sms/stats"), headers=headers(Auth.student_token))
    test("GET /api/sms/stats (student → 403)", r, 403)

    # --- Preferences ---
    r = requests.get(api("/api/sms/preferences"), headers=headers(Auth.student_token))
    test("GET /api/sms/preferences (student — initially empty)", r, 200)

    r = requests.put(api("/api/sms/preferences"), headers=headers(Auth.student_token), json={
        "phone_number": "+1112223333",
        "attendance_alerts": True,
        "session_reminders": True,
        "absentee_alerts": False,
        "enabled": True
    })
    test("PUT /api/sms/preferences (student updates)", r, 200,
         lambda r: r.json()["phone_number"] == "+1112223333")

    r = requests.get(api("/api/sms/preferences"), headers=headers(Auth.student_token))
    test("GET /api/sms/preferences (after update)", r, 200,
         lambda r: r.json() is not None and r.json()["enabled"] is True)

    r = requests.put(api("/api/sms/preferences"), headers=headers(Auth.admin_token), json={
        "phone_number": "+9998887777", "enabled": True
    })
    test("PUT /api/sms/preferences (admin sets own)", r, 200)

    # --- Delete template ---
    if tpl2_id:
        r = requests.delete(api(f"/api/sms/templates/{tpl2_id}"), headers=headers(Auth.admin_token))
        test(f"DELETE /api/sms/templates/{tpl2_id}", r, 200, lambda r: r.json()["status"] == "deleted")

    r = requests.delete(api("/api/sms/templates/99999"), headers=headers(Auth.admin_token))
    test("DELETE /api/sms/templates/99999 (not found → 404)", r, 404)


def test_chatbot():
    section("12. Chatbot")

    if not Auth.admin_token:
        skip("Chatbot tests", "no admin token"); return

    # --- Send messages ---
    r = requests.post(api("/api/chatbot/message"), headers=headers(Auth.student_token), json={
        "message": "Hello!"
    })
    test("POST /api/chatbot/message (greeting)", r, 200,
         lambda r: r.json()["bot_response"]["role"] == "assistant")
    session_id = r.json().get("session_id") if r.status_code == 200 else None

    # Continue same session
    if session_id:
        r = requests.post(api("/api/chatbot/message"), headers=headers(Auth.student_token), json={
            "message": "What is my attendance?", "session_id": session_id
        })
        test("POST /api/chatbot/message (attendance query)", r, 200,
             lambda r: r.json()["session_id"] == session_id)

    r = requests.post(api("/api/chatbot/message"), headers=headers(Auth.student_token), json={
        "message": "help"
    })
    test("POST /api/chatbot/message (help)", r, 200)

    r = requests.post(api("/api/chatbot/message"), headers=headers(Auth.student_token), json={
        "message": "Show my profile"
    })
    test("POST /api/chatbot/message (profile)", r, 200,
         lambda r: "student1@test.com" in r.json()["bot_response"]["content"])

    r = requests.post(api("/api/chatbot/message"), headers=headers(Auth.admin_token), json={
        "message": "Are there any active sessions?"
    })
    test("POST /api/chatbot/message (session info — admin)", r, 200)

    r = requests.post(api("/api/chatbot/message"), headers=headers(Auth.student_token), json={
        "message": "What is my schedule?"
    })
    test("POST /api/chatbot/message (schedule)", r, 200)

    r = requests.post(api("/api/chatbot/message"), headers=headers(Auth.student_token), json={
        "message": "How do I export a report?"
    })
    test("POST /api/chatbot/message (report)", r, 200)

    r = requests.post(api("/api/chatbot/message"), headers=headers(Auth.student_token), json={
        "message": "Goodbye!"
    })
    test("POST /api/chatbot/message (goodbye)", r, 200)

    # Unauthenticated
    r = requests.post(api("/api/chatbot/message"), json={"message": "Hello"})
    test("POST /api/chatbot/message (unauthenticated → 401)", r, 401)

    # --- Sessions ---
    r = requests.get(api("/api/chatbot/sessions"), headers=headers(Auth.student_token))
    test("GET /api/chatbot/sessions (student)", r, 200, lambda r: len(r.json()) >= 1)

    if session_id:
        r = requests.get(api(f"/api/chatbot/sessions/{session_id}"), headers=headers(Auth.student_token))
        test(f"GET /api/chatbot/sessions/{session_id} (with messages)", r, 200,
             lambda r: len(r.json()["messages"]) >= 2)

    # Admin sessions
    r = requests.get(api("/api/chatbot/sessions"), headers=headers(Auth.admin_token))
    test("GET /api/chatbot/sessions (admin)", r, 200)

    # Nonexistent session
    r = requests.get(api("/api/chatbot/sessions/99999"), headers=headers(Auth.student_token))
    test("GET /api/chatbot/sessions/99999 (not found → 404)", r, 404)

    # --- FAQs ---
    r = requests.post(api("/api/chatbot/faqs"), headers=headers(Auth.admin_token), json={
        "question": "How do I register my face?",
        "answer": "Navigate to Register Face in the sidebar, allow camera access, and capture 5 angles.",
        "category": "registration",
        "keywords": "register,face,camera,how"
    })
    test("POST /api/chatbot/faqs (create)", r, 200, lambda r: "id" in r.json())
    faq_id = r.json().get("id") if r.status_code == 200 else None

    r = requests.post(api("/api/chatbot/faqs"), headers=headers(Auth.admin_token), json={
        "question": "What browsers are supported?",
        "answer": "Chrome, Firefox, Edge, and Safari are all supported.",
        "category": "general",
        "keywords": "browser,supported,chrome,firefox"
    })
    test("POST /api/chatbot/faqs (second FAQ)", r, 200)

    r = requests.post(api("/api/chatbot/faqs"), headers=headers(Auth.teacher_token), json={
        "question": "How to start a session?",
        "answer": "Go to Dashboard → Sessions → Create New Session.",
        "category": "sessions",
        "keywords": "session,start,create"
    })
    test("POST /api/chatbot/faqs (teacher creates)", r, 200)

    # List FAQs
    r = requests.get(api("/api/chatbot/faqs"), headers=headers(Auth.student_token))
    test("GET /api/chatbot/faqs (student can list)", r, 200, lambda r: len(r.json()) >= 3)

    r = requests.get(api("/api/chatbot/faqs?category=registration"), headers=headers(Auth.admin_token))
    test("GET /api/chatbot/faqs?category=registration", r, 200)

    # Update FAQ
    if faq_id:
        r = requests.put(api(f"/api/chatbot/faqs/{faq_id}"), headers=headers(Auth.admin_token), json={
            "answer": "Go to Register Face page, allow camera, and capture 5 angles. Make sure you're in good lighting."
        })
        test(f"PUT /api/chatbot/faqs/{faq_id} (update)", r, 200)

    # Student cannot create FAQ
    r = requests.post(api("/api/chatbot/faqs"), headers=headers(Auth.student_token), json={
        "question": "Q", "answer": "A"
    })
    test("POST /api/chatbot/faqs (student → 403)", r, 403)

    # Test FAQ matching via chatbot
    r = requests.post(api("/api/chatbot/message"), headers=headers(Auth.student_token), json={
        "message": "How do I register my face on the camera?"
    })
    test("POST /api/chatbot/message (FAQ match)", r, 200,
         lambda r: "register" in r.json()["bot_response"]["content"].lower())

    # Delete session
    if session_id:
        r = requests.delete(api(f"/api/chatbot/sessions/{session_id}"), headers=headers(Auth.student_token))
        test(f"DELETE /api/chatbot/sessions/{session_id}", r, 200, lambda r: r.json()["status"] == "deleted")

    # Delete FAQ
    if faq_id:
        r = requests.delete(api(f"/api/chatbot/faqs/{faq_id}"), headers=headers(Auth.admin_token))
        test(f"DELETE /api/chatbot/faqs/{faq_id}", r, 200, lambda r: r.json()["status"] == "deleted")


def test_faces():
    section("13. Face Registration (requires MinIO)")

    if not Auth.student_token:
        skip("Face tests", "no student token"); return

    # List faces (should be empty initially)
    r = requests.get(api("/api/faces"), headers=headers(Auth.student_token))
    test("GET /api/faces (list)", r, 200, lambda r: isinstance(r.json(), list))

    # Unauthenticated
    r = requests.get(api("/api/faces"))
    test("GET /api/faces (unauthenticated → 401)", r, 401)

    skip("POST /api/faces/register", "requires actual image file + InsightFace model")


def test_cleanup():
    """Optional: cleanup test data."""
    section("14. Cleanup (delete test users)")

    if not Auth.admin_token:
        skip("Cleanup", "no admin token"); return

    # We don't actually delete to preserve data for manual inspection
    skip("Cleanup skipped", "test data preserved for manual review")


# ===================================================================
# MAIN
# ===================================================================

def main():
    global BASE_URL

    parser = argparse.ArgumentParser(description="Test all backend APIs")
    parser.add_argument("--base-url", default="http://localhost:8000", help="Backend base URL")
    args = parser.parse_args()
    BASE_URL = args.base_url

    print(f"\n{HEADER}╔══════════════════════════════════════════════════════════╗")
    print(f"║   Face Recognition Attendance — API Test Script         ║")
    print(f"║   Target: {BASE_URL:<46} ║")
    print(f"╚══════════════════════════════════════════════════════════╝{RESET}")

    start = time.time()

    # Check server is reachable
    try:
        r = requests.get(api("/"), timeout=5)
    except requests.ConnectionError:
        print(f"\n{FAIL} Cannot connect to {BASE_URL}. Is the server running?")
        sys.exit(1)

    test_health()
    test_auth()
    test_users()
    class_id, _ = test_classes() or (None, None)
    session_id = test_sessions(class_id)
    test_attendance(session_id)
    test_end_session(session_id)
    test_analytics()
    test_reports()
    test_audit()
    test_sms()
    test_chatbot()
    test_faces()
    test_cleanup()

    elapsed = time.time() - start

    print(f"\n{HEADER}{'='*60}")
    print(f"  RESULTS")
    print(f"{'='*60}{RESET}")
    print(f"  {PASS} Passed:  {results['passed']}")
    print(f"  {FAIL} Failed:  {results['failed']}")
    print(f"  {SKIP} Skipped: {results['skipped']}")
    print(f"  Total:   {results['passed'] + results['failed'] + results['skipped']}")
    print(f"  Time:    {elapsed:.2f}s")
    print()

    if results["failed"] > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
