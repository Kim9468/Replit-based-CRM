# Postgres + Vercel Version

เวอร์ชันนี้ยึดระบบ CRM ที่ปรับปรุงแล้วเป็นฐาน ใช้ Postgres และจัดโครงสร้างให้ deploy ขึ้น Vercel ได้

## ต้องมี

- Postgres database
- ค่า `DATABASE_URL`

## รันในเครื่อง

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL="postgresql://USER:PASSWORD@HOST:5432/DBNAME"
flask --app api.app run --debug
```

เปิดที่ `http://127.0.0.1:5000`

## Deploy บน Vercel แบบที่ใช้จริง

1. ไปที่ Vercel แล้วกด `Add New Project`
2. เลือก GitHub repo `Kim9468/Replit-based-CRM`
3. ตอน import project ให้ตั้ง `Root Directory` เป็น `postgres-vercel`
4. เพิ่ม Environment Variable ชื่อ `DATABASE_URL`
5. กด Deploy

หมายเหตุ:

- แอปนี้ให้ Flask เสิร์ฟทั้ง API และไฟล์หน้าเว็บจากโฟลเดอร์ `api/`
- ถ้าฐานข้อมูลยังว่าง ระบบจะสร้างตารางและเติมข้อมูลตั้งต้นให้อัตโนมัติจาก seed ปัจจุบัน

## โฟลเดอร์สำคัญ

- `api/app.py` จุดหลักของ Flask app บน Vercel
- `api/index.html` หน้าเว็บหลักที่ Vercel ใช้งานจริง
- `database/schema.sql` โครงสร้างฐานข้อมูล
- `database/seed.sql` ข้อมูลตั้งต้นสำหรับเริ่มระบบ
