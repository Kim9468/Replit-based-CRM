# Replit-based CRM

โปรเจกต์นี้ยึดระบบ CRM เวอร์ชันที่ปรับปรุงแล้วจากงานใน `test-improve` เป็นฐานหลัก และแยกออกเป็น 2 เวอร์ชันภายใน repo เดียว

## โครงสร้าง

- `sqlite-desktop/` เวอร์ชัน SQLite สำหรับรันบน Windows PC และ macOS
- `postgres-vercel/` เวอร์ชัน Postgres สำหรับ deploy บน Vercel
- `run-20260820-parallel/` โฟลเดอร์งานอ้างอิงและรายงานเดิม

ทั้งสองเวอร์ชันใช้ชุดข้อมูลตั้งต้นเดียวกันจากฐานข้อมูลปัจจุบันของระบบที่ปรับปรุงแล้ว

## เวอร์ชัน SQLite

เหมาะกับการใช้งานแบบ local บนเครื่องผู้ใช้โดยไม่ต้องติดตั้งฐานข้อมูลแยก

```bash
cd sqlite-desktop
python3 app.py
```

จากนั้นเปิด `http://127.0.0.1:8010`

## เวอร์ชัน Postgres + Vercel

เหมาะกับการใช้งานบน Postgres และ deployment แบบ Vercel serverless

```bash
cd postgres-vercel
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
vercel
```

ต้องตั้งค่า environment variable:

- `DATABASE_URL` ค่าเชื่อมต่อ Postgres

ระบบจะสร้างตารางอัตโนมัติ และถ้าฐานข้อมูลยังว่างจะเติมข้อมูลตั้งต้นจากฐานข้อมูลปัจจุบันของระบบเวอร์ชันปรับปรุงให้เอง
