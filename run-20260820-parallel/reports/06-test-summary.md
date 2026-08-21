# รายงานผลการทดสอบรวม

วันที่รายงาน: 20 สิงหาคม 2569 (Asia/Bangkok)

แอปต้นทาง: `/Users/fon/Documents/CRM/Replit-based-portal-gpt-5.4-medium`

พื้นที่ทดสอบ: `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel`

## สรุปสั้น

ระบบหลักทำงานได้ดีและไม่พบ blocker ในการใช้งานเมนูหลัก, route, CRUD, refresh behavior หรือ regression จุดเปราะเดิม

พบ defect ที่ควรแก้ 2 เรื่อง:

1. **High:** Dashboard/API คำนวณ overdue ผิดจาก timezone ทำให้ KPI/urgency ไม่ตรงกับหน้า Reminders
2. **Medium:** Customer table search ไม่ค้นหาเบอร์โทร ขณะที่ sidebar ค้นหาเบอร์โทรได้

พบ warning ข้อมูล legacy 1 เรื่อง:

- Task ที่ `status=done` แต่ `completed_at=NULL` ยังแสดงได้ แต่บางจุดสื่อเวลา completed ไม่ชัดหรือใช้ fallback จาก `due_at`

## ผลรายชุด

| ชุด | สถานะ | ผลรวม |
| --- | --- | --- |
| 00 Baseline | เสร็จ | source fingerprint ตรง, Build `20260819c`, ไม่มี `setInterval`, Refresh buttons ครบ 5 จุด |
| 01 Smoke Test | PASS | API หลัก, static app, menu/page, direct detail route, manual refresh ผ่าน; FAIL 0 |
| 02 CRUD and State | PASS | PASS 9, FAIL 0, WARN 1; CRUD/mutation refresh/persistence/cascade ผ่าน |
| 03 Filtering and Sorting | พบ defect | PASS 15, FAIL 2, WARN 1 |
| 04 Regression | PASS | PASS 11, FAIL 0, WARN coverage 2; route/state จุดเปราะเดิมผ่าน |
| 05 Sol Analysis | เสร็จ | สังเคราะห์ defect/severity/แผนปรับปรุง โดยรวม Regression แล้ว |

## Refresh Behavior

ตรวจแล้วว่าสอดคล้องกับ requirement ล่าสุด:

- ไม่มี auto-refresh/polling ทุก 15 วินาที
- เปลี่ยนหน้าผ่านเมนูแล้ว refresh
- มีปุ่ม Refresh manual ใน Dashboard, Customers, Customer Detail, Contact Log, Reminders
- หลัง mutation เดิมยัง refresh ทันที: เพิ่ม/แก้ไข/ลบลูกค้า, เพิ่ม contact, เพิ่ม reminder, mark complete

ข้อสังเกต: กดเมนูเดิมซ้ำโดย hash ไม่เปลี่ยน ไม่ถือเป็น page change refresh; ผู้ใช้ยังมีปุ่ม Refresh manual

## Findings

### F-01 High: Dashboard/API overdue ใช้ timezone ไม่สอดคล้องกับ UI

Expected: Dashboard/API และ Reminders ต้องให้สถานะ overdue ตรงกันเมื่อเทียบกับวันที่ 20 สิงหาคม 2569 เวลาไทย

Actual: หน้า Reminders แสดง overdue ถูกตามเวลาไทย แต่ Dashboard/API นับ overdue เป็น 0 ใน boundary data ที่ควร overdue

หลักฐาน: `reports/03-filter-sort-test.md`, `reports/05-sol-analysis.md`

ผลกระทบ: KPI งานเร่งด่วนบน Dashboard ต่ำกว่าความจริงและอาจทำให้พลาดติดตามลูกค้า

### F-02 Medium: Customer table search ไม่รวม phone

Expected: ค้นหาลูกค้าด้วยเบอร์โทรได้เหมือนกันทั้ง sidebar และ Customers table

Actual: sidebar ค้นหา `086-000-1234` พบลูกค้า แต่ table search ไม่พบ

หลักฐาน: `reports/03-filter-sort-test.md`

ผลกระทบ: พฤติกรรม search ไม่สอดคล้องกัน และผู้ใช้ CRM มักค้นหาจากเบอร์โทร

### W-01 Legacy completed task ไม่มี completed_at

ข้อมูลเดิมมี task ที่ `status=done` แต่ `completed_at=NULL`

ผลกระทบ: mutation ใหม่ยังบันทึก `completed_at` ถูกต้อง แต่ข้อมูลเก่าบางจุดแสดง completed timestamp ไม่ชัดเจน

หลักฐาน: `reports/02-crud-state-test.md`, `reports/03-filter-sort-test.md`, `reports/05-sol-analysis.md`

## Coverage Gaps

- ยังไม่ได้ทำ screenshot regression หลาย viewport แบบเป็นหลักฐานภาพ
- UI delete-confirm ยังไม่ได้กดผ่าน browser end-to-end แต่ API/cascade/source flow ผ่าน
- Same-menu click ยังไม่ได้ instrument request count โดยตรง เพราะ page context ไม่อนุญาต monkey-patch `fetch`; ยืนยันจาก UI/hash/source logic แทน
- ต้องตัดสินกติกา `next_follow_up_at` ว่าเป็น derived value จาก pending reminder หรือเป็น field อิสระ
- ต้องตัดสิน toast policy ว่า interaction/reminder/mark complete ต้องมี toast หรือไม่

## รายงานอ้างอิง

- `reports/00-baseline.md`
- `reports/01-smoke-test.md`
- `reports/02-crud-state-test.md`
- `reports/03-filter-sort-test.md`
- `reports/04-regression-test.md`
- `reports/05-sol-analysis.md`
