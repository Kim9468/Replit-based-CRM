from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from zoneinfo import ZoneInfo


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "crm.db"
HOST = "127.0.0.1"
PORT = 8010
APP_TZ = ZoneInfo("Asia/Bangkok")


def now_dt() -> datetime:
    return datetime.now(APP_TZ).replace(tzinfo=None, microsecond=0)


def now_iso() -> str:
    return now_dt().isoformat()


def sync_customer_next_follow_up(conn: sqlite3.Connection, customer_id: int) -> None:
    row = conn.execute(
        """
        SELECT due_at
        FROM tasks
        WHERE customer_id = ? AND status = 'pending'
        ORDER BY datetime(due_at) ASC, id ASC
        LIMIT 1
        """,
        (customer_id,),
    ).fetchone()
    conn.execute(
        """
        UPDATE customers
        SET next_follow_up_at = ?, updated_at = ?
        WHERE id = ?
        """,
        (row["due_at"] if row else None, now_iso(), customer_id),
    )


def sync_all_next_follow_ups(conn: sqlite3.Connection) -> None:
    customer_ids = conn.execute("SELECT id FROM customers").fetchall()
    for row in customer_ids:
        sync_customer_next_follow_up(conn, int(row["id"]))


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with closing(get_connection()) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                company TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                status TEXT NOT NULL,
                segment TEXT NOT NULL,
                last_contact_at TEXT,
                next_follow_up_at TEXT,
                notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                channel TEXT NOT NULL,
                summary TEXT NOT NULL,
                outcome TEXT NOT NULL,
                contact_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(customer_id) REFERENCES customers(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                due_at TEXT NOT NULL,
                priority TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                completed_at TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY(customer_id) REFERENCES customers(id) ON DELETE CASCADE
            );
            """
        )

        task_columns = {row["name"] for row in conn.execute("PRAGMA table_info(tasks)").fetchall()}
        if "completed_at" not in task_columns:
            conn.execute("ALTER TABLE tasks ADD COLUMN completed_at TEXT")

        customer_count = conn.execute("SELECT COUNT(*) AS count FROM customers").fetchone()["count"]
        if customer_count:
            sync_all_next_follow_ups(conn)
            conn.commit()
            return

        customers = [
            (1, "นฤมล แซ่ตั้ง", "Blue Mango Co.", "naruemon@bluemango.example", "081-234-5678", "ลูกค้าประจำ", "Enterprise", "2026-08-20T11:00", None, "สนใจแพ็กเกจรายปีและต้องการรายงานยอดขายรายสัปดาห์", "2026-08-16T17:59:58", "2026-08-21T08:07:48"),
            (2, "กิตติพงศ์ ศรีสุข", "Siam Fresh Market", "kittipong@sfm.example", "089-222-8899", "กำลังติดตาม", "SMB", "2026-08-17T08:30", None, "รอส่งใบเสนอราคาเวอร์ชันล่าสุด", "2026-08-16T17:59:58", "2026-08-21T08:07:48"),
            (3, "อรอุมา วิไลพร", "Aurora Wellness", "orrawan@aurora.example", "086-000-1234", "ลูกค้าใหม่", "Retail", "2026-08-11T17:59:58", None, "นัดเดโมระบบครั้งแรกผ่านวิดีโอคอล", "2026-08-16T17:59:58", "2026-08-21T08:07:48"),
            (4, "เอก รักธรรม", "Supra Energy, Co. Ltd.", "ek@SupraEnergy.com", "095-543-1234", "ลูกค้าใหม่", "Enterprise", "2026-08-16T18:00", None, "จะลองโทรหา", "2026-08-16T19:23:50", "2026-08-21T08:07:48"),
            (8, "ธรรมะ วินัย", "Dhamma Bhuttra", "dham@db.exp", "062-199-1017", "ลูกค้าใหม่", "SMB", "2026-08-17T14:00", None, "โทรหาคุณธรรม", "2026-08-17T14:45:52", "2026-08-21T08:07:48"),
            (9, "วินัย รักสบาย", "Wolfram", "winai@wf", "062-199-1017; 053-445-788", "เสี่ยงหลุด", "Retail", None, None, "", "2026-08-19T17:35:16", "2026-08-21T08:07:48"),
            (11, "ปิยะ วรรณะ", "บริษัท ฝึกฝน จำกัด", "piya@ff", "035-444-111", "ลูกค้าใหม่", "SMB", "2026-08-21T04:45", None, "สนใจเทรนนิ่งภายในบริษัท", "2026-08-21T11:38:35", "2026-08-21T11:58:24"),
        ]
        conn.executemany(
            """
            INSERT INTO customers (
                id, name, company, email, phone, status, segment, last_contact_at,
                next_follow_up_at, notes, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            customers,
        )

        interactions = [
            (1, 1, "โทรศัพท์", "ติดตามการใช้งานแดชบอร์ด", "ลูกค้าต้องการเพิ่มผู้ใช้งาน 2 คน", "2026-08-15T17:59:58", "2026-08-16T17:59:58"),
            (2, 1, "อีเมล", "ส่งรายงานสรุปยอดขาย", "ตอบรับว่าข้อมูลช่วยตัดสินใจได้ดี", "2026-08-12T17:59:58", "2026-08-16T17:59:58"),
            (3, 2, "LINE", "แจ้งอัปเดตราคาแพ็กเกจ", "ขอนัดคุยรอบต่อไปวันนี้ช่วงเย็น", "2026-08-16T07:59:58", "2026-08-16T17:59:58"),
            (4, 3, "วิดีโอคอล", "ประชุมแนะนำระบบครั้งแรก", "ลูกค้าสนใจโมดูลแจ้งเตือน", "2026-08-11T17:59:58", "2026-08-16T17:59:58"),
            (5, 2, "โทรศัพท์", "รับทราบขอบเขตความต้องการโดยสังเขป", "1) รับทราบขอบเขตความต้องการโดยสังเขป\n2) เป็นการคุยที่เลื่อนมาจากเย็น 16 ส.ค.\n3) จะอีเมลขอบเขตความต้องการโดยละเอียดมาให้ภายในสัปดาห์นี้", "2026-08-17T08:30", "2026-08-18T12:01:38"),
            (6, 1, "วิดีโอคอล", "ความต้องการเชิงระบบ (เพิ่มเติม)", "นัดประชุมสอบถามความต้องการเชิงระบบ (เพิ่มเติม)", "2026-08-20T11:00", "2026-08-18T16:36:07"),
            (8, 11, "โทรศัพท์", "โทรถามหัวข้อที่สนใจ (2)", "ก) เรื่องที่สนใจ: การตลาด การขาย เบื้องต้น\nข) ผู้เข้าอบรม: พนง.การตลาด/การขาย\nค) ช่วงเวลา: ปลาย กย. 69 ราว 2 วัน\nง) ต้องการใบเสนอราคา", "2026-08-21T04:45", "2026-08-21T11:58:24"),
        ]
        conn.executemany(
            """
            INSERT INTO interactions (
                id, customer_id, channel, summary, outcome, contact_at, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            interactions,
        )

        tasks = [
            (1, 1, "เตรียมข้อเสนออัปเกรดแพ็กเกจ", "2026-08-17T13:59:58", "สูง", "done", "2026-08-18T09:29:41.417Z", "2026-08-16T17:59:58", "2026-08-18T16:29:41"),
            (2, 2, "โทรติดตามใบเสนอราคา", "2026-08-16T20:59:58", "เร่งด่วน", "done", None, "2026-08-16T17:59:58", "2026-08-18T15:18:56"),
            (3, 3, "ส่งสรุปเดโมและราคาเริ่มต้น", "2026-08-18T17:59:58", "กลาง", "done", "2026-08-18T09:03:11.801Z", "2026-08-16T17:59:58", "2026-08-18T16:03:11"),
            (4, 8, "โทรหา", "2026-08-17T15:30", "สูง", "done", "2026-08-18T09:05:38.766Z", "2026-08-17T14:47:35", "2026-08-18T16:05:38"),
            (5, 9, "ถอนชื่อจากระเบียน", "2026-08-19T17:00", "ต่ำ", "done", "2026-08-19T10:42:55.141Z", "2026-08-19T17:42:00", "2026-08-19T17:42:55"),
            (7, 11, "โทรถามหัวข้อที่สนใจ", "2026-08-21T11:45", "เร่งด่วน", "done", "2026-08-21T04:46:02.386Z", "2026-08-21T11:41:00", "2026-08-21T11:46:02"),
            (8, 11, "โทรถามหัวข้อที่สนใจ (2)", "2026-08-21T11:50", "เร่งด่วน", "done", "2026-08-21T04:48:28.801Z", "2026-08-21T11:47:49", "2026-08-21T11:48:28"),
        ]
        conn.executemany(
            """
            INSERT INTO tasks (
                id, customer_id, title, due_at, priority, status, completed_at, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            tasks,
        )
        conn.commit()


def row_to_dict(row: sqlite3.Row) -> dict:
    return {key: row[key] for key in row.keys()}


def fetch_customer_detail(conn: sqlite3.Connection, customer_id: int) -> dict | None:
    customer = conn.execute(
        """
        SELECT c.*,
               COUNT(DISTINCT i.id) AS interaction_count,
               COUNT(DISTINCT t.id) AS task_count
        FROM customers c
        LEFT JOIN interactions i ON i.customer_id = c.id
        LEFT JOIN tasks t ON t.customer_id = c.id
        WHERE c.id = ?
        GROUP BY c.id
        """,
        (customer_id,),
    ).fetchone()
    if not customer:
        return None

    interactions = conn.execute(
        """
        SELECT id, channel, summary, outcome, contact_at, created_at
        FROM interactions
        WHERE customer_id = ?
        ORDER BY datetime(contact_at) DESC, id DESC
        """,
        (customer_id,),
    ).fetchall()
    tasks = conn.execute(
        """
        SELECT id, title, due_at, priority, status, created_at, updated_at
               , completed_at
        FROM tasks
        WHERE customer_id = ?
        ORDER BY CASE status WHEN 'pending' THEN 0 ELSE 1 END, datetime(due_at) ASC
        """,
        (customer_id,),
    ).fetchall()

    detail = row_to_dict(customer)
    detail["interactions"] = [row_to_dict(item) for item in interactions]
    detail["tasks"] = [row_to_dict(item) for item in tasks]
    return detail


def fetch_dashboard(conn: sqlite3.Connection) -> dict:
    current_time = now_dt()
    current_iso = current_time.isoformat()
    next_day_iso = (current_time + timedelta(days=1)).isoformat()
    last_7_days_iso = (current_time - timedelta(days=7)).isoformat()
    last_24_hours_iso = (current_time - timedelta(days=1)).isoformat()
    stats = conn.execute(
        """
        SELECT
            (SELECT COUNT(*) FROM customers) AS total_customers,
            (SELECT COUNT(*) FROM customers WHERE status = 'ลูกค้าประจำ') AS active_customers,
            (SELECT COUNT(*) FROM customers WHERE status IN ('ลูกค้าใหม่', 'กำลังติดตาม')) AS prospects,
            (SELECT COUNT(*) FROM tasks WHERE status = 'pending' AND datetime(due_at) < datetime(?)) AS overdue_tasks,
            (SELECT COUNT(*) FROM customers WHERE datetime(next_follow_up_at) <= datetime(?)) AS follow_up_soon,
            (SELECT COUNT(*) FROM customers WHERE datetime(last_contact_at) >= datetime(?)) AS recently_contacted
        """,
        (current_iso, next_day_iso, last_7_days_iso),
    ).fetchone()

    task_summary = conn.execute(
        """
        SELECT
            SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) AS pending_tasks,
            SUM(CASE WHEN status = 'done' THEN 1 ELSE 0 END) AS completed_tasks,
            SUM(CASE WHEN status = 'pending' AND datetime(due_at) < datetime(?) THEN 1 ELSE 0 END) AS overdue_tasks
        FROM tasks
        """,
        (current_iso,),
    ).fetchone()

    interaction_summary = conn.execute(
        """
        SELECT
            COUNT(*) AS total_interactions,
            SUM(CASE WHEN datetime(contact_at) >= datetime(?) THEN 1 ELSE 0 END) AS last_7_days,
            SUM(CASE WHEN datetime(contact_at) >= datetime(?) THEN 1 ELSE 0 END) AS last_24_hours
        FROM interactions
        """,
        (last_7_days_iso, last_24_hours_iso),
    ).fetchone()

    recent_interactions = conn.execute(
        """
        SELECT i.id, i.channel, i.summary, i.outcome, i.contact_at, c.name AS customer_name, c.company
        FROM interactions i
        JOIN customers c ON c.id = i.customer_id
        ORDER BY datetime(i.contact_at) DESC
        LIMIT 6
        """
    ).fetchall()

    alerts = conn.execute(
        """
        SELECT t.id, t.title, t.due_at, t.priority, t.status,
               c.id AS customer_id, c.name AS customer_name, c.company
        FROM tasks t
        JOIN customers c ON c.id = t.customer_id
        WHERE t.status = 'pending'
        ORDER BY datetime(t.due_at) ASC
        LIMIT 8
        """
    ).fetchall()

    upcoming_reminders = conn.execute(
        """
        SELECT t.id, t.title, t.due_at, t.priority, t.status,
               c.id AS customer_id, c.name AS customer_name, c.company,
               CASE
                   WHEN datetime(t.due_at) < datetime(?) THEN 'overdue'
                   WHEN datetime(t.due_at) <= datetime(?) THEN 'soon'
                   ELSE 'scheduled'
               END AS urgency
        FROM tasks t
        JOIN customers c ON c.id = t.customer_id
        WHERE t.status = 'pending'
        ORDER BY
            CASE
                WHEN datetime(t.due_at) < datetime(?) THEN 0
                WHEN datetime(t.due_at) <= datetime(?) THEN 1
                ELSE 2
            END,
            datetime(t.due_at) ASC
        LIMIT 6
        """,
        (current_iso, next_day_iso, current_iso, next_day_iso),
    ).fetchall()

    segments = conn.execute(
        """
        SELECT segment, COUNT(*) AS total
        FROM customers
        GROUP BY segment
        ORDER BY total DESC, segment ASC
        """
    ).fetchall()

    status_breakdown = conn.execute(
        """
        SELECT status, COUNT(*) AS total
        FROM customers
        GROUP BY status
        ORDER BY total DESC, status ASC
        """
    ).fetchall()

    return {
        "stats": row_to_dict(stats),
        "taskSummary": row_to_dict(task_summary),
        "interactionSummary": row_to_dict(interaction_summary),
        "recentInteractions": [row_to_dict(item) for item in recent_interactions],
        "alerts": [row_to_dict(item) for item in alerts],
        "upcomingReminders": [row_to_dict(item) for item in upcoming_reminders],
        "segments": [row_to_dict(item) for item in segments],
        "statusBreakdown": [row_to_dict(item) for item in status_breakdown],
        "serverTime": now_iso(),
    }


def fetch_contact_log(conn: sqlite3.Connection, interaction_type: str = "all") -> dict:
    channel_groups = {
        "calls": ["โทรศัพท์"],
        "emails": ["อีเมล"],
        "meetings": ["ประชุม", "วิดีโอคอล"],
        "notes": ["LINE", "อื่น ๆ", "บันทึก"],
    }

    params: list[str] = []
    where_clause = ""
    if interaction_type in channel_groups:
        placeholders = ", ".join("?" for _ in channel_groups[interaction_type])
        where_clause = f"WHERE i.channel IN ({placeholders})"
        params.extend(channel_groups[interaction_type])

    interactions = conn.execute(
        f"""
        SELECT
            i.id,
            i.channel,
            i.summary,
            i.outcome,
            i.contact_at,
            c.id AS customer_id,
            c.name AS customer_name,
            c.company
        FROM interactions i
        JOIN customers c ON c.id = i.customer_id
        {where_clause}
        ORDER BY datetime(i.contact_at) DESC, i.id DESC
        """,
        params,
    ).fetchall()

    return {
        "type": interaction_type,
        "items": [row_to_dict(item) for item in interactions],
        "serverTime": now_iso(),
    }


def fetch_reminders(conn: sqlite3.Connection) -> dict:
    current_iso = now_iso()
    reminders = conn.execute(
        """
        SELECT
            t.id,
            t.title,
            t.due_at,
            t.priority,
            t.status,
            t.completed_at,
            t.created_at,
            t.updated_at,
            c.id AS customer_id,
            c.name AS customer_name,
            c.company
        FROM tasks t
        JOIN customers c ON c.id = t.customer_id
        ORDER BY
            CASE
                WHEN t.status = 'done' THEN 2
                WHEN datetime(t.due_at) < datetime(?) THEN 0
                ELSE 1
            END,
            datetime(COALESCE(t.completed_at, t.due_at)) ASC,
            t.id DESC
        """,
        (current_iso,),
    ).fetchall()
    return {
        "items": [row_to_dict(item) for item in reminders],
        "serverTime": now_iso(),
    }


class CRMServer(ThreadingHTTPServer):
    allow_reuse_address = True

    def server_bind(self) -> None:
        self.socket.bind(self.server_address)
        host, port = self.socket.getsockname()[:2]
        self.server_name = str(host)
        self.server_port = int(port)


class CRMHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            self.handle_api_get(parsed)
            return
        if parsed.path == "/":
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        self.handle_api_write("POST", parsed)

    def do_PUT(self) -> None:
        parsed = urlparse(self.path)
        self.handle_api_write("PUT", parsed)

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        self.handle_api_write("DELETE", parsed)

    def handle_api_get(self, parsed) -> None:
        path_parts = [part for part in parsed.path.split("/") if part]
        query = parse_qs(parsed.query)
        with closing(get_connection()) as conn:
            if path_parts == ["api", "dashboard"]:
                self.send_json(fetch_dashboard(conn))
                return

            if path_parts == ["api", "interactions"]:
                interaction_type = query.get("type", ["all"])[0].strip().lower() or "all"
                self.send_json(fetch_contact_log(conn, interaction_type))
                return

            if path_parts == ["api", "reminders"]:
                self.send_json(fetch_reminders(conn))
                return

            if path_parts == ["api", "customers"]:
                search_text = query.get("search", [""])[0].strip().lower()
                rows = conn.execute(
                    """
                    SELECT id, name, company, email, phone, status, segment,
                           last_contact_at, next_follow_up_at, notes, created_at, updated_at
                    FROM customers
                    ORDER BY datetime(COALESCE(next_follow_up_at, created_at)) ASC, id DESC
                    """
                ).fetchall()
                data = [row_to_dict(row) for row in rows]
                if search_text:
                    data = [
                        item
                        for item in data
                        if search_text in item["name"].lower()
                        or search_text in item["company"].lower()
                        or search_text in item["email"].lower()
                        or search_text in item["phone"].lower()
                    ]
                self.send_json(data)
                return

            if len(path_parts) == 3 and path_parts[:2] == ["api", "customers"]:
                customer = fetch_customer_detail(conn, int(path_parts[2]))
                if not customer:
                    self.send_json({"error": "Customer not found"}, status=HTTPStatus.NOT_FOUND)
                    return
                self.send_json(customer)
                return

        self.send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def handle_api_write(self, method: str, parsed) -> None:
        path_parts = [part for part in parsed.path.split("/") if part]
        if not path_parts or path_parts[0] != "api":
            self.send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
            return

        payload = self.read_json_body()
        if payload is None:
            return

        try:
            with closing(get_connection()) as conn:
                if method == "POST" and path_parts == ["api", "customers"]:
                    customer_id = self.create_customer(conn, payload)
                    conn.commit()
                    self.send_json(fetch_customer_detail(conn, customer_id), status=HTTPStatus.CREATED)
                    return

                if method == "PUT" and len(path_parts) == 3 and path_parts[:2] == ["api", "customers"]:
                    customer_id = int(path_parts[2])
                    if not self.update_customer(conn, customer_id, payload):
                        self.send_json({"error": "Customer not found"}, status=HTTPStatus.NOT_FOUND)
                        return
                    conn.commit()
                    self.send_json(fetch_customer_detail(conn, customer_id))
                    return

                if method == "DELETE" and len(path_parts) == 3 and path_parts[:2] == ["api", "customers"]:
                    deleted = conn.execute("DELETE FROM customers WHERE id = ?", (int(path_parts[2]),)).rowcount
                    conn.commit()
                    if not deleted:
                        self.send_json({"error": "Customer not found"}, status=HTTPStatus.NOT_FOUND)
                        return
                    self.send_json({"success": True})
                    return

                if method == "POST" and len(path_parts) == 4 and path_parts[:2] == ["api", "customers"] and path_parts[3] == "interactions":
                    customer_id = int(path_parts[2])
                    if not self.customer_exists(conn, customer_id):
                        self.send_json({"error": "Customer not found"}, status=HTTPStatus.NOT_FOUND)
                        return
                    self.create_interaction(conn, customer_id, payload)
                    conn.commit()
                    self.send_json(fetch_customer_detail(conn, customer_id), status=HTTPStatus.CREATED)
                    return

                if method == "POST" and len(path_parts) == 4 and path_parts[:2] == ["api", "customers"] and path_parts[3] == "tasks":
                    customer_id = int(path_parts[2])
                    if not self.customer_exists(conn, customer_id):
                        self.send_json({"error": "Customer not found"}, status=HTTPStatus.NOT_FOUND)
                        return
                    self.create_task(conn, customer_id, payload)
                    conn.commit()
                    self.send_json(fetch_customer_detail(conn, customer_id), status=HTTPStatus.CREATED)
                    return

                if method == "PUT" and len(path_parts) == 3 and path_parts[:2] == ["api", "tasks"]:
                    task_id = int(path_parts[2])
                    updated_customer_id = self.update_task_status(conn, task_id, payload)
                    if not updated_customer_id:
                        self.send_json({"error": "Task not found"}, status=HTTPStatus.NOT_FOUND)
                        return
                    conn.commit()
                    self.send_json(fetch_customer_detail(conn, updated_customer_id))
                    return
        except ValueError as error:
            self.send_json({"error": str(error)}, status=HTTPStatus.BAD_REQUEST)
            return

        self.send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def create_customer(self, conn: sqlite3.Connection, payload: dict) -> int:
        required = ["name", "company", "email", "phone", "status", "segment"]
        if not all(payload.get(field) for field in required):
            raise ValueError("Missing required customer fields")

        created_at = now_iso()
        cursor = conn.execute(
            """
            INSERT INTO customers (
                name, company, email, phone, status, segment,
                last_contact_at, next_follow_up_at, notes, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["name"].strip(),
                payload["company"].strip(),
                payload["email"].strip(),
                payload["phone"].strip(),
                payload["status"].strip(),
                payload["segment"].strip(),
                payload.get("last_contact_at") or None,
                None,
                payload.get("notes", "").strip(),
                created_at,
                created_at,
            ),
        )
        return int(cursor.lastrowid)

    def update_customer(self, conn: sqlite3.Connection, customer_id: int, payload: dict) -> bool:
        if not self.customer_exists(conn, customer_id):
            return False
        required = ["name", "company", "email", "phone", "status", "segment"]
        if not all((payload.get(field) or "").strip() for field in required):
            raise ValueError("Missing required customer fields")
        conn.execute(
            """
            UPDATE customers
            SET name = ?, company = ?, email = ?, phone = ?, status = ?, segment = ?,
                last_contact_at = ?, notes = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                payload.get("name", "").strip(),
                payload.get("company", "").strip(),
                payload.get("email", "").strip(),
                payload.get("phone", "").strip(),
                payload.get("status", "").strip(),
                payload.get("segment", "").strip(),
                payload.get("last_contact_at") or None,
                payload.get("notes", "").strip(),
                now_iso(),
                customer_id,
            ),
        )
        sync_customer_next_follow_up(conn, customer_id)
        return True

    def create_interaction(self, conn: sqlite3.Connection, customer_id: int, payload: dict) -> None:
        contact_at = payload.get("contact_at") or now_iso()
        if not (payload.get("summary", "").strip() and payload.get("outcome", "").strip()):
            raise ValueError("Missing required interaction fields")
        conn.execute(
            """
            INSERT INTO interactions (
                customer_id, channel, summary, outcome, contact_at, created_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                customer_id,
                payload.get("channel", "อื่น ๆ").strip() or "อื่น ๆ",
                payload.get("summary", "").strip(),
                payload.get("outcome", "").strip(),
                contact_at,
                now_iso(),
            ),
        )
        conn.execute(
            """
            UPDATE customers
            SET last_contact_at = ?, updated_at = ?
            WHERE id = ?
            """,
            (contact_at, now_iso(), customer_id),
        )

    def create_task(self, conn: sqlite3.Connection, customer_id: int, payload: dict) -> None:
        if not (payload.get("title", "").strip() and payload.get("due_at")):
            raise ValueError("Missing required task fields")
        conn.execute(
            """
            INSERT INTO tasks (
                customer_id, title, due_at, priority, status, completed_at, created_at, updated_at
            ) VALUES (?, ?, ?, ?, 'pending', NULL, ?, ?)
            """,
            (
                customer_id,
                payload.get("title", "").strip(),
                payload.get("due_at"),
                payload.get("priority", "กลาง").strip() or "กลาง",
                now_iso(),
                now_iso(),
            ),
        )
        sync_customer_next_follow_up(conn, customer_id)

    def update_task_status(self, conn: sqlite3.Connection, task_id: int, payload: dict) -> int | None:
        task = conn.execute("SELECT customer_id FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if not task:
            return None
        status = payload.get("status", "done")
        completed_at = payload.get("completed_at")
        if status == "done":
            completed_at = completed_at or now_iso()
        else:
            completed_at = None
        conn.execute(
            "UPDATE tasks SET status = ?, completed_at = ?, updated_at = ? WHERE id = ?",
            (status, completed_at, now_iso(), task_id),
        )
        customer_id = int(task["customer_id"])
        sync_customer_next_follow_up(conn, customer_id)
        return customer_id

    def customer_exists(self, conn: sqlite3.Connection, customer_id: int) -> bool:
        row = conn.execute("SELECT 1 FROM customers WHERE id = ?", (customer_id,)).fetchone()
        return row is not None

    def read_json_body(self) -> dict | None:
        try:
            content_length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(content_length or 0)
            return json.loads(raw.decode("utf-8") or "{}")
        except (ValueError, json.JSONDecodeError):
            self.send_json({"error": "Invalid JSON body"}, status=HTTPStatus.BAD_REQUEST)
            return None

    def send_json(self, payload: dict | list, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:
        return


def main() -> None:
    init_db()
    server = None
    chosen_port = PORT
    for offset in range(20):
        candidate_port = PORT + offset
        try:
            server = CRMServer((HOST, candidate_port), CRMHandler)
            chosen_port = candidate_port
            break
        except OSError as error:
            if error.errno != 48:
                raise

    if server is None:
        raise OSError(f"Could not find an available port between {PORT} and {PORT + 19}")

    print(f"CRM server is running at http://{HOST}:{chosen_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
