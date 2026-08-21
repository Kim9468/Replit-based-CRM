# ชุดที่ 2: CRUD and State Test

สถานะรายงาน: เสร็จสิ้น

วันที่ทดสอบ: 20 สิงหาคม 2569 (Asia/Bangkok)

สำเนาที่ใช้ทดสอบ: `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel/apps/crud_state`

ฐานข้อมูลที่ใช้: `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel/apps/crud_state/data/crm.db`

เซิร์ฟเวอร์ทดสอบ: `http://127.0.0.1:8012` (สำเนาแยก, source ต้นฉบับไม่ได้ถูกแก้ไข)

## สรุปผล

- PASS: 9 รายการ
- FAIL: 0 รายการ
- WARN: 1 รายการด้านข้อมูล legacy

ข้อมูลตั้งต้นของสำเนา: 6 customers, 6 interactions, 5 tasks

หลังทดสอบและลบข้อมูลทดสอบ: 6 customers, 6 interactions, 5 tasks จึงไม่ทิ้งข้อมูลทดสอบไว้ในฐานข้อมูลสำเนา

## ผลการทดสอบ

### 1. Create customer เริ่มจากฟอร์มว่าง: PASS

ขั้นตอน:

1. เปิด `http://127.0.0.1:8012/`
2. กด `+ New Customer`
3. ตรวจค่าฟอร์มก่อนกรอกข้อมูล

หลักฐาน:

- URL เปลี่ยนเป็น `/#customer-detail` และไม่เด้งกลับ `/#customers`
- ค่า `#name`, `#company`, `#email`, `#phone`, `#lastContact`, `#nextFollowUp`, `#notes` เป็นค่าว่าง
- ค่าเริ่มต้นที่ตั้งใจไว้ยังถูกต้อง: `#status = ลูกค้าใหม่`, `#segment = Enterprise`
- UI แสดงหัวข้อ `กำลังเพิ่มลูกค้าใหม่`
- โค้ดรองรับ state นี้ที่ `static/app.js:581-587` และ flow create ที่ `static/app.js:839-847`

### 2. Create customer และ persistence: PASS

ข้อมูลทดสอบ: `ทดสอบ CRUD State`, company `CRUD Test Co.`, email `crud-state@example.test`

หลักฐาน:

- `POST /api/customers` ตอบ `201 Created`
- UI หลังบันทึกอยู่ที่ `/#customer-detail/10` และแสดงชื่อลูกค้าใหม่
- DB ก่อน: customers = 6; หลัง create: customers = 7 และมี row id 10
- Row ที่สร้างมี status `กำลังติดตาม`, segment `SMB`, notes ตรงกับ payload
- Toast ที่ตรวจได้ทันที: `บันทึกแล้ว / เพิ่มข้อมูลลูกค้าใหม่เรียบร้อย`
- โค้ดเรียก `showToast("บันทึกแล้ว", ...)` ที่ `static/app.js:839-847`

### 3. Update customer: PASS

ขั้นตอน: เปิด customer id 10, กด `Edit`, เปลี่ยนชื่อเป็น `ทดสอบ CRUD State Updated` และแก้ notes แล้วกด `บันทึกข้อมูลลูกค้า`

หลักฐาน:

- `PUT /api/customers/10` ตอบ `200 OK` ผ่าน flow ของ UI
- URL ยังคง `/#customer-detail/10` และ heading เปลี่ยนเป็น `ทดสอบ CRUD State Updated`
- DB row id 10 เปลี่ยนชื่อและ notes ตามที่กรอก และ `updated_at` เปลี่ยนจาก `2026-08-20T14:22:11` เป็น `2026-08-20T14:22:34`
- Toast ที่ตรวจได้ทันที: `บันทึกแล้ว / ข้อมูลลูกค้าถูกอัปเดตเรียบร้อย`
- โค้ด update และ toast อยู่ที่ `static/app.js:833-847`

### 4. Add interaction และ refresh state: PASS

ขั้นตอน: ใน customer id 10 เปิดแท็บ `Contact History`, กด `+ Log Contact`, เลือก Email, กรอกหัวข้อ/ผลลัพธ์ และบันทึก

หลักฐาน:

- `POST /api/customers/10/interactions` ตอบ `201 Created` ผ่าน flow ของ UI
- UI กลับมาแสดง `Contact History 1`, timeline แสดง icon `✉`, `Email / อีเมล`, หัวข้อ `CRUD state contact test` และผลลัพธ์ตรงกับข้อมูลที่กรอก
- DB ก่อน: interactions = 6; หลัง add: interactions = 7
- Row interaction id 7 มี `channel = อีเมล`, `contact_at = 2026-08-20T14:25`
- `customers.id=10.last_contact_at` เปลี่ยนเป็น `2026-08-20T14:25`
- `GET /api/dashboard` สะท้อน `interactionSummary.total_interactions = 7` และ recentInteractions มี interaction id 7
- Contact mutation ไม่มี toast ในพฤติกรรมปัจจุบัน ซึ่งสอดคล้องกับโค้ด `static/app.js:853-874`; เป็นพฤติกรรมที่ควรบันทึกไว้ ไม่ใช่ FAIL

### 5. Add reminder และ refresh state: PASS

ขั้นตอน: ใน customer id 10 เปิดแท็บ `Reminders`, กด `+ Add Reminder`, สร้าง `CRUD state reminder test` กำหนด `2026-08-21T09:30`, priority `สูง`

หลักฐาน:

- `POST /api/customers/10/tasks` ตอบ `201 Created` ผ่าน flow ของ UI
- UI แสดง `Reminders 1` และรายการ task ใหม่ทันที โดย form ถูกซ่อนกลับ
- DB ก่อน: tasks = 5; หลัง add ครั้งแรก: tasks = 6
- `tasks.id=6` มี status `pending`, due_at `2026-08-21T09:30`, completed_at = NULL
- `customers.id=10.next_follow_up_at` เปลี่ยนเป็น `2026-08-21T09:30`
- `GET /api/dashboard` สะท้อน pending_tasks = 1 และ upcomingReminders มี task id 6
- Reminder mutation ไม่มี toast ในพฤติกรรมปัจจุบัน ตามโค้ด `static/app.js:876-897`; เป็น observation ไม่ใช่ FAIL

### 6. Mark reminder complete จาก Customer Detail: PASS

ขั้นตอน: กด check ของ task id 6 ใน Customer Detail

หลักฐาน:

- `PUT /api/tasks/6` ตอบ `200 OK` ผ่าน flow ของ UI
- ปุ่มเปลี่ยนเป็น `class="reminder-check done"`, `disabled`, aria-label `ดำเนินการเสร็จสิ้นแล้ว`
- UI แสดง `ดำเนินการเสร็จแล้วเมื่อ 20 ส.ค. 2569 14:23` และ `Completed: 20 ส.ค. 2569 14:23`
- ตัวนับแท็บ Reminders ของ customer ลดจาก 1 เป็น 0 เพราะไม่มี pending task เหลือ
- DB `tasks.id=6`: status `done`, completed_at `2026-08-20T07:23:45.831Z`
- `GET /api/dashboard` สะท้อน pending_tasks = 0 และ completed_tasks = 6
- โค้ด update completed_at อยู่ที่ `app.py:669-683`; UI disabled/เส้นขีดอยู่ที่ `static/app.js:633-647` และ CSS `static/styles.css:1250-1289`
- ไม่มี toast สำหรับ mark complete ในพฤติกรรมปัจจุบัน ตาม `static/app.js:899-917`

### 7. Mark reminder complete จาก Reminders page: PASS

ขั้นตอน: สร้าง task ชั่วคราว id 7 ผ่าน `POST /api/customers/10/tasks` (`201 Created`) แล้วเปิด `/#reminders` และกด check ของ task id 7

หลักฐาน:

- URL เปลี่ยนเป็น `/#reminders` และรายการ task ใหม่แสดงบน All Reminders
- ปุ่ม id 7 เปลี่ยนเป็น disabled และ `class="reminder-check done"`
- UI แสดง completed timestamp `20 ส.ค. 2569 14:24` และ strike-through state ของรายการ
- DB `tasks.id=7`: status `done`, completed_at `2026-08-20T07:24:19.246Z`
- หลังทดสอบลบ customer id 10 แล้ว task id 7 ถูกลบตาม cascade

### 8. Direct route และ reload persistence: PASS

ขั้นตอน: เปิด `http://127.0.0.1:8012/#customer-detail/10` แล้ว reload หลังบันทึก interaction และ completed reminders

หลักฐาน:

- ก่อนและหลัง reload URL ยังคง `/#customer-detail/10`
- heading ยังคง `ทดสอบ CRUD State Updated`
- Contact History count ยังคง 1 และ timeline ยังมี `CRUD state contact test`
- Reminders count เป็น 0 ตามสถานะ pending จริง และ task ที่ done ทั้ง 2 รายการยังแสดง completed timestamp
- โค้ด route/reload refresh อยู่ที่ `static/app.js:779-795`

### 9. Manual Refresh feedback: PASS

ขั้นตอน: จากหน้า `/#customers` กดปุ่ม `Refresh`

หลักฐาน:

- toast ที่ตรวจได้ทันที: `อัปเดตล่าสุดแล้ว / ข้อมูลล่าสุดถูกโหลดเรียบร้อย`
- โค้ด event และ toast อยู่ที่ `static/app.js:707-711` และ `static/app.js:763-766`
- ไม่พบ polling/auto-refresh ใน flow ที่ทดสอบ; การ refresh เกิดจากปุ่มหรือ mutation ตามที่กำหนด

### 10. Delete และ cascade: PASS (API + static verification ของ UI)

ข้อจำกัด: ไม่กดปุ่ม Delete ผ่าน browser เพราะปุ่มมี native confirmation dialog และการทดสอบนี้ใช้ API/DB เพื่อหลีกเลี่ยงการยืนยันลบใน UI โดยตรง แต่ตรวจ endpoint, DB cascade และ source flow ของ UI ครบ

ขั้นตอน:

1. ก่อนลบ customer id 10: customer = 1, interactions = 1, tasks = 2
2. `DELETE /api/customers/10` ตอบ `200 OK` และ body `{"success": true}`
3. ตรวจหลังลบทั้ง DB และ API

หลักฐาน:

- หลังลบ: customer = 0, interactions = 0, tasks = 0
- `GET /api/customers/10` ตอบ `404 Not Found` และ `{"error": "Customer not found"}`
- เปิด/reload direct route เดิมแล้ว UI เปลี่ยนเป็น `/#customers`; customer detail ซ่อนและ Customers list แสดง
- UI static flow เรียก `DELETE`, `refreshAll()`, เปลี่ยนหน้า Customers และ `showToast("ลบแล้ว", ...)` ที่ `static/app.js:919-940`
- Foreign key cascade เปิดใน `app.py:25-29` และ schema กำหนด `ON DELETE CASCADE` ใน `app.py:39-56`
- หลังลบข้อมูลทดสอบ DB กลับสู่ 6 customers, 6 interactions, 5 tasks

## WARN: legacy completed task ไม่มี completed_at

ข้อมูลตั้งต้นมี `tasks.id=2` เป็น `status = done` แต่ `completed_at = NULL` (`customer_id=2`, title `โทรติดตามใบเสนอราคา`)

ผลที่ตรวจได้:

- API `/api/reminders` ส่ง row นี้เป็น done และ completed_at = NULL
- หน้า Reminders ยังแสดงรายการเป็น completed และใช้ due_at เป็น fallback ใน date pill
- Customer Detail ใช้ `formatDate(task.completed_at)` จึงแสดงข้อความ `ดำเนินการเสร็จแล้วเมื่อ -` สำหรับ task legacy นี้ เพราะ `formatDate(null)` คืน `-` (`static/app.js:123-129`, `633-647`)

การจัดประเภท: WARN ไม่ใช่ FAIL ของ mutation ใหม่ เนื่องจาก task ที่สร้างและ mark complete ระหว่างการทดสอบบันทึก completed_at ได้ถูกต้อง แต่ควรพิจารณา migration/backfill หรือ fallback copy ให้ชัดเจนสำหรับข้อมูลเก่า

## ข้อสังเกตด้าน state ที่ควรติดตาม

- หลัง mark task complete ค่า `customers.next_follow_up_at` ยังเก็บเวลานัดเดิมไว้ แม้ไม่มี pending task ของ customer เหลือแล้ว หากเจตนาคือให้นัดถัดไปสะท้อนเฉพาะ pending task ควรเพิ่ม regression test/กติกาในแผนปรับปรุง
- Interaction และ reminder mutation ไม่มี toast ขณะที่ customer create/update/delete และ manual refresh มี toast ครบ พฤติกรรมนี้ถูกบันทึกไว้เพื่อใช้ตัดสินใจเชิงผลิตภัณฑ์ ไม่ถือเป็น defect จนกว่าจะกำหนด requirement ว่าทุก mutation ต้องแจ้งผล

## Source evidence

- `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel/apps/crud_state/app.py:669-683` อัปเดต task status/completed_at
- `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel/apps/crud_state/static/app.js:633-647` render task detail และ completed state
- `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel/apps/crud_state/static/app.js:702-710` refreshAll/manual refresh toast
- `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel/apps/crud_state/static/app.js:816-940` customer/interactions/tasks/delete mutation flows
- `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel/apps/crud_state/static/index.html:289-405` customer, interaction, task forms
- `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel/apps/crud_state/static/styles.css:1250-1289` completed check/strike-through styles
