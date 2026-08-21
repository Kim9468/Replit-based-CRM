# ชุดที่ 3: Filtering and Sorting Test

วันที่ทดสอบ: 20 สิงหาคม 2569 (Asia/Bangkok)  
แอปที่ทดสอบ: สำเนาแยก `apps/filter_sort` บนพอร์ต 8013  
Build ที่แสดงใน UI: `20260819c`  
แหล่งข้อมูล: `apps/filter_sort/data/crm.db` เท่านั้น ไม่แก้ไข app ต้นฉบับ

## สรุปผล

- PASS: 15 รายการ
- FAIL: 2 รายการ
- WARN: 1 รายการ

ประเด็นที่ควรแก้ก่อนใช้งานจริงคือการค้นหาเบอร์โทรในตาราง Customers และการคำนวณ overdue ของ Dashboard/API ที่ใช้เวลา UTC ไม่ตรงกับเวลาที่แสดงใน UI (Asia/Bangkok)

## PASS

### Customers

1. ค้นหาด้วยชื่อ บริษัท และอีเมลในตารางได้ถูกต้อง
   - หลักฐาน UI: `#customerTableSearch` ค้นหา `อรอุมา`, `Aurora Wellness`, `orrawan@aurora.example` ได้แถวเดียวกัน คือ อรอุมา วิไลพร / Aurora Wellness
   - ค้นหาแบบตัวพิมพ์ใหญ่ `AURORA` ก็พบแถวเดียวกัน แสดงว่าการค้นหาไม่แยกตัวพิมพ์เล็ก/ใหญ่
2. Sidebar ค้นหาด้วยเบอร์โทรได้
   - หลักฐาน UI: `#searchInput` ค้นหา `086-000-1234` ได้ อรอุมา วิไลพร / Aurora Wellness
3. Status filter ทำงานตรงกับข้อมูลฐานข้อมูล
   - `All Statuses`: 6 แถว
   - `Active`: 1 แถว (นฤมล แซ่ตั้ง)
   - `Prospect`: 4 แถว (กิตติพงศ์, ธรรมะ, อรอุมา, เอก)
   - `Inactive`: 1 แถว (วินัย รักสบาย)
   - `Churned`: 0 แถว พร้อมข้อความ `ไม่พบข้อมูลลูกค้าตามตัวกรองที่เลือก`
4. การแปลง status ภาษาไทยเป็น lifecycle label ในตารางถูกต้อง: ลูกค้าประจำ → Active, เสี่ยงหลุด → Inactive, ลูกค้าใหม่/กำลังติดตาม → Prospect

### Contact Log

5. Filter `calls` แสดงเฉพาะ `โทรศัพท์` 2 รายการ
6. Filter `emails` แสดงเฉพาะ `อีเมล` 1 รายการ
7. Filter `meetings` แสดง `ประชุม` และ `วิดีโอคอล` รวม 3 รายการ
8. Filter `notes` แสดง `LINE` และ `บันทึก` รวม 2 รายการ
9. All Contact Log เรียง `contact_at` ใหม่ไปเก่า: 20 ส.ค. 11:00, 19 ส.ค. 12:00, 18 ส.ค. 12:00, 17 ส.ค. 08:30, 16 ส.ค. 07:59, 15 ส.ค. 17:59, 12 ส.ค. 17:59, 11 ส.ค. 17:59
10. UI แสดง channel icon และ label ครบ: ☎ Phone / โทรศัพท์, ✉ Email / อีเมล, ◉ Video Call / วิดีโอคอล, ◧ Meeting / ประชุม, 💬 LINE / ไลน์, • Note / บันทึก
11. API query `GET /api/interactions?type=meetings` และ `type=notes` ให้ผลตรงกับ UI และใช้ `ORDER BY datetime(contact_at) DESC, id DESC` ตามที่คาดหวัง

### Reminders

12. ค่าเริ่มต้นของหน้า Reminders เป็นแท็บ `All Reminders`
13. `Pending Tasks` แสดงเฉพาะ pending ที่ยังไม่ถึงกำหนด: Boundary future local time (15:00) และ Boundary plus 24 hours (วันถัดไป 14:24) รวม 2 รายการ ไม่แสดงรายการ overdue เวลา 13:00 และรายการเวลา 14:24 ที่เลยเวลาปัจจุบันแล้ว
14. `Completed` แสดงเฉพาะ `status = done`; รายการมี class `reminder-feed-item completed`, check button disabled และ CSS `text-decoration-line: line-through`
15. `All Reminders` เรียงข้อมูลทดสอบใหม่ไปเก่าตาม `created_at`: Boundary completed timestamp, Boundary plus 24 hours, Boundary future local time, Boundary exact current time, Boundary overdue local time แล้วจึงข้อมูลเดิม
16. รายการ done ที่มี `completed_at` แสดงข้อความ `รับทราบและดำเนินการเมื่อ ...` และ date pill `Completed: ...` ถูกต้อง

## FAIL

### F-01: Customer table search ค้นหาเบอร์โทรไม่ได้

ระดับ: Medium  
เมนู: Customers  

ขั้นตอนทำซ้ำ:

1. เปิดเมนู Customers
2. ล้าง filter/status ให้เป็น All Statuses
3. กรอก `086-000-1234` ในช่อง `Search by name, email, or company...`

Expected: พบ อรอุมา วิไลพร / Aurora Wellness เพราะเบอร์โทรอยู่ในข้อมูลลูกค้า และ scope ระบุว่าต้องค้นหาได้ด้วย phone  
Actual: ตารางแสดง `ไม่พบข้อมูลลูกค้าตามตัวกรองที่เลือก` ขณะที่ sidebar ค้นหาเบอร์เดียวกันพบลูกค้า

หลักฐานโค้ด: `/apps/filter_sort/static/app.js` บรรทัด 218-226 ใช้เฉพาะ `customer.name`, `company`, `email`; ไม่มี `customer.phone` ขณะที่ sidebar ที่บรรทัด 302-308 รวม phone แล้ว

ผลกระทบ: ผู้ใช้ค้นหาลูกค้าด้วยเบอร์จากหน้าตารางไม่ได้ และพฤติกรรมไม่สอดคล้องกันระหว่าง sidebar กับ table

### F-02: Dashboard/API นับ overdue ผิดเมื่อใช้เวลาท้องถิ่น Asia/Bangkok

ระดับ: High  
เมนู: Dashboard และ Reminders  

Test data ใน DB สำเนา:

| task | due_at (เวลาไทย) | status | ความคาดหวัง |
|---|---|---|---|
| Boundary overdue local time | 2026-08-20 13:00 | pending | overdue |
| Boundary exact current time | 2026-08-20 14:24:48 | pending | overdue ณ เวลาที่อ่านผล 14:26 |
| Boundary future local time | 2026-08-20 15:00 | pending | pending |
| Boundary plus 24 hours | 2026-08-21 14:24:48 | pending | pending |

หลักฐานเวลา: SQLite `datetime('now') = 2026-08-20 07:26:23` (UTC), `datetime('now','localtime') = 2026-08-20 14:26:23`; API `serverTime = 2026-08-20T14:26:23` (เวลาไทย)

ขั้นตอนทำซ้ำ:

1. เพิ่มหรือมี pending task ที่ due เป็นเวลาไทยก่อน `serverTime` เช่น 13:00
2. เปิด Dashboard แล้วกด Refresh
3. เปิด Reminders และดู All/Pending

Expected: Dashboard `Overdue Tasks` และ task summary overdue = 2; รายการ 13:00 และ 14:24 ควรมี urgency `overdue`  
Actual: Reminders UI แสดงรายการทั้งสองเป็น `Overdue` และ Pending ไม่แสดงทั้งสองรายการ แต่ Dashboard/API แสดง `Overdue Tasks = 0`, `taskSummary.overdue_tasks = 0`, และ API `upcomingReminders` ให้ urgency เป็น `soon` แทน `overdue`

หลักฐานโค้ด: `/apps/filter_sort/app.py` บรรทัด 224, 235, 277 และ 387 เปรียบเทียบ naive `due_at` กับ SQLite `datetime('now')` ซึ่งเป็น UTC; ส่วน UI `/apps/filter_sort/static/app.js` บรรทัด 168-180 ใช้ browser `Date.now()` กับเวลาท้องถิ่น จึงให้ผลไม่ตรงกัน

ผลกระทบ: ตัวเลขสำคัญบน Dashboard ต่ำกว่าความจริง และการจัดกลุ่ม urgency ระหว่าง Dashboard/API กับ Reminders ไม่สอดคล้องกัน

## WARN

### W-01: Completed legacy row ไม่มี completed_at

ข้อมูลเดิม task id 2 (`โทรติดตามใบเสนอราคา`) มี `status = done` แต่ `completed_at IS NULL`

- UI ยังอยู่ใน Completed และมี strike-through/check disabled ถูกต้อง
- แต่ไม่มีข้อความ `รับทราบและดำเนินการเมื่อ ...`
- date pill แสดง `Completed: 16 ส.ค. 2569 20:59` ซึ่งเป็น `due_at` fallback ไม่ใช่เวลาทำเสร็จจริง

หลักฐานโค้ด: `/apps/filter_sort/static/app.js` บรรทัด 515 และ 536 ใช้ `completed_at || due_at`

ถือเป็น legacy-data compatibility warning; ถ้าข้อกำหนดต้องการ timestamp การทำเสร็จจริงทุกแถว ควร migrate/backfill หรือแสดงข้อความว่าไม่ทราบเวลาทำเสร็จ แทนการติดป้าย Completed ด้วย due time

## ข้อจำกัดและขอบเขต

- ทดสอบบนสำเนา isolated app/DB เท่านั้น ไม่ได้แก้ source app
- เพิ่ม interaction channel `ประชุม`, `บันทึก` และ reminder boundary rows ใน DB สำเนาเพื่อให้ครบทุกกลุ่ม/กรณีเวลา
- ไม่พบ error/warning ใน browser console ระหว่างการทดสอบชุดนี้
- ไม่รวมการทดสอบ CRUD/mutation เชิงลึก ซึ่งอยู่ในชุดที่ 2

## ข้อเสนอสำหรับแผนปรับปรุง

1. รวม `phone` ใน predicate ของ customer table search และทำ automated regression ให้ sidebar/table ใช้ field set เดียวกัน
2. กำหนด timezone เดียวสำหรับ server-side date comparisons โดยแปลง input เป็น aware ISO หรือใช้ SQLite `datetime('now','localtime')` ให้สอดคล้องกับเวลาที่ UI ใช้ พร้อมทดสอบข้ามวันและ boundary
3. ตรวจ legacy task ที่ `status = done` แต่ `completed_at` ว่าง และกำหนด presentation/มigration ให้ชัดเจน
