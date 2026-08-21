from __future__ import annotations

import importlib.util
import shutil
import sqlite3
import tempfile
from datetime import timedelta
from pathlib import Path


RUN_DIR = Path(__file__).resolve().parents[1]
APP_DIR = RUN_DIR / "improved-app"
DB_SOURCE = APP_DIR / "data" / "crm.db"


def load_app_module(db_path: Path):
    spec = importlib.util.spec_from_file_location("improved_crm_app", APP_DIR / "app.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    module.DB_PATH = db_path
    return module


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> None:
    with tempfile.TemporaryDirectory() as temp_dir:
        db_path = Path(temp_dir) / "crm.db"
        shutil.copy2(DB_SOURCE, db_path)
        app = load_app_module(db_path)
        app.init_db()

        with app.get_connection() as conn:
            now = app.now_dt()
            customer_id = conn.execute(
                """
                INSERT INTO customers (
                    name, company, email, phone, status, segment,
                    last_contact_at, next_follow_up_at, notes, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, NULL, NULL, ?, ?, ?)
                """,
                (
                    "Improvement Boundary",
                    "Boundary Co.",
                    "boundary@example.test",
                    "080-555-0101",
                    "กำลังติดตาม",
                    "SMB",
                    "test row",
                    app.now_iso(),
                    app.now_iso(),
                ),
            ).lastrowid

            overdue_title = "TZ overdue verification"
            soon_title = "TZ soon verification"
            conn.execute(
                """
                INSERT INTO tasks (
                    customer_id, title, due_at, priority, status, completed_at, created_at, updated_at
                ) VALUES (?, ?, ?, 'สูง', 'pending', NULL, ?, ?)
                """,
                (customer_id, overdue_title, (now - timedelta(hours=1)).isoformat(), app.now_iso(), app.now_iso()),
            )
            soon_id = conn.execute(
                """
                INSERT INTO tasks (
                    customer_id, title, due_at, priority, status, completed_at, created_at, updated_at
                ) VALUES (?, ?, ?, 'กลาง', 'pending', NULL, ?, ?)
                """,
                (customer_id, soon_title, (now + timedelta(hours=2)).isoformat(), app.now_iso(), app.now_iso()),
            ).lastrowid
            app.sync_customer_next_follow_up(conn, customer_id)
            conn.commit()

            dashboard = app.fetch_dashboard(conn)
            upcoming = {item["title"]: item["urgency"] for item in dashboard["upcomingReminders"]}
            assert_true(upcoming.get(overdue_title) == "overdue", "Dashboard should mark past local due_at as overdue")
            assert_true(upcoming.get(soon_title) == "soon", "Dashboard should mark next local due_at as soon")

            customer = app.fetch_customer_detail(conn, customer_id)
            assert_true(
                customer["next_follow_up_at"] == (now - timedelta(hours=1)).isoformat(),
                "next_follow_up_at should point to earliest pending task before completion",
            )

            app.CRMHandler.update_task_status(None, conn, soon_id, {"status": "done", "completed_at": app.now_iso()})
            conn.commit()
            customer_after_soon_done = app.fetch_customer_detail(conn, customer_id)
            assert_true(
                customer_after_soon_done["next_follow_up_at"] == (now - timedelta(hours=1)).isoformat(),
                "Completing a later task should keep the earliest pending task",
            )

            overdue_id = conn.execute("SELECT id FROM tasks WHERE title = ?", (overdue_title,)).fetchone()["id"]
            app.CRMHandler.update_task_status(None, conn, overdue_id, {"status": "done", "completed_at": app.now_iso()})
            conn.commit()
            customer_after_all_done = app.fetch_customer_detail(conn, customer_id)
            assert_true(
                customer_after_all_done["next_follow_up_at"] is None,
                "next_follow_up_at should clear when no pending tasks remain",
            )

    app_js = (APP_DIR / "static" / "app.js").read_text(encoding="utf-8")
    assert_true("customerMatchesKeyword" in app_js and "customer.phone" in app_js, "Customer search should include phone")
    assert_true("ไม่ทราบเวลาที่เสร็จสิ้น" in app_js, "Legacy completed display should state unknown completion time")
    assert_true("task.completed_at || task.due_at" not in app_js, "Completed display should not fall back to due_at")

    readme = (APP_DIR / "README.md").read_text(encoding="utf-8")
    assert_true(
        "ดูแดชบอร์ดแบบเรียลไทม์ รีเฟรชอัตโนมัติทุก 15 วินาที" not in readme,
        "README should not describe stale 15-second auto-refresh behavior",
    )
    assert_true("ไม่มีการรีเฟรชอัตโนมัติทุก 15 วินาที" in readme, "README should document no 15-second auto-refresh")

    print("Improvement verification passed")


if __name__ == "__main__":
    main()
