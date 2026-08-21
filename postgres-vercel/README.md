# Postgres + Vercel Version

เวอร์ชันนี้ใช้ฟีเจอร์และหน้าตาเดียวกับระบบ CRM ที่ปรับปรุงแล้ว แต่เปลี่ยน backend ให้ใช้ Postgres และพร้อม deploy ขึ้น Vercel

## สิ่งที่ต้องมี

- Postgres database
- `DATABASE_URL`
- Vercel CLI หรือเชื่อมต่อ repo นี้กับ Vercel โดยตรง

## รันในเครื่อง

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/DBNAME"
flask --app api.app run --debug
```

เปิดที่ `http://127.0.0.1:5000`

## Deploy บน Vercel

1. ตั้งค่า `DATABASE_URL` ใน Project Settings
2. Deploy โฟลเดอร์ `postgres-vercel`

ระบบจะ:

- สร้าง schema อัตโนมัติถ้ายังไม่มีตาราง
- เติมข้อมูลตั้งต้นจากฐานข้อมูลปัจจุบันของระบบปรับปรุง ถ้าฐานข้อมูลยังว่าง

## ไฟล์สำคัญ

- `api/app.py` Flask API สำหรับ Vercel
- `public/` frontend
- `database/schema.sql` schema อ้างอิง
- `database/seed.sql` ข้อมูลตั้งต้นที่เทียบจากฐานข้อมูลปัจจุบัน
