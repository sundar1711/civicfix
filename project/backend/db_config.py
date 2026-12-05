import os
import sqlite3
import pymysql
from werkzeug.security import generate_password_hash

MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
MYSQL_USER = os.environ.get("MYSQL_USER", "root")
MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
MYSQL_DB = os.environ.get("MYSQL_DB", "vhnsnc_complaints")
MYSQL_PORT = int(os.environ.get("MYSQL_PORT", 3306))
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(PROJECT_DIR, "database")
SQLITE_DB_PATH = os.path.join(DB_DIR, "vhnsnc_complaints.db")

class DatabaseManager:
    def __init__(self):
        self.use_sqlite = False
        self._check_connection()

    def _check_connection(self):
        try:
            conn = pymysql.connect(
                host=MYSQL_HOST,
                user=MYSQL_USER,
                password=MYSQL_PASSWORD,
                port=MYSQL_PORT,
                cursorclass=pymysql.cursors.DictCursor,
                connect_timeout=3
            )
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_DB}")
            conn.select_db(MYSQL_DB)
            conn.close()
            self.use_sqlite = False
            print("[DB Manager] Connected to MySQL successfully.")
            self.init_mysql_schema()
        except Exception as e:
            print(f"[DB Manager] MySQL not available ({e}). Falling back seamlessly to SQLite.")
            self.use_sqlite = True
            self.init_sqlite_schema()

    def get_connection(self):
        if self.use_sqlite:
            conn = sqlite3.connect(SQLITE_DB_PATH)
            conn.row_factory = sqlite3.Row
            return conn
        else:
            return pymysql.connect(
                host=MYSQL_HOST,
                user=MYSQL_USER,
                password=MYSQL_PASSWORD,
                database=MYSQL_DB,
                port=MYSQL_PORT,
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=True
            )

    def init_sqlite_schema(self):
        os.makedirs(DB_DIR, exist_ok=True)
        conn = sqlite3.connect(SQLITE_DB_PATH)
        cursor = conn.cursor()

        cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            user_type TEXT NOT NULL,
            roll_number TEXT,
            class_name TEXT,
            department TEXT,
            designation TEXT,
            contact TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            category TEXT NOT NULL,
            current_workload INTEGER DEFAULT 0,
            availability INTEGER DEFAULT 1,
            location TEXT DEFAULT 'Main Campus',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            location TEXT NOT NULL,
            image_path TEXT,
            status TEXT DEFAULT 'New',
            assigned_staff_id INTEGER,
            suggested_action TEXT,
            assignment_reason TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            target_resolution_time DATETIME NOT NULL,
            resolved_at DATETIME,
            is_overdue INTEGER DEFAULT 0,
            confirmation_status TEXT DEFAULT 'Pending',
            user_rating INTEGER,
            user_feedback TEXT,
            confirmed_at DATETIME,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (assigned_staff_id) REFERENCES staff(id)
        );

        CREATE TABLE IF NOT EXISTS complaint_duplicates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            primary_complaint_id INTEGER NOT NULL,
            duplicate_complaint_id INTEGER NOT NULL,
            similarity_score REAL NOT NULL,
            merged_by_admin INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS status_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            complaint_id INTEGER NOT NULL,
            old_status TEXT NOT NULL,
            new_status TEXT NOT NULL,
            changed_by TEXT DEFAULT 'System',
            changed_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS chat_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            user_role TEXT DEFAULT 'User',
            message TEXT NOT NULL,
            reply TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # Ensure columns exist if table was previously created
        try:
            cursor.execute("ALTER TABLE complaints ADD COLUMN confirmation_status TEXT DEFAULT 'Pending'")
        except Exception: pass
        try:
            cursor.execute("ALTER TABLE complaints ADD COLUMN user_rating INTEGER")
        except Exception: pass
        try:
            cursor.execute("ALTER TABLE complaints ADD COLUMN user_feedback TEXT")
        except Exception: pass
        try:
            cursor.execute("ALTER TABLE complaints ADD COLUMN confirmed_at DATETIME")
        except Exception: pass

        # Seed initial admin if not present
        cursor.execute("SELECT id FROM admins WHERE email = 'admin@vhnsnc.edu.in'")
        if not cursor.fetchone():
            default_pass = generate_password_hash("admin123")
            cursor.execute("INSERT INTO admins (name, email, password_hash) VALUES (?, ?, ?)",
                           ("Chief Administrator", "admin@vhnsnc.edu.in", default_pass))

        # Seed initial users for quick demo testing if not present
        cursor.execute("SELECT id FROM users WHERE email = 'student@vhnsnc.edu.in'")
        if not cursor.fetchone():
            std_pass = generate_password_hash("student123")
            cursor.execute("""
                INSERT INTO users (name, email, password_hash, user_type, roll_number, class_name, department, contact)
                VALUES (?, ?, ?, 'Student', '21UCA042', '3rd BCA A', 'Computer Applications', '9876543210')
            """, ("Karthik Raja", "student@vhnsnc.edu.in", std_pass))

        # Seed staff if empty
        cursor.execute("SELECT COUNT(*) FROM staff")
        if cursor.fetchone()[0] == 0:
            staff_members = [
                ('S. Kumar', 'kumar.elec@vhnsnc.edu.in', 'Electrical', 1, 1, 'Main Block'),
                ('M. Murugan', 'murugan.elec@vhnsnc.edu.in', 'Electrical', 3, 1, 'Science Block'),
                ('R. Selvam', 'selvam.plumb@vhnsnc.edu.in', 'Plumbing', 0, 1, 'Main Campus'),
                ('P. Kannan', 'kannan.civil@vhnsnc.edu.in', 'Civil/Furniture', 2, 1, 'MBA Block'),
                ('A. Sundaram', 'sundaram.net@vhnsnc.edu.in', 'Network/IT', 1, 1, 'IT Block'),
                ('V. Pandian', 'pandian.clean@vhnsnc.edu.in', 'Housekeeping', 0, 1, 'Hostel Area'),
                ('K. Raman', 'raman.lab@vhnsnc.edu.in', 'Lab Equipment', 1, 1, 'Science Block')
            ]
            cursor.executemany("INSERT INTO staff (name, email, category, current_workload, availability, location) VALUES (?, ?, ?, ?, ?, ?)", staff_members)

        conn.commit()
        conn.close()
        print("[DB Manager] SQLite database initialized successfully.")

    def init_mysql_schema(self):
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            schema_path = os.path.join(DB_DIR, "schema.sql")
            if os.path.exists(schema_path):
                with open(schema_path, "r", encoding="utf-8") as f:
                    sql_statements = f.read().split(";")
                    for stmt in sql_statements:
                        if stmt.strip():
                            try:
                                cursor.execute(stmt)
                            except Exception:
                                pass  # Ignore "table already exists" errors safely

            # Seed admin ONLY if not already present (never reset existing password)
            cursor.execute("SELECT id FROM admins WHERE email = 'admin@vhnsnc.edu.in'")
            if not cursor.fetchone():
                default_pass = generate_password_hash("admin123")
                cursor.execute(
                    "INSERT INTO admins (name, email, password_hash) VALUES (%s, %s, %s)",
                    ("Chief Administrator", "admin@vhnsnc.edu.in", default_pass)
                )

            # Seed demo student ONLY if not already present (never reset existing password)
            cursor.execute("SELECT id FROM users WHERE email = 'student@vhnsnc.edu.in'")
            if not cursor.fetchone():
                std_pass = generate_password_hash("student123")
                cursor.execute("""
                    INSERT INTO users (name, email, password_hash, user_type, roll_number, class_name, department, contact)
                    VALUES ('S. Karthik Raja', 'student@vhnsnc.edu.in', %s, 'Student', '21UCA042', '3rd BCA A', 'Computer Applications', '9876543210')
                """, (std_pass,))

            # Seed staff ONLY if table is completely empty
            cursor.execute("SELECT COUNT(*) as cnt FROM staff")
            cnt_row = cursor.fetchone()
            cnt = cnt_row["cnt"] if isinstance(cnt_row, dict) else cnt_row[0]
            if cnt == 0:
                staff_members = [
                    ('S. Kumar', 'kumar.elec@vhnsnc.edu.in', 'Electrical', 1, 1, 'Main Block'),
                    ('M. Murugan', 'murugan.elec@vhnsnc.edu.in', 'Electrical', 3, 1, 'Science Block'),
                    ('R. Selvam', 'selvam.plumb@vhnsnc.edu.in', 'Plumbing', 0, 1, 'Main Campus'),
                    ('P. Kannan', 'kannan.civil@vhnsnc.edu.in', 'Civil/Furniture', 2, 1, 'MBA Block'),
                    ('A. Sundaram', 'sundaram.net@vhnsnc.edu.in', 'Network/IT', 1, 1, 'IT Block'),
                    ('V. Pandian', 'pandian.clean@vhnsnc.edu.in', 'Housekeeping', 0, 1, 'Hostel Area'),
                    ('K. Raman', 'raman.lab@vhnsnc.edu.in', 'Lab Equipment', 1, 1, 'Science Block')
                ]
                cursor.executemany(
                    "INSERT INTO staff (name, email, category, current_workload, availability, location) VALUES (%s, %s, %s, %s, %s, %s)",
                    staff_members
                )

            conn.close()
            print("[DB Manager] MySQL schema initialized successfully (data preserved).")
        except Exception as e:
            print(f"[DB Manager] MySQL schema init notice: {e}")

db_manager = DatabaseManager()
