import os
import io
import csv
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template, send_from_directory, session, Response
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

# Load environment variables
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(env_path)

from db_config import db_manager
from ml_service import ml_service
from email_service import email_service
from chatbot_service import chatbot_service
from sla_service import sla_service

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(PROJECT_DIR, "static")
TEMPLATES_DIR = os.path.join(PROJECT_DIR, "templates")
UPLOAD_FOLDER = os.path.join(STATIC_DIR, "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__, static_folder=STATIC_DIR, template_folder=TEMPLATES_DIR)
app.secret_key = os.environ.get("SECRET_KEY", "vhnsnc_complaint_portal_secret_key_2026")
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def get_ph():
    return "?" if db_manager.use_sqlite else "%s"

def dict_row(cursor, row):
    if row is None:
        return None
    if isinstance(row, dict):
        return row
    fields = [column[0] for column in cursor.description]
    return dict(zip(fields, row))

def dict_rows(cursor, rows):
    if not rows:
        return []
    if isinstance(rows[0], dict):
        return rows
    fields = [column[0] for column in cursor.description]
    return [dict(zip(fields, r)) for r in rows]

# --- Static & SPA Page Routes ---
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/static/<path:filename>")
def serve_static(filename):
    return send_from_directory(STATIC_DIR, filename)

# --- Authentication API Routes (Unified Login & Register) ---
@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.json or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    user_type = data.get("user_type", "Student") # Student, Teaching Staff, Non-Teaching Staff
    roll_number = data.get("roll_number", "").strip()
    class_name = data.get("class_name", "").strip()
    department = data.get("department", "").strip()
    designation = data.get("designation", "").strip()
    contact = data.get("contact", "").strip()

    if not name or not email or not password:
        return jsonify({"success": False, "error": "Name, email, and password are required."}), 400

    conn = db_manager.get_connection()
    cursor = conn.cursor()
    ph = get_ph()

    try:
        cursor.execute(f"SELECT id FROM users WHERE email = {ph}", (email,))
        if cursor.fetchone():
            conn.close()
            return jsonify({"success": False, "error": "An account with this email address already exists."}), 400

        pwd_hash = generate_password_hash(password)
        
        cursor.execute(f"""
            INSERT INTO users (name, email, password_hash, user_type, roll_number, class_name, department, designation, contact)
            VALUES ({ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph})
        """, (name, email, pwd_hash, user_type, roll_number, class_name, department, designation, contact))
        
        user_id = cursor.lastrowid
        if db_manager.use_sqlite:
            conn.commit()
        conn.close()

        session["user_id"] = user_id
        session["user_role"] = "User"
        session["user_name"] = name
        session["user_email"] = email

        return jsonify({
            "success": True,
            "message": "Registration successful!",
            "user": {"id": user_id, "name": name, "email": email, "user_type": user_type, "role": "User"}
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.json or {}
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"success": False, "error": "Email and password are required."}), 400

    conn = db_manager.get_connection()
    cursor = conn.cursor()
    ph = get_ph()

    try:
        # 1. First check if Admin email matches
        cursor.execute(f"SELECT * FROM admins WHERE email = {ph}", (email,))
        admin_account = dict_row(cursor, cursor.fetchone())

        if admin_account and check_password_hash(admin_account["password_hash"], password):
            session["admin_id"] = admin_account["id"]
            session["user_role"] = "Admin"
            session["user_name"] = admin_account["name"]
            session["user_email"] = admin_account["email"]
            conn.close()
            return jsonify({
                "success": True,
                "message": "Admin login successful!",
                "user": {"id": admin_account["id"], "name": admin_account["name"], "email": admin_account["email"], "role": "Admin"}
            })

        # 2. Check General Users (Students / Staff)
        cursor.execute(f"SELECT * FROM users WHERE email = {ph}", (email,))
        user_account = dict_row(cursor, cursor.fetchone())

        if user_account and check_password_hash(user_account["password_hash"], password):
            session["user_id"] = user_account["id"]
            session["user_role"] = "User"
            session["user_name"] = user_account["name"]
            session["user_email"] = user_account["email"]
            conn.close()
            return jsonify({
                "success": True,
                "message": "Login successful!",
                "user": {
                    "id": user_account["id"],
                    "name": user_account["name"],
                    "email": user_account["email"],
                    "user_type": user_account["user_type"],
                    "roll_number": user_account.get("roll_number"),
                    "department": user_account.get("department"),
                    "role": "User"
                }
            })

        conn.close()
        return jsonify({"success": False, "error": "Invalid email or password."}), 401

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/auth/me", methods=["GET"])
def get_current_user():
    role = session.get("user_role")
    if role == "Admin":
        return jsonify({
            "authenticated": True,
            "user": {"id": session.get("admin_id"), "name": session.get("user_name"), "email": session.get("user_email"), "role": "Admin"}
        })
    elif role == "User":
        conn = db_manager.get_connection()
        cursor = conn.cursor()
        ph = get_ph()
        uid = session.get("user_id")
        cursor.execute(f"SELECT id, name, email, user_type, roll_number, class_name, department, designation, contact FROM users WHERE id = {ph}", (uid,))
        u = dict_row(cursor, cursor.fetchone())
        conn.close()
        if u:
            u["role"] = "User"
            return jsonify({"authenticated": True, "user": u})
    return jsonify({"authenticated": False})

@app.route("/api/auth/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"success": True, "message": "Logged out successfully."})

# --- Staff Management API Routes (Add & Edit Staff) ---
@app.route("/api/admin/staff", methods=["GET"])
def get_staff_list():
    conn = db_manager.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email, category, current_workload, availability, location FROM staff ORDER BY id ASC")
    staff_members = dict_rows(cursor, cursor.fetchall())
    conn.close()
    return jsonify({"success": True, "staff": staff_members})

@app.route("/api/admin/staff", methods=["POST"])
def add_staff():
    if session.get("user_role") != "Admin":
        return jsonify({"success": False, "error": "Admin privileges required."}), 403

    data = request.json or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    category = data.get("category", "Electrical").strip()
    location = data.get("location", "Main Campus").strip()

    if not name or not category:
        return jsonify({"success": False, "error": "Staff name and category team required."}), 400

    conn = db_manager.get_connection()
    cursor = conn.cursor()
    ph = get_ph()

    cursor.execute(f"INSERT INTO staff (name, email, category, current_workload, availability, location) VALUES ({ph}, {ph}, {ph}, 0, 1, {ph})", (name, email, category, location))
    if db_manager.use_sqlite: conn.commit()
    conn.close()

    return jsonify({"success": True, "message": f"Staff member {name} added successfully."})

@app.route("/api/admin/staff/<int:sid>", methods=["PUT"])
def edit_staff(sid):
    if session.get("user_role") != "Admin":
        return jsonify({"success": False, "error": "Admin privileges required."}), 403

    data = request.json or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    category = data.get("category", "").strip()
    location = data.get("location", "").strip()
    availability = int(data.get("availability", 1))

    conn = db_manager.get_connection()
    cursor = conn.cursor()
    ph = get_ph()

    cursor.execute(f"UPDATE staff SET name = {ph}, email = {ph}, category = {ph}, location = {ph}, availability = {ph} WHERE id = {ph}", (name, email, category, location, availability, sid))
    if db_manager.use_sqlite: conn.commit()
    conn.close()

    return jsonify({"success": True, "message": f"Staff record #{sid} updated successfully."})

# --- Complaint Submission & Live AI Preview API Routes ---
@app.route("/api/complaints/predict", methods=["POST"])
def predict_complaint():
    data = request.json or {}
    title = data.get("title", "").strip()
    description = data.get("description", "").strip()
    location = data.get("location", "").strip()
    user_category = data.get("category", "").strip()

    if not title or not description:
        return jsonify({"success": False, "error": "Title and description required."}), 400

    prediction = ml_service.predict_complaint_details(title, description, user_category if user_category else None)

    conn = db_manager.get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, title, description, location, category, status 
        FROM complaints 
        WHERE status IN ('New', 'Assigned', 'In-Progress')
        ORDER BY id DESC LIMIT 100
    """)
    open_complaints = dict_rows(cursor, cursor.fetchall())

    duplicates = ml_service.detect_duplicates(title, description, location, open_complaints)

    cursor.execute("SELECT id, name, category, current_workload, availability, location FROM staff WHERE availability = 1")
    staff_list = dict_rows(cursor, cursor.fetchall())
    conn.close()

    rec_staff, rec_reason = ml_service.recommend_staff_assignment(prediction["final_category"], prediction["predicted_priority"], location, staff_list)

    return jsonify({
        "success": True,
        "prediction": prediction,
        "duplicates": duplicates,
        "recommended_staff": rec_staff,
        "recommendation_reason": rec_reason
    })

@app.route("/api/complaints", methods=["POST"])
def create_complaint():
    if not session.get("user_id"):
        return jsonify({"success": False, "error": "Authentication required to submit complaint."}), 401

    user_id = session.get("user_id")
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    location = request.form.get("location", "").strip()
    user_category = request.form.get("category", "").strip()
    
    if not title or not description or not location:
        return jsonify({"success": False, "error": "Title, description, and location are required."}), 400

    image_path = None
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename != '':
            filename = secure_filename(f"{int(datetime.now().timestamp())}_{file.filename}")
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            image_path = f"/static/uploads/{filename}"

    ml_out = ml_service.predict_complaint_details(title, description, user_category)
    category = ml_out["final_category"]
    priority = ml_out["predicted_priority"]
    suggested_action = ml_out["suggested_action"]

    target_res_dt = sla_service.calculate_target_resolution_time(priority)
    target_res_str = target_res_dt.strftime("%Y-%m-%d %H:%M:%S")

    conn = db_manager.get_connection()
    cursor = conn.cursor()
    ph = get_ph()

    cursor.execute("SELECT id, name, category, current_workload, availability, location FROM staff WHERE availability = 1")
    staff_list = dict_rows(cursor, cursor.fetchall())
    rec_staff, rec_reason = ml_service.recommend_staff_assignment(category, priority, location, staff_list)

    assigned_staff_id = rec_staff["id"] if rec_staff else None
    initial_status = "Assigned" if assigned_staff_id else "New"

    try:
        cursor.execute(f"""
            INSERT INTO complaints 
            (user_id, title, description, category, priority, location, image_path, status, assigned_staff_id, suggested_action, assignment_reason, target_resolution_time)
            VALUES ({ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph}, {ph})
        """, (user_id, title, description, category, priority, location, image_path, initial_status, assigned_staff_id, suggested_action, rec_reason, target_res_str))
        
        complaint_id = cursor.lastrowid
        if db_manager.use_sqlite: conn.commit()

        if assigned_staff_id:
            cursor.execute(f"UPDATE staff SET current_workload = current_workload + 1 WHERE id = {ph}", (assigned_staff_id,))
            if db_manager.use_sqlite: conn.commit()

        cursor.execute(f"""
            INSERT INTO status_log (complaint_id, old_status, new_status, changed_by)
            VALUES ({ph}, 'Created', {ph}, 'AI Automated System')
        """, (complaint_id, initial_status))
        if db_manager.use_sqlite: conn.commit()

        cursor.execute(f"SELECT id, title, description, location, category, status FROM complaints WHERE status IN ('New', 'Assigned', 'In-Progress') AND id != {ph}", (complaint_id,))
        open_tickets = dict_rows(cursor, cursor.fetchall())
        dups = ml_service.detect_duplicates(title, description, location, open_tickets)

        for dup in dups:
            cursor.execute(f"""
                INSERT INTO complaint_duplicates (primary_complaint_id, duplicate_complaint_id, similarity_score)
                VALUES ({ph}, {ph}, {ph})
            """, (dup["complaint_id"], complaint_id, dup["similarity_score"]))
        if db_manager.use_sqlite: conn.commit()

        user_email = session.get("user_email")
        user_name = session.get("user_name")
        email_service.send_submission_confirmation(user_email, user_name, complaint_id, title, category, priority, target_res_str)

        conn.close()

        return jsonify({
            "success": True,
            "message": "Complaint submitted successfully!",
            "complaint_id": complaint_id,
            "category": category,
            "priority": priority,
            "assigned_staff": rec_staff["name"] if rec_staff else "Unassigned",
            "assignment_reason": rec_reason,
            "duplicates_found": len(dups)
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# --- Complaints Listing, Status Update & Confirmation API Routes ---
@app.route("/api/complaints", methods=["GET"])
def get_complaints():
    conn = db_manager.get_connection()
    sla_service.check_and_escalate_overdue(conn)
    cursor = conn.cursor()
    ph = get_ph()

    status = request.args.get("status")
    category = request.args.get("category")
    priority = request.args.get("priority")
    user_only = request.args.get("user_only")

    query = """
        SELECT c.*, u.name as reporter_name, u.email as reporter_email, u.user_type, s.name as staff_name
        FROM complaints c
        JOIN users u ON c.user_id = u.id
        LEFT JOIN staff s ON c.assigned_staff_id = s.id
        WHERE 1=1
    """
    params = []

    if user_only == "true" or session.get("user_role") == "User":
        query += f" AND c.user_id = {ph}"
        params.append(session.get("user_id"))

    if status:
        query += f" AND c.status = {ph}"
        params.append(status)

    if category:
        query += f" AND c.category = {ph}"
        params.append(category)

    if priority:
        query += f" AND c.priority = {ph}"
        params.append(priority)

    query += " ORDER BY c.id DESC"

    cursor.execute(query, params)
    complaints = dict_rows(cursor, cursor.fetchall())
    conn.close()

    return jsonify({"success": True, "complaints": complaints})

@app.route("/api/complaints/<int:cid>", methods=["GET"])
def get_complaint_detail(cid):
    conn = db_manager.get_connection()
    cursor = conn.cursor()
    ph = get_ph()

    query = f"""
        SELECT c.*, u.name as reporter_name, u.email as reporter_email, u.user_type, u.roll_number, u.department, u.contact, s.name as staff_name, s.category as staff_category
        FROM complaints c
        JOIN users u ON c.user_id = u.id
        LEFT JOIN staff s ON c.assigned_staff_id = s.id
        WHERE c.id = {ph}
    """
    cursor.execute(query, (cid,))
    complaint = dict_row(cursor, cursor.fetchone())

    if not complaint:
        conn.close()
        return jsonify({"success": False, "error": "Complaint not found."}), 404

    cursor.execute(f"SELECT * FROM status_log WHERE complaint_id = {ph} ORDER BY id ASC", (cid,))
    logs = dict_rows(cursor, cursor.fetchall())

    cursor.execute(f"""
        SELECT cd.*, c.title, c.status
        FROM complaint_duplicates cd
        JOIN complaints c ON cd.duplicate_complaint_id = c.id
        WHERE cd.primary_complaint_id = {ph}
    """, (cid,))
    duplicates = dict_rows(cursor, cursor.fetchall())

    conn.close()
    return jsonify({"success": True, "complaint": complaint, "status_history": logs, "duplicates": duplicates})

@app.route("/api/complaints/<int:cid>/status", methods=["PUT"])
def update_complaint_status(cid):
    if session.get("user_role") != "Admin":
        return jsonify({"success": False, "error": "Admin privileges required."}), 403

    data = request.json or {}
    new_status = data.get("status")
    changed_by = session.get("user_name", "Admin")

    if not new_status:
        return jsonify({"success": False, "error": "Status value required."}), 400

    conn = db_manager.get_connection()
    cursor = conn.cursor()
    ph = get_ph()

    cursor.execute(f"SELECT c.*, u.name as reporter_name, u.email as reporter_email FROM complaints c JOIN users u ON c.user_id = u.id WHERE c.id = {ph}", (cid,))
    complaint = dict_row(cursor, cursor.fetchone())

    if not complaint:
        conn.close()
        return jsonify({"success": False, "error": "Complaint not found."}), 404

    old_status = complaint["status"]
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # If Admin selects "Resolved", set status to "Waiting for Confirmation"
    actual_status = "Waiting for Confirmation" if new_status in ["Resolved", "Waiting for Confirmation"] else new_status
    resolved_at = now_str if "Resolved" in actual_status or "Waiting" in actual_status else complaint.get("resolved_at")

    cursor.execute(f"UPDATE complaints SET status = {ph}, resolved_at = {ph} WHERE id = {ph}", (actual_status, resolved_at, cid))
    cursor.execute(f"INSERT INTO status_log (complaint_id, old_status, new_status, changed_by) VALUES ({ph}, {ph}, {ph}, {ph})", (cid, old_status, actual_status, changed_by))
    if db_manager.use_sqlite: conn.commit()

    # Send relevant email notification to user
    if actual_status == "Waiting for Confirmation":
        email_service.send_confirmation_request(complaint["reporter_email"], complaint["reporter_name"], complaint["user_id"], cid, complaint["title"])
    else:
        email_service.send_status_update(complaint["reporter_email"], complaint["reporter_name"], cid, complaint["title"], actual_status)

    conn.close()
    return jsonify({"success": True, "message": f"Complaint #{cid} status updated to {actual_status}."})

@app.route("/api/complaints/<int:cid>/confirm", methods=["POST"])
def confirm_user_resolution(cid):
    if not session.get("user_id"):
        return jsonify({"success": False, "error": "Authentication required."}), 401

    data = request.json or {}
    rating = int(data.get("rating", 5))
    feedback = data.get("feedback", "").strip()

    conn = db_manager.get_connection()
    cursor = conn.cursor()
    ph = get_ph()

    cursor.execute(f"SELECT c.*, u.name as reporter_name, u.email as reporter_email FROM complaints c JOIN users u ON c.user_id = u.id WHERE c.id = {ph}", (cid,))
    complaint = dict_row(cursor, cursor.fetchone())

    if not complaint:
        conn.close()
        return jsonify({"success": False, "error": "Complaint not found."}), 404

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(f"""
        UPDATE complaints 
        SET status = 'Resolved & Confirmed', confirmation_status = 'Confirmed', user_rating = {ph}, user_feedback = {ph}, confirmed_at = {ph}
        WHERE id = {ph}
    """, (rating, feedback, now_str, cid))

    cursor.execute(f"INSERT INTO status_log (complaint_id, old_status, new_status, changed_by) VALUES ({ph}, 'Waiting for Confirmation', 'Resolved & Confirmed', 'User')", (cid,))
    
    if complaint.get("assigned_staff_id"):
        cursor.execute(f"UPDATE staff SET current_workload = MAX(0, current_workload - 1) WHERE id = {ph}", (complaint["assigned_staff_id"],))

    if db_manager.use_sqlite: conn.commit()

    # Send final confirmation email
    email_service.send_status_update(complaint["reporter_email"], complaint["reporter_name"], cid, complaint["title"], "Resolved & Confirmed")

    conn.close()
    return jsonify({"success": True, "message": f"Thank you! Ticket #{cid} resolution confirmed."})

@app.route("/api/complaints/<int:cid>/assign", methods=["PUT"])
def reassign_staff(cid):
    if session.get("user_role") != "Admin":
        return jsonify({"success": False, "error": "Admin privileges required."}), 403

    data = request.json or {}
    staff_id = data.get("staff_id")
    reason = data.get("reason", "Reassigned manually by administrator.")

    conn = db_manager.get_connection()
    cursor = conn.cursor()
    ph = get_ph()

    cursor.execute(f"SELECT name FROM staff WHERE id = {ph}", (staff_id,))
    stf = dict_row(cursor, cursor.fetchone())

    if not stf:
        conn.close()
        return jsonify({"success": False, "error": "Staff member not found."}), 404

    cursor.execute(f"SELECT c.*, u.name as reporter_name, u.email as reporter_email FROM complaints c JOIN users u ON c.user_id = u.id WHERE c.id = {ph}", (cid,))
    complaint = dict_row(cursor, cursor.fetchone())

    reason_str = f"Reassigned to {stf['name']} by Admin: {reason}"

    cursor.execute(f"UPDATE complaints SET assigned_staff_id = {ph}, status = 'Assigned', assignment_reason = {ph} WHERE id = {ph}", (staff_id, reason_str, cid))
    cursor.execute(f"UPDATE staff SET current_workload = current_workload + 1 WHERE id = {ph}", (staff_id,))
    if db_manager.use_sqlite: conn.commit()

    if complaint:
        email_service.send_staff_reassignment_alert(complaint["reporter_email"], complaint["reporter_name"], cid, complaint["title"], stf["name"], reason)

    conn.close()
    return jsonify({"success": True, "message": f"Complaint #{cid} reassigned to {stf['name']}."})

# --- Admin Analytics Dashboard & Query API Routes ---
@app.route("/api/admin/dashboard", methods=["GET"])
def admin_dashboard():
    conn = db_manager.get_connection()
    sla_service.check_and_escalate_overdue(conn)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as total FROM complaints")
    total = cursor.fetchone()
    total_count = total["total"] if isinstance(total, dict) else total[0]

    cursor.execute("SELECT status, COUNT(*) as cnt FROM complaints GROUP BY status")
    status_counts = {r["status"] if isinstance(r, dict) else r[0]: r["cnt"] if isinstance(r, dict) else r[1] for r in cursor.fetchall()}

    cursor.execute("SELECT category, COUNT(*) as cnt FROM complaints GROUP BY category")
    category_counts = {r["category"] if isinstance(r, dict) else r[0]: r["cnt"] if isinstance(r, dict) else r[1] for r in cursor.fetchall()}

    cursor.execute("SELECT priority, COUNT(*) as cnt FROM complaints GROUP BY priority")
    priority_counts = {r["priority"] if isinstance(r, dict) else r[0]: r["cnt"] if isinstance(r, dict) else r[1] for r in cursor.fetchall()}

    cursor.execute("SELECT id, name, category, current_workload, availability, location FROM staff ORDER BY current_workload DESC")
    staff_workload = dict_rows(cursor, cursor.fetchall())

    conn.close()

    return jsonify({
        "success": True,
        "metrics": {
            "total": total_count,
            "new": status_counts.get("New", 0),
            "assigned": status_counts.get("Assigned", 0),
            "in_progress": status_counts.get("In-Progress", 0),
            "waiting": status_counts.get("Waiting for Confirmation", 0),
            "resolved": status_counts.get("Resolved & Confirmed", 0) + status_counts.get("Resolved", 0),
            "overdue": status_counts.get("Overdue", 0),
            "critical": priority_counts.get("Critical", 0)
        },
        "category_counts": category_counts,
        "priority_counts": priority_counts,
        "staff_workload": staff_workload
    })

@app.route("/api/admin/query", methods=["POST"])
def admin_query():
    if session.get("user_role") != "Admin":
        return jsonify({"success": False, "error": "Admin privileges required."}), 403

    data = request.json or {}
    query_text = data.get("query", "").strip()
    lang = data.get("lang", "en")

    if not query_text:
        return jsonify({"success": False, "error": "Query string required."}), 400

    conn = db_manager.get_connection()
    reply = chatbot_service.process_chat("Admin", session.get("admin_id", 1), query_text, conn, lang)
    conn.close()

    return jsonify({"success": True, "reply": reply})

@app.route("/api/chatbot/message", methods=["POST"])
def chatbot_message():
    data = request.json or {}
    message = data.get("message", "").strip()
    lang = data.get("lang", "en")
    user_role = session.get("user_role", "User")
    user_id = session.get("user_id") or session.get("admin_id") or 0

    if not message:
        return jsonify({"success": False, "error": "Message required."}), 400

    conn = db_manager.get_connection()
    reply = chatbot_service.process_chat(user_role, user_id, message, conn, lang)
    conn.close()

    return jsonify({"success": True, "reply": reply})

# --- Export Report & Email Forwarding API Routes ---
def generate_csv_report_data(time_filter="all"):
    conn = db_manager.get_connection()
    cursor = conn.cursor()
    ph = get_ph()

    where_clause = ""
    params = []
    now = datetime.now()

    if time_filter == "daily":
        target = (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
        where_clause = f" WHERE c.created_at >= {ph}"
        params.append(target)
    elif time_filter == "weekly":
        target = (now - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        where_clause = f" WHERE c.created_at >= {ph}"
        params.append(target)
    elif time_filter == "monthly":
        target = (now - timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
        where_clause = f" WHERE c.created_at >= {ph}"
        params.append(target)

    query = f"""
        SELECT c.id, c.title, c.category, c.priority, c.location, c.status, 
               u.name as reporter, s.name as assigned_staff, c.created_at, c.target_resolution_time, c.resolved_at,
               c.user_rating, c.user_feedback
        FROM complaints c
        JOIN users u ON c.user_id = u.id
        LEFT JOIN staff s ON c.assigned_staff_id = s.id
        {where_clause}
        ORDER BY c.id DESC
    """
    cursor.execute(query, params)
    rows = dict_rows(cursor, cursor.fetchall())
    conn.close()

    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(["Ticket ID", "Title", "Category", "Priority", "Location", "Status", "Reporter", "Assigned Staff", "Created At", "Target SLA Time", "Resolved At", "Rating", "User Feedback"])
    for r in rows:
        cw.writerow([r["id"], r["title"], r["category"], r["priority"], r["location"], r["status"], r["reporter"], r["assigned_staff"] or "Unassigned", r["created_at"], r["target_resolution_time"], r["resolved_at"] or "-", r.get("user_rating") or "-", r.get("user_feedback") or "-"])
    return si.getvalue()

@app.route("/api/reports/download", methods=["GET"])
def download_report():
    time_filter = request.args.get("filter", "all").lower()
    csv_data = generate_csv_report_data(time_filter)
    filename = f"VHNSNC_Complaint_Report_{time_filter}.csv"

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@app.route("/api/reports/forward", methods=["POST"])
def forward_report():
    if session.get("user_role") != "Admin":
        return jsonify({"success": False, "error": "Admin privileges required."}), 403

    data = request.json or {}
    recipient = data.get("email", "").strip()
    time_filter = data.get("filter", "all").lower()

    if not recipient:
        return jsonify({"success": False, "error": "Recipient email address required."}), 400

    csv_data = generate_csv_report_data(time_filter)
    success = email_service.send_forward_report(recipient, csv_data, f"VHNSNC Maintenance Report ({time_filter.capitalize()})")

    if success:
        return jsonify({"success": True, "message": f"Report successfully forwarded to {recipient}."})
    return jsonify({"success": False, "error": "Failed to dispatch email report."}), 500

if __name__ == "__main__":
    print("Starting VHNSNC Complaint Portal Server on http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
