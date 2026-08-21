# แผนปรับปรุงที่เสนอ

สถานะ: รออนุมัติจากผู้ใช้ก่อนดำเนินการ

พื้นที่ปรับปรุงที่เสนอ: ทำงานใน `/Users/fon/Documents/CRM/test-improve` ตาม workflow เดิม และจะไม่แก้ app ต้นฉบับจนกว่าจะได้รับอนุมัติขอบเขตชัดเจน

## Scope ที่เสนอ

### P0: แก้ timezone/overdue contract

เป้าหมาย:

- Dashboard, `/api/dashboard`, `/api/reminders`, และหน้า Reminders ต้องประเมิน overdue/pending/urgency จากฐานเวลาเดียวกัน
- รองรับวันที่อ้างอิง Asia/Bangkok และ boundary cases เช่น ก่อนเวลา, เท่ากับเวลา, หลังเวลา, ±24 ชั่วโมง, ก่อน/หลังเที่ยงคืน

แนวทาง:

- กำหนด timestamp contract ให้ชัดเจนใน server/client
- แปลงค่า naive จาก `datetime-local` อย่างสม่ำเสมอ
- หลีกเลี่ยงการแก้เฉพาะจุดที่ทำให้ขึ้นกับ timezone เครื่องรันโดยไม่ตั้งใจ
- เพิ่ม test data และ regression test สำหรับ boundary time

### P1: รวม logic customer search และเพิ่ม phone ใน table search

เป้าหมาย:

- Customers table และ sidebar ใช้ field set เดียวกัน: name, company, email, phone
- ค้นหาเบอร์โทรได้ และยังทำงานร่วมกับ status filter ได้

แนวทาง:

- สร้าง helper/predicate เดียวสำหรับการ match customer search
- ใช้ helper นี้ในทั้ง sidebar และ table
- เพิ่ม regression cases สำหรับ name/company/email/phone และ status filter

### P1: แก้การแสดงผล legacy completed task

เป้าหมาย:

- Task ที่ done แต่ไม่มี `completed_at` ไม่ควรแสดง `due_at` เสมือนเป็นเวลาทำเสร็จจริง
- Customer Detail ไม่ควรแสดงข้อความ `ดำเนินการเสร็จแล้วเมื่อ -`

แนวทาง:

- ถ้าไม่มีเวลาที่เชื่อถือได้ ให้แสดงข้อความเช่น `ไม่ทราบเวลาที่เสร็จสิ้น`
- พิจารณา migration/backfill เฉพาะกรณีที่นิยามข้อมูลเก่าได้แน่นอน

### P1 Decision: นิยาม `next_follow_up_at`

ต้องให้ผู้ใช้ตัดสินก่อนแก้:

- ทางเลือก A: `next_follow_up_at` เป็นค่า derived จาก pending reminder ที่ใกล้ที่สุด และต้อง recompute หลัง create/complete/delete task
- ทางเลือก B: `next_follow_up_at` เป็น field อิสระของลูกค้า ไม่ต้องเปลี่ยนเมื่อ reminder complete

ข้อเสนอเริ่มต้น: เลือกทางเลือก A ถ้าหน้า CRM ต้องการใช้ค่านี้เป็น “งานติดตามถัดไปจริง”

### P2 Decision: Toast policy หลัง mutation

ต้องให้ผู้ใช้ตัดสินก่อนแก้:

- คงพฤติกรรมเดิม: interaction/reminder/mark complete ไม่มี toast แต่ UI refresh ทันที
- หรือเพิ่ม toast ให้ทุก mutation เพื่อ feedback ชัดเจนขึ้น

ข้อเสนอเริ่มต้น: เพิ่ม toast เฉพาะ action ที่ผู้ใช้อาจไม่เห็นผลทันที เช่น add interaction/add reminder; mark complete อาจไม่ต้องมี toast เพราะรายการเปลี่ยนสถานะชัดเจน

### P2: อัปเดตเอกสารและเพิ่ม regression coverage

เป้าหมาย:

- README ไม่ควรกล่าวถึง auto-refresh 15 วินาทีแล้ว
- มี regression evidence สำหรับ no polling, refresh on navigation/manual/mutation, direct route, UI delete-confirm, และ mobile screenshots

## ลำดับดำเนินการหลังอนุมัติ

1. สร้างสำเนาปรับปรุงจาก baseline ใน `test-improve`
2. แก้ P0 timezone contract และเพิ่ม boundary tests
3. แก้ P1 customer search phone และเพิ่ม tests
4. แก้ legacy completed presentation
5. ดำเนินการเฉพาะ decision items ที่ผู้ใช้อนุมัติ: `next_follow_up_at` และ toast
6. อัปเดต README/เอกสารในสำเนาปรับปรุง
7. รัน regression ซ้ำทั้ง 4 ชุดบนสำเนาปรับปรุง
8. รายงานผลปรับปรุงและ residual risks

## Acceptance Criteria

- ไม่มี auto-refresh ทุก 15 วินาที
- Refresh on menu change/manual/mutation ยังผ่านครบ
- Dashboard/API/Reminders ให้ overdue/pending/urgency ตรงกันใน boundary cases
- Table/sidebar search ค้นหา phone ได้เหมือนกัน
- Legacy done task ไม่แสดง due time เป็น completed time โดยไม่บอกผู้ใช้
- Customer Detail route, New Customer blank form, sidebar/table click, direct route, back/forward ยังผ่าน
- ผลทดสอบซ้ำถูกบันทึกใน `test-improve`
