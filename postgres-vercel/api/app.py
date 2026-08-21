from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

import psycopg
from flask import Flask, abort, jsonify, request, send_from_directory
from psycopg.rows import dict_row


BASE_DIR = Path(__file__).resolve().parent.parent
PUBLIC_DIR = Path(__file__).resolve().parent / "public"
DATABASE_URL = os.environ.get("DATABASE_URL")
APP = Flask(__name__, static_folder=None)

SEED_CUSTOMERS = [
    {
        "id": 1,
        "name": "นฤมล แซ่ตั้ง",
        "company": "Blue Mango Co.",
        "email": "naruemon@bluemango.example",
        "phone": "081-234-5678",
        "status": "ลูกค้าประจำ",
        "segment": "Enterprise",
        "last_contact_at": "2026-08-20T11:00",
        "next_follow_up_at": None,
        "notes": "สนใจแพ็กเกจรายปีและต้องการรายงานยอดขายรายสัปดาห์",
        "created_at": "2026-08-16T17:59:58",
        "updated_at": "2026-08-21T08:07:48",
    },
    {
        "id": 2,
        "name": "กิตติพงศ์ ศรีสุข",
        "company": "Siam Fresh Market",
        "email": "kittipong@sfm.example",
        "phone": "089-222-8899",
        "status": "กำลังติดตาม",
        "segment": "SMB",
        "last_contact_at": "2026-08-17T08:30",
        "next_follow_up_at": None,
        "notes": "รอส่งใบเสนอราคาเวอร์ชันล่าสุด",
        "created_at": "2026-08-16T17:59:58",
        "updated_at": "2026-08-21T08:07:48",
    },
    {
        "id": 3,
        "name": "อรอุมา วิไลพร",
        "company": "Aurora Wellness",
        "email": "orrawan@aurora.example",
        "phone": "086-000-1234",
        "status": "ลูกค้าใหม่",
        "segment": "Retail",
        "last_contact_at": "2026-08-11T17:59:58",
        "next_follow_up_at": None,
        "notes": "นัดเดโมระบบครั้งแรกผ่านวิดีโอคอล",
        "created_at": "2026-08-16T17:59:58",
        "updated_at": "2026-08-21T08:07:48",
    },
    {
        "id": 4,
        "name": "เอก รักธรรม",
        "company": "Supra Energy, Co. Ltd.",
        "email": "ek@SupraEnergy.com",
        "phone": "095-543-1234",
        "status": "ลูกค้าใหม่",
        "segment": "Enterprise",
        "last_contact_at": "2026-08-16T18:00",
        "next_follow_up_at": None,
        "notes": "จะลองโทรหา",
        "created_at": "2026-08-16T19:23:50",
        "updated_at": "2026-08-21T08:07:48",
    },
    {
        "id": 8,
        "name": "ธรรมะ วินัย",
        "company": "Dhamma Bhuttra",
        "email": "dham@db.exp",
        "phone": "062-199-1017",
        "status": "ลูกค้าใหม่",
        "segment": "SMB",
        "last_contact_at": "2026-08-17T14:00",
        "next_follow_up_at": None,
        "notes": "โทรหาคุณธรรม",
        "created_at": "2026-08-17T14:45:52",
        "updated_at": "2026-08-21T08:07:48",
    },
    {
        "id": 9,
        "name": "วินัย รักสบาย",
        "company": "Wolfram",
        "email": "winai@wf",
        "phone": "062-199-1017; 053-445-788",
        "status": "เสี่ยงหลุด",
        "segment": "Retail",
        "last_contact_at": None,
        "next_follow_up_at": None,
        "notes": "",
        "created_at": "2026-08-19T17:35:16",
        "updated_at": "2026-08-21T08:07:48",
    },
    {
        "id": 11,
        "name": "ปิยะ วรรณะ",
        "company": "บริษัท ฝึกฝน จำกัด",
        "email": "piya@ff",
        "phone": "035-444-111",
        "status": "ลูกค้าใหม่",
        "segment": "SMB",
        "last_contact_at": "2026-08-21T04:45",
        "next_follow_up_at": None,
        "notes": "สนใจเทรนนิ่งภายในบริษัท",
        "created_at": "2026-08-21T11:38:35",
        "updated_at": "2026-08-21T11:58:24",
    },
]

SEED_INTERACTIONS = [
    (1, 1, "โทรศัพท์", "ติดตามการใช้งานแดชบอร์ด", "ลูกค้าต้องการเพิ่มผู้ใช้งาน 2 คน", "2026-08-15T17:59:58", "2026-08-16T17:59:58"),
    (2, 1, "อีเมล", "ส่งรายงานสรุปยอดขาย", "ตอบรับว่าข้อมูลช่วยตัดสินใจได้ดี", "2026-08-12T17:59:58", "2026-08-16T17:59:58"),
    (3, 2, "LINE", "แจ้งอัปเดตราคาแพ็กเกจ", "ขอนัดคุยรอบต่อไปวันนี้ช่วงเย็น", "2026-08-16T07:59:58", "2026-08-16T17:59:58"),
    (4, 3, "วิดีโอคอล", "ประชุมแนะนำระบบครั้งแรก", "ลูกค้าสนใจโมดูลแจ้งเตือน", "2026-08-11T17:59:58", "2026-08-16T17:59:58"),
    (
        5,
        2,
        "โทรศัพท์",
        "รับทราบขอบเขตความต้องการโดยสังเขป",
        "1) รับทราบขอบเขตความต้องการโดยสังเขป\n2) เป็นการคุยที่เลื่อนมาจากเย็น 16 ส.ค.\n3) จะอีเมลขอบเขตความต้องการโดยละเอียดมาให้ภายในสัปดาห์นี้",
        "2026-08-17T08:30",
        "2026-08-18T12:01:38",
    ),
    (6, 1, "วิดีโอคอล", "ความต้องการเชิงระบบ (เพิ่มเติม)", "นัดประชุมสอบถามความต้องการเชิงระบบ (เพิ่มเติม)", "2026-08-20T11:00", "2026-08-18T16:36:07"),
    (
        8,
        11,
        "โทรศัพท์",
        "โทรถามหัวข้อที่สนใจ (2)",
        "ก) เรื่องที่สนใจ: การตลาด การขาย เบื้องต้น\nข) ผู้เข้าอบรม: พนง.การตลาด/การขาย\nค) ช่วงเวลา: ปลาย กย. 69 ราว 2 วัน\nง) ต้องการใบเสนอราคา",
        "2026-08-21T04:45",
        "2026-08-21T11:58:24",
    ),
]

SEED_TASKS = [
    (1, 1, "เตรียมข้อเสนออัปเกรดแพ็กเกจ", "2026-08-17T13:59:58", "สูง", "done", "2026-08-18T09:29:41.417Z", "2026-08-16T17:59:58", "2026-08-18T16:29:41"),
    (2, 2, "โทรติดตามใบเสนอราคา", "2026-08-16T20:59:58", "เร่งด่วน", "done", None, "2026-08-16T17:59:58", "2026-08-18T15:18:56"),
    (3, 3, "ส่งสรุปเดโมและราคาเริ่มต้น", "2026-08-18T17:59:58", "กลาง", "done", "2026-08-18T09:03:11.801Z", "2026-08-16T17:59:58", "2026-08-18T16:03:11"),
    (4, 8, "โทรหา", "2026-08-17T15:30", "สูง", "done", "2026-08-18T09:05:38.766Z", "2026-08-17T14:47:35", "2026-08-18T16:05:38"),
    (5, 9, "ถอนชื่อจากระเบียน", "2026-08-19T17:00", "ต่ำ", "done", "2026-08-19T10:42:55.141Z", "2026-08-19T17:42:00", "2026-08-19T17:42:55"),
    (7, 11, "โทรถามหัวข้อที่สนใจ", "2026-08-21T11:45", "เร่งด่วน", "done", "2026-08-21T04:46:02.386Z", "2026-08-21T11:41:00", "2026-08-21T11:46:02"),
    (8, 11, "โทรถามหัวข้อที่สนใจ (2)", "2026-08-21T11:50", "เร่งด่วน", "done", "2026-08-21T04:48:28.801Z", "2026-08-21T11:47:49", "2026-08-21T11:48:28"),
]


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def get_connection() -> psycopg.Connection:
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not set")
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def sync_customer_next_follow_up(conn: psycopg.Connection, customer_id: int) -> None:
    row = conn.execute(
        """
        SELECT due_at
        FROM tasks
        WHERE customer_id = %s AND status = 'pending'
        ORDER BY due_at::timestamp ASC, id ASC
        LIMIT 1
        """,
        (customer_id,),
    ).fetchone()
    conn.execute(
        """
        UPDATE customers
        SET next_follow_up_at = %s, updated_at = %s
        WHERE id = %s
        """,
        (row["due_at"] if row else None, now_iso(), customer_id),
    )


def sync_all_next_follow_ups(conn: psycopg.Connection) -> None:
    for row in conn.execute("SELECT id FROM customers").fetchall():
        sync_customer_next_follow_up(conn, int(row["id"]))


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY,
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
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
                channel TEXT NOT NULL,
                summary TEXT NOT NULL,
                outcome TEXT NOT NULL,
                contact_at TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
                title TEXT NOT NULL,
                due_at TEXT NOT NULL,
                priority TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                completed_at TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )

        customer_count = conn.execute("SELECT COUNT(*) AS count FROM customers").fetchone()["count"]
        if customer_count:
            sync_all_next_follow_ups(conn)
            return

        for customer in SEED_CUSTOMERS:
            conn.execute(
                """
                INSERT INTO customers (
                    id, name, company, email, phone, status, segment,
                    last_contact_at, next_follow_up_at, notes, created_at, updated_at
                ) VALUES (
                    %(id)s, %(name)s, %(company)s, %(email)s, %(phone)s, %(status)s, %(segment)s,
                    %(last_contact_at)s, %(next_follow_up_at)s, %(notes)s, %(created_at)s, %(updated_at)s
                )
                """,
                customer,
            )

        for row in SEED_INTERACTIONS:
            conn.execute(
                """
                INSERT INTO interactions (
                    id, customer_id, channel, summary, outcome, contact_at, created_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                row,
            )

        for row in SEED_TASKS:
            conn.execute(
                """
                INSERT INTO tasks (
                    id, customer_id, title, due_at, priority, status, completed_at, created_at, updated_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                row,
            )

        sync_all_next_follow_ups(conn)


def fetch_customer_detail(conn: psycopg.Connection, customer_id: int) -> dict | None:
    customer = conn.execute(
        """
        SELECT c.*,
               COUNT(DISTINCT i.id) AS interaction_count,
               COUNT(DISTINCT t.id) AS task_count
        FROM customers c
        LEFT JOIN interactions i ON i.customer_id = c.id
        LEFT JOIN tasks t ON t.customer_id = c.id
        WHERE c.id = %s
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
        WHERE customer_id = %s
        ORDER BY contact_at::timestamp DESC, id DESC
        """,
        (customer_id,),
    ).fetchall()
    tasks = conn.execute(
        """
        SELECT id, title, due_at, priority, status, created_at, updated_at, completed_at
        FROM tasks
        WHERE customer_id = %s
        ORDER BY CASE status WHEN 'pending' THEN 0 ELSE 1 END, due_at::timestamp ASC
        """,
        (customer_id,),
    ).fetchall()

    detail = dict(customer)
    detail["interactions"] = [dict(item) for item in interactions]
    detail["tasks"] = [dict(item) for item in tasks]
    return detail


def fetch_dashboard(conn: psycopg.Connection) -> dict:
    current_iso = now_iso()
    stats = conn.execute(
        """
        SELECT
            (SELECT COUNT(*) FROM customers) AS total_customers,
            (SELECT COUNT(*) FROM customers WHERE status = 'ลูกค้าประจำ') AS active_customers,
            (SELECT COUNT(*) FROM customers WHERE status IN ('ลูกค้าใหม่', 'กำลังติดตาม')) AS prospects,
            (SELECT COUNT(*) FROM tasks WHERE status = 'pending' AND due_at::timestamp < %s::timestamp) AS overdue_tasks,
            (SELECT COUNT(*) FROM customers WHERE next_follow_up_at IS NOT NULL AND next_follow_up_at::timestamp <= (%s::timestamp + interval '1 day')) AS follow_up_soon,
            (SELECT COUNT(*) FROM customers WHERE last_contact_at IS NOT NULL AND last_contact_at::timestamp >= (%s::timestamp - interval '7 day')) AS recently_contacted
        """,
        (current_iso, current_iso, current_iso),
    ).fetchone()

    task_summary = conn.execute(
        """
        SELECT
            SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) AS pending_tasks,
            SUM(CASE WHEN status = 'done' THEN 1 ELSE 0 END) AS completed_tasks,
            SUM(CASE WHEN status = 'pending' AND due_at::timestamp < %s::timestamp THEN 1 ELSE 0 END) AS overdue_tasks
        FROM tasks
        """,
        (current_iso,),
    ).fetchone()

    interaction_summary = conn.execute(
        """
        SELECT
            COUNT(*) AS total_interactions,
            SUM(CASE WHEN contact_at::timestamp >= (%s::timestamp - interval '7 day') THEN 1 ELSE 0 END) AS last_7_days,
            SUM(CASE WHEN contact_at::timestamp >= (%s::timestamp - interval '1 day') THEN 1 ELSE 0 END) AS last_24_hours
        FROM interactions
        """,
        (current_iso, current_iso),
    ).fetchone()

    recent_interactions = conn.execute(
        """
        SELECT i.id, i.channel, i.summary, i.outcome, i.contact_at, c.name AS customer_name, c.company
        FROM interactions i
        JOIN customers c ON c.id = i.customer_id
        ORDER BY i.contact_at::timestamp DESC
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
        ORDER BY t.due_at::timestamp ASC
        LIMIT 8
        """
    ).fetchall()

    upcoming_reminders = conn.execute(
        """
        SELECT t.id, t.title, t.due_at, t.priority, t.status,
               c.id AS customer_id, c.name AS customer_name, c.company,
               CASE
                   WHEN t.due_at::timestamp < %s::timestamp THEN 'overdue'
                   WHEN t.due_at::timestamp <= (%s::timestamp + interval '1 day') THEN 'soon'
                   ELSE 'scheduled'
               END AS urgency
        FROM tasks t
        JOIN customers c ON c.id = t.customer_id
        WHERE t.status = 'pending'
        ORDER BY
            CASE
                WHEN t.due_at::timestamp < %s::timestamp THEN 0
                WHEN t.due_at::timestamp <= (%s::timestamp + interval '1 day') THEN 1
                ELSE 2
            END,
            t.due_at::timestamp ASC
        LIMIT 6
        """,
        (current_iso, current_iso, current_iso, current_iso),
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
        "stats": dict(stats),
        "taskSummary": dict(task_summary),
        "interactionSummary": dict(interaction_summary),
        "recentInteractions": [dict(item) for item in recent_interactions],
        "alerts": [dict(item) for item in alerts],
        "upcomingReminders": [dict(item) for item in upcoming_reminders],
        "segments": [dict(item) for item in segments],
        "statusBreakdown": [dict(item) for item in status_breakdown],
        "serverTime": current_iso,
    }


def fetch_contact_log(conn: psycopg.Connection, interaction_type: str = "all") -> dict:
    channel_groups = {
        "calls": ["โทรศัพท์"],
        "emails": ["อีเมล"],
        "meetings": ["ประชุม", "วิดีโอคอล"],
        "notes": ["LINE", "อื่น ๆ", "บันทึก"],
    }
    params: list[str] = []
    where_clause = ""
    if interaction_type in channel_groups:
        params = channel_groups[interaction_type]
        where_clause = "WHERE i.channel = ANY(%s)"

    interactions = conn.execute(
        f"""
        SELECT i.id, i.channel, i.summary, i.outcome, i.contact_at,
               c.id AS customer_id, c.name AS customer_name, c.company
        FROM interactions i
        JOIN customers c ON c.id = i.customer_id
        {where_clause}
        ORDER BY i.contact_at::timestamp DESC, i.id DESC
        """,
        (params,) if params else (),
    ).fetchall()

    return {
        "type": interaction_type,
        "items": [dict(item) for item in interactions],
        "serverTime": now_iso(),
    }


def fetch_reminders(conn: psycopg.Connection) -> dict:
    current_iso = now_iso()
    reminders = conn.execute(
        """
        SELECT t.id, t.title, t.due_at, t.priority, t.status, t.completed_at,
               t.created_at, t.updated_at, c.id AS customer_id, c.name AS customer_name, c.company
        FROM tasks t
        JOIN customers c ON c.id = t.customer_id
        ORDER BY
            CASE
                WHEN t.status = 'done' THEN 2
                WHEN t.due_at::timestamp < %s::timestamp THEN 0
                ELSE 1
            END,
            COALESCE(t.completed_at, t.due_at) DESC,
            t.id DESC
        """,
        (current_iso,),
    ).fetchall()
    return {"items": [dict(item) for item in reminders], "serverTime": current_iso}


def customer_exists(conn: psycopg.Connection, customer_id: int) -> bool:
    return conn.execute("SELECT 1 FROM customers WHERE id = %s", (customer_id,)).fetchone() is not None


def create_customer(conn: psycopg.Connection, payload: dict) -> int:
    required = ["name", "company", "email", "phone", "status", "segment"]
    if not all((payload.get(field) or "").strip() for field in required):
        raise ValueError("Missing required customer fields")
    created_at = now_iso()
    customer_id = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 AS id FROM customers").fetchone()["id"]
    conn.execute(
        """
        INSERT INTO customers (
            id, name, company, email, phone, status, segment,
            last_contact_at, next_follow_up_at, notes, created_at, updated_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NULL, %s, %s, %s)
        """,
        (
            customer_id,
            payload["name"].strip(),
            payload["company"].strip(),
            payload["email"].strip(),
            payload["phone"].strip(),
            payload["status"].strip(),
            payload["segment"].strip(),
            payload.get("last_contact_at") or None,
            payload.get("notes", "").strip(),
            created_at,
            created_at,
        ),
    )
    return int(customer_id)


def update_customer(conn: psycopg.Connection, customer_id: int, payload: dict) -> bool:
    if not customer_exists(conn, customer_id):
        return False
    required = ["name", "company", "email", "phone", "status", "segment"]
    if not all((payload.get(field) or "").strip() for field in required):
        raise ValueError("Missing required customer fields")
    conn.execute(
        """
        UPDATE customers
        SET name = %s, company = %s, email = %s, phone = %s, status = %s,
            segment = %s, last_contact_at = %s, notes = %s, updated_at = %s
        WHERE id = %s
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


def create_interaction(conn: psycopg.Connection, customer_id: int, payload: dict) -> None:
    contact_at = payload.get("contact_at") or now_iso()
    if not (payload.get("summary", "").strip() and payload.get("outcome", "").strip()):
        raise ValueError("Missing required interaction fields")
    interaction_id = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 AS id FROM interactions").fetchone()["id"]
    conn.execute(
        """
        INSERT INTO interactions (
            id, customer_id, channel, summary, outcome, contact_at, created_at
        ) VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            interaction_id,
            customer_id,
            payload.get("channel", "อื่น ๆ").strip() or "อื่น ๆ",
            payload.get("summary", "").strip(),
            payload.get("outcome", "").strip(),
            contact_at,
            now_iso(),
        ),
    )
    conn.execute(
        "UPDATE customers SET last_contact_at = %s, updated_at = %s WHERE id = %s",
        (contact_at, now_iso(), customer_id),
    )


def create_task(conn: psycopg.Connection, customer_id: int, payload: dict) -> None:
    if not (payload.get("title", "").strip() and payload.get("due_at")):
        raise ValueError("Missing required task fields")
    task_id = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 AS id FROM tasks").fetchone()["id"]
    conn.execute(
        """
        INSERT INTO tasks (
            id, customer_id, title, due_at, priority, status, completed_at, created_at, updated_at
        ) VALUES (%s, %s, %s, %s, %s, 'pending', NULL, %s, %s)
        """,
        (
            task_id,
            customer_id,
            payload.get("title", "").strip(),
            payload.get("due_at"),
            payload.get("priority", "กลาง").strip() or "กลาง",
            now_iso(),
            now_iso(),
        ),
    )
    sync_customer_next_follow_up(conn, customer_id)


def update_task_status(conn: psycopg.Connection, task_id: int, payload: dict) -> int | None:
    task = conn.execute("SELECT customer_id FROM tasks WHERE id = %s", (task_id,)).fetchone()
    if not task:
        return None
    status = payload.get("status", "done")
    completed_at = payload.get("completed_at") if status == "done" else None
    if status == "done" and not completed_at:
        completed_at = now_iso()
    conn.execute(
        "UPDATE tasks SET status = %s, completed_at = %s, updated_at = %s WHERE id = %s",
        (status, completed_at, now_iso(), task_id),
    )
    customer_id = int(task["customer_id"])
    sync_customer_next_follow_up(conn, customer_id)
    return customer_id


@APP.before_request
def ensure_database() -> None:
    init_db()


@APP.get("/api/dashboard")
def api_dashboard():
    with get_connection() as conn:
        return jsonify(fetch_dashboard(conn))


@APP.get("/api/interactions")
def api_interactions():
    interaction_type = (request.args.get("type") or "all").strip().lower() or "all"
    with get_connection() as conn:
        return jsonify(fetch_contact_log(conn, interaction_type))


@APP.get("/api/reminders")
def api_reminders():
    with get_connection() as conn:
        return jsonify(fetch_reminders(conn))


@APP.get("/api/customers")
def api_customers():
    search_text = (request.args.get("search") or "").strip().lower()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, name, company, email, phone, status, segment,
                   last_contact_at, next_follow_up_at, notes, created_at, updated_at
            FROM customers
            ORDER BY COALESCE(next_follow_up_at, created_at) ASC, id DESC
            """
        ).fetchall()
    data = [dict(row) for row in rows]
    if search_text:
        data = [
            item
            for item in data
            if search_text in (item["name"] or "").lower()
            or search_text in (item["company"] or "").lower()
            or search_text in (item["email"] or "").lower()
            or search_text in (item["phone"] or "").lower()
        ]
    return jsonify(data)


@APP.get("/api/customers/<int:customer_id>")
def api_customer_detail(customer_id: int):
    with get_connection() as conn:
        customer = fetch_customer_detail(conn, customer_id)
    if not customer:
        return jsonify({"error": "Customer not found"}), 404
    return jsonify(customer)


@APP.post("/api/customers")
def api_create_customer():
    payload = request.get_json(silent=True) or {}
    try:
        with get_connection() as conn:
            customer_id = create_customer(conn, payload)
            customer = fetch_customer_detail(conn, customer_id)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify(customer), 201


@APP.put("/api/customers/<int:customer_id>")
def api_update_customer(customer_id: int):
    payload = request.get_json(silent=True) or {}
    try:
        with get_connection() as conn:
            if not update_customer(conn, customer_id, payload):
                return jsonify({"error": "Customer not found"}), 404
            customer = fetch_customer_detail(conn, customer_id)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify(customer)


@APP.delete("/api/customers/<int:customer_id>")
def api_delete_customer(customer_id: int):
    with get_connection() as conn:
        deleted = conn.execute("DELETE FROM customers WHERE id = %s", (customer_id,)).rowcount
    if not deleted:
        return jsonify({"error": "Customer not found"}), 404
    return jsonify({"success": True})


@APP.post("/api/customers/<int:customer_id>/interactions")
def api_create_interaction(customer_id: int):
    payload = request.get_json(silent=True) or {}
    try:
        with get_connection() as conn:
            if not customer_exists(conn, customer_id):
                return jsonify({"error": "Customer not found"}), 404
            create_interaction(conn, customer_id, payload)
            customer = fetch_customer_detail(conn, customer_id)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify(customer), 201


@APP.post("/api/customers/<int:customer_id>/tasks")
def api_create_task(customer_id: int):
    payload = request.get_json(silent=True) or {}
    try:
        with get_connection() as conn:
            if not customer_exists(conn, customer_id):
                return jsonify({"error": "Customer not found"}), 404
            create_task(conn, customer_id, payload)
            customer = fetch_customer_detail(conn, customer_id)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400
    return jsonify(customer), 201


@APP.put("/api/tasks/<int:task_id>")
def api_update_task(task_id: int):
    payload = request.get_json(silent=True) or {}
    with get_connection() as conn:
        customer_id = update_task_status(conn, task_id, payload)
        if not customer_id:
            return jsonify({"error": "Task not found"}), 404
        customer = fetch_customer_detail(conn, customer_id)
    return jsonify(customer)


@APP.get("/")
def root():
    return send_from_directory(PUBLIC_DIR, "index.html")


@APP.get("/<path:path>")
def static_files(path: str):
    target = PUBLIC_DIR / path
    if not target.exists():
        abort(404)
    return send_from_directory(PUBLIC_DIR, path)


app = APP
