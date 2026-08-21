# รายงานผลการปรับปรุง

วันที่รายงาน: 20 สิงหาคม 2569 (Asia/Bangkok)

พื้นที่ปรับปรุง: `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel/improved-app`

สถานะ: เสร็จสิ้น

## สรุปผล

ปรับปรุงตามแผนที่ได้รับอนุมัติแล้วในสำเนา `improved-app` โดยไม่แก้ app ต้นฉบับ

แก้ defect หลักครบ:

- Dashboard/API/Reminders ใช้ฐานเวลา Asia/Bangkok เดียวกันสำหรับ overdue/pending/urgency
- Customers table search ค้นหาเบอร์โทรได้เหมือน sidebar
- Legacy completed task ไม่ใช้ `due_at` แสดงเป็นเวลา completed อีกต่อไป
- `next_follow_up_at` คำนวณจาก pending reminder ที่ใกล้ที่สุด และถูกล้างเมื่อไม่มี pending reminder เหลือ
- README ถูกปรับให้ไม่มีข้อความ stale เรื่อง auto-refresh ทุก 15 วินาที

## ไฟล์ที่ปรับ

- `improved-app/app.py`
- `improved-app/static/app.js`
- `improved-app/static/index.html`
- `improved-app/README.md`
- `tests/verify_improvements.py`

## รายละเอียดการปรับปรุง

### 1. Timezone/overdue

- เพิ่มฐานเวลา `Asia/Bangkok` ใน server
- เปลี่ยน query ที่เคยใช้ SQLite `datetime('now')` ให้ใช้เวลาปัจจุบันจาก server เป็น parameter
- ปรับ Dashboard KPI, task summary, upcoming reminders และ Reminders ordering ให้เทียบจากฐานเวลาเดียวกัน

ผลที่คาดหวัง: Dashboard/API และหน้า Reminders จะไม่ขัดกันจาก offset UTC/เวลาไทย

### 2. Customer search

- เพิ่ม `customerMatchesKeyword()` เป็น helper กลาง
- ใช้ field set เดียวกันทั้ง sidebar และ table: name, company, email, phone

ผลทดสอบ UI: ค้นหา `086-000-1234` ใน Customers table พบ `อรอุมา วิไลพร / Aurora Wellness`

### 3. Legacy completed task

- เพิ่มข้อความซื่อสัตย์กับข้อมูล: `ดำเนินการเสร็จแล้ว แต่ไม่ทราบเวลาที่เสร็จสิ้น`
- Date pill แสดง `Completed: ไม่ทราบเวลาที่เสร็จสิ้น` เมื่อไม่มี `completed_at`
- ลบ fallback ที่ใช้ `task.completed_at || task.due_at`

ผลทดสอบ UI: task legacy ไม่แสดง `Completed: 16 ส.ค. 2569 20:59` เป็นเวลาทำเสร็จอีกแล้ว

### 4. `next_follow_up_at`

- เพิ่ม sync helper ที่คำนวณจาก pending reminder ที่ due ใกล้ที่สุด
- sync ตอนเปิดฐานข้อมูลเดิม, สร้าง reminder, mark complete และ update customer
- ช่อง next follow-up ในฟอร์มถูกล็อกและเปลี่ยน label เป็น `นัดติดตามครั้งถัดไปจาก Reminders`

ผลทดสอบ:

- หลังเพิ่ม reminder due `2026-08-21T09:30`, customer API แสดง `next_follow_up_at = 2026-08-21T09:30`
- หลัง mark complete reminder สุดท้าย, customer API แสดง `next_follow_up_at = null`

### 5. Toast policy

- เพิ่ม toast หลัง add contact: `เพิ่มประวัติการติดต่อเรียบร้อย`
- เพิ่ม toast หลัง add reminder: `เพิ่มงานติดตามเรียบร้อย`
- mark complete ยังไม่มี toast เพิ่ม เพราะสถานะบนรายการเปลี่ยนเป็น completed ชัดเจน

### 6. README

- เปลี่ยนข้อความจาก auto-refresh 15 วินาทีเป็น refresh on menu change/manual/mutation
- เพิ่มหัวข้อ `การรีเฟรชข้อมูล`
- ระบุชัดว่าไม่มีการรีเฟรชอัตโนมัติทุก 15 วินาที

## Verification

ผ่าน:

- `python3 -m py_compile improved-app/app.py tests/verify_improvements.py`
- `python3 tests/verify_improvements.py`
- API smoke บน `http://127.0.0.1:8011/api/dashboard`, `/api/reminders`, `/api/customers`
- UI browser checks:
  - Customers table phone search: PASS
  - Legacy completed wording: PASS
  - Customer Detail legacy wording: PASS
  - `nextFollowUp` disabled/derived field: PASS
  - Add contact toast + history refresh: PASS
  - Add reminder toast + reminders refresh: PASS
  - Mark complete updates UI timestamp: PASS
  - `next_follow_up_at` cleared after final pending reminder completed: PASS

ข้อมูลทดสอบ temporary customer ถูกลบคืนแล้ว และฐานข้อมูล improved-app กลับเป็น:

- customers: 6
- interactions: 6
- tasks: 5

## Residual Notes

- ยังไม่ได้ทำ visual screenshot regression หลาย viewport ในรอบปรับปรุงนี้
- UI delete-confirm ยังไม่ได้ทดสอบผ่าน browser confirmation dialog ในรอบปรับปรุงนี้ แต่ API/cascade เคยผ่านในชุด CRUD เดิม
- การปรับปรุงทำใน `improved-app` ภายใต้ `test-improve` เท่านั้น ยังไม่ได้ copy ทับ app ต้นฉบับ
