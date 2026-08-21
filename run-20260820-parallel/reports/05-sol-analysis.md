# บทวิเคราะห์เชิงสังเคราะห์โดย Sol

วันที่วิเคราะห์: 20 สิงหาคม 2569 (Asia/Bangkok)

ขอบเขตที่อ่านแล้ว: `00-baseline.md` ถึง `04-regression-test.md` (ครบทั้ง 4 ชุดทดสอบ)

สถานะชุดที่ 4: **Completed** — Regression ผ่าน 11 รายการ, FAIL 0, WARN ด้าน coverage/test harness 2 รายการ (`04-regression-test.md:9-15`)

## Executive Summary

ระบบส่วนหลักใช้งานได้และไม่พบ blocker: Smoke ผ่านทั้งหมด, CRUD/state ผ่าน 9 กรณีโดยไม่พบ FAIL, filtering/sorting ผ่าน 15 กรณี และ Regression ผ่าน 11 กรณีโดยไม่พบ FAIL เส้นทางที่เคยเปราะ ได้แก่ Customer Detail route, `+ New Customer`, table/sidebar click, back/forward, manual refresh และ state reset ผ่านทั้งหมด (`04-regression-test.md:17-31`) อย่างไรก็ตามพบ defect ที่ยืนยันแล้ว 2 เรื่อง:

1. **High — Dashboard/API คำนวณ overdue ไม่ตรงกับเวลาไทย** ทำให้ KPI ต่ำกว่าความจริงและ urgency ขัดกับหน้า Reminders
2. **Medium — Customer table search ไม่ค้นหา phone** ขณะที่ sidebar ค้นหาได้

นอกจากนี้มี app warning ที่รายงานซ้ำกันเรื่อง task เก่าที่ `done` แต่ไม่มี `completed_at`, มีประเด็นเชิงกติกาที่ยังต้องยืนยันเรื่อง `next_follow_up_at` กับ toast หลัง interaction/reminder mutations และมี coverage gaps เรื่องการนับ fetch โดยตรง, visual mobile regression และ UI delete-confirm

## Refresh Behavior ตามเจตนารมณ์

ผลที่มีอยู่สนับสนุนว่าพฤติกรรม refresh ปัจจุบันตรงตาม requirement:

- **ไม่มี polling ทุก 15 วินาที:** ไม่พบ `setInterval`; `setTimeout` ใช้เฉพาะปิด toast (`00-baseline.md`, `01-smoke-test.md`)
- **เปลี่ยนหน้าผ่านเมนูแล้ว refresh:** menu เปลี่ยน hash และ `hashchange` เรียก `refreshAll()` ที่ `apps/filter_sort/static/app.js:773-795`
- **Manual Refresh ครบ 5 surface:** Dashboard, Customers, Customer Detail, Contact Log, Reminders ผ่านการคลิกจริงและแสดง toast `อัปเดตล่าสุดแล้ว` (`01-smoke-test.md`)
- **หลัง mutation refresh ทันที:** create/update customer, add interaction, add reminder, mark complete ทั้งสองจุด และ delete เรียก `refreshAll()` ที่ `apps/filter_sort/static/app.js:831-939`; การทดสอบ CRUD ยืนยันว่า UI/API/DB สอดคล้องกันหลัง mutation (`02-crud-state-test.md`)

ข้อสังเกต: การคลิกเมนูเดิมซ้ำโดย hash ไม่เปลี่ยน ไม่ถือเป็น “เปลี่ยนหน้า” และจะไม่เกิด `hashchange`; ผู้ใช้ยังใช้ปุ่ม Refresh ได้ พฤติกรรมนี้สอดคล้องกับถ้อยคำ requirement ปัจจุบัน

Regression ยืนยันเพิ่มเติมว่าการกดเมนู Reminders ซ้ำคง hash/page เดิม และไม่ถูกตีความเป็น page change (`04-regression-test.md:29-31`) แม้ test harness จะไม่สามารถ monkey-patch `window.fetch` เพื่อนับ request โดยตรงได้ (`04-regression-test.md:35-45`)

## Findings รวมและ Root Cause

### F-01 High: สัญญา timezone ไม่เป็นหนึ่งเดียว

**อาการ:** ณ เวลาไทย 14:26 รายการครบกำหนด 13:00 และ 14:24 ถูกหน้า Reminders จัดเป็น overdue แต่ Dashboard/API รายงาน overdue = 0 และจัด urgency เป็น `soon` (`03-filter-sort-test.md:71-98`)

**สาเหตุที่น่าจะเป็น:** ข้อมูลจาก `datetime-local` ถูกเก็บเป็น ISO แบบไม่มี timezone และ server สร้าง timestamp ด้วย `datetime.now()` แบบ naive (`apps/filter_sort/app.py:21-22`) แต่ SQL เปรียบเทียบกับ SQLite `datetime('now')` ซึ่งเป็น UTC (`apps/filter_sort/app.py:224,235,277-287,387`) ขณะที่ browser เปรียบเทียบด้วย `Date.now()` (`apps/filter_sort/static/app.js:166-182`) จึงมีฐานเวลาต่างกัน 7 ชั่วโมง

**ความเสี่ยงต่อเจตนาผู้ใช้:** สูง เพราะ Dashboard เป็นจุดสรุปงานเร่งด่วน ตัวเลขที่ต่ำกว่าความจริงอาจทำให้พลาดติดตามลูกค้า และหน้า Dashboard/Reminders ให้คำตอบคนละชุดแม้ refresh จากข้อมูลเดียวกัน

### F-02 Medium: Search predicate แยกกันสองชุด

**อาการ:** ตาราง Customers ค้นหา `086-000-1234` ไม่พบ แต่ sidebar พบลูกค้าคนเดียวกัน (`03-filter-sort-test.md:55-69`)

**สาเหตุที่ยืนยันจากโค้ด:** table ใช้ `[name, company, email]` (`apps/filter_sort/static/app.js:218-226`) ส่วน sidebar ใช้ `[name, company, email, phone]` (`apps/filter_sort/static/app.js:302-308`)

**ความเสี่ยงต่อเจตนาผู้ใช้:** ปานกลาง ผู้ใช้ CRM มักมีเบอร์โทรเป็นข้อมูลค้นหาหลัก และความไม่สม่ำเสมอระหว่างสองพื้นที่ทำให้ดูเหมือนข้อมูลหาย

### W-01 Legacy `completed_at` ว่าง — finding เดียวที่ถูกรายงานสองชุด

`tasks.id=2` มี `status=done` แต่ `completed_at=NULL` ทั้ง CRUD และ filter/sort พบอาการเดียวกัน จึงต้องนับเป็น warning เดียว ไม่ใช่สอง defect (`02-crud-state-test.md:162-172`, `03-filter-sort-test.md:102-112`)

- Customer Detail แสดง `ดำเนินการเสร็จแล้วเมื่อ -`
- Reminders ใช้ `due_at` fallback แล้วติดป้าย `Completed` ซึ่งอาจสื่อว่า due time คือเวลาทำเสร็จจริง (`apps/filter_sort/static/app.js:515-536`)

Root cause คือ schema เพิ่ม `completed_at` ภายหลังแต่ไม่มี data migration/backfill ที่มีความหมายแน่นอน (`apps/filter_sort/app.py:78-80`) ไม่ใช่ความผิดของ mutation ใหม่ เพราะงานที่ mark complete ใหม่บันทึก `completed_at` ถูกต้อง

### D-01 `next_follow_up_at` อาจค้าง — ต้องยืนยันกติกา

เมื่อ mark reminder สุดท้ายเป็น done ค่า `customers.next_follow_up_at` ยังเป็น due เดิม เพราะ create task เขียนค่าลง customer (`apps/filter_sort/app.py:660-667`) แต่ update status แก้เฉพาะ task (`apps/filter_sort/app.py:669-683`) รายงาน CRUD พบพฤติกรรมนี้ที่ `02-crud-state-test.md:174-177`

ยังไม่ควรจัดเป็น defect จนกว่าจะยืนยันว่า field นี้เป็นค่าที่ผู้ใช้กรอกแยก หรือเป็น derived value ที่ต้องเท่ากับ pending reminder ถัดไป

### D-02 Toast หลัง mutation — ต้องยืนยันนโยบาย UX

Customer create/update/delete และ manual refresh มี toast แต่ add interaction, add reminder และ mark complete ไม่มี toast อย่างไรก็ตามทุก mutation refresh ทันทีและ UI แสดงผลใหม่ถูกต้อง จึงไม่ขัด requirement เรื่อง refresh (`apps/filter_sort/static/app.js:831-939`) ควรกำหนดนโยบายก่อนเปลี่ยนเพื่อหลีกเลี่ยง toast มากเกินจำเป็น

## Overlap และ Coverage

- `01-smoke-test.md` และ `02-crud-state-test.md` ยืนยัน refresh/manual refresh ซ้ำกันในระดับ smoke กับ end-to-end ถือเป็น corroboration ไม่ใช่ test count เพิ่ม
- `02-crud-state-test.md` และ `03-filter-sort-test.md` พบ legacy `completed_at` เดียวกัน ต้องรวมเป็น W-01 รายการเดียว
- ปัญหา timezone ส่งผลหลาย surface (Dashboard KPI, task summary, urgency, reminder ordering) แต่มี root cause เดียว จึงนับเป็น F-01 รายการเดียว
- `04-regression-test.md` ยืนยัน route/state findings เดิมเป็น PASS และไม่เพิ่ม defect ใหม่; การอ้าง mutation flow บางส่วนซ้ำกับ CRUD จึงเป็น corroboration ไม่ใช่ test case อิสระ (`04-regression-test.md:31,60-64`)
- การลบลูกค้าผ่าน UI พร้อม native confirm ยังไม่ได้ทดสอบ end-to-end; CRUD ยืนยัน API, cascade, route fallback และ source flow แล้ว จึงเป็น coverage gap ไม่ใช่ FAIL (`02-crud-state-test.md:145-160`, `04-regression-test.md:60-63`)
- Responsive ตรวจจาก CSS/DOM แต่ยังไม่มี screenshot comparison หลาย viewport จึงเป็น coverage warning ไม่ใช่ app defect (`04-regression-test.md:46-50`)
- ยังไม่ควรรวม PASS ทั้งสี่รายงานเป็นอัตราผ่านเดียว เพราะกรณีทดสอบมีส่วนซ้ำและมีระดับความละเอียดต่างกัน

## Candidate Improvement Plan

ลำดับนี้เป็นข้อเสนอเพื่อรออนุมัติหลังรายงานทดสอบครบ ไม่ได้อนุญาตให้แก้โค้ด:

1. **P0 — กำหนด timestamp contract เดียวทั้งระบบ**: แนะนำเก็บ/ส่ง timezone-aware ISO 8601 ใน UTC แล้วแปลงเป็น Asia/Bangkok เฉพาะตอนรับ `datetime-local` และตอนแสดงผล; migrate ค่า naive เดิมโดยตีความตาม timezone ที่ตกลงไว้ หลีกเลี่ยงการแก้เฉพาะเป็น `datetime('now','localtime')` เพราะยังขึ้นกับ timezone ของเครื่องรัน
2. **P0 — เพิ่ม automated boundary tests**: ก่อนเวลา, เท่ากับเวลา, หลังเวลา, ±24 ชั่วโมง, ก่อน/หลังเที่ยงคืน และ timezone offset เพื่อยืนยัน Dashboard KPI, urgency, Pending/All ให้ตอบตรงกัน
3. **P1 — รวม customer search field set**: ใช้ helper เดียวสำหรับ table/sidebar และรวม `phone`; เพิ่ม regression test สำหรับชื่อ บริษัท อีเมล โทรศัพท์ ตัวพิมพ์ และ status filter
4. **P1 — แก้ presentation/migration ของ legacy completion**: backfill เฉพาะเมื่อมีแหล่งเวลาที่เชื่อถือได้ มิฉะนั้นแสดง `ไม่ทราบเวลาที่เสร็จสิ้น` และห้ามนำ `due_at` ไปแสดงเสมือน completed time
5. **P1 — ตกลงนิยาม `next_follow_up_at`**: หากเป็น derived field ให้ recompute เป็น pending task ที่ใกล้ที่สุดหลัง create/complete/delete; หากเป็นข้อมูลนัดหมายอิสระ ให้เลิกผูกกับ task หรือระบุ contract ให้ชัด
6. **P2 — ตกลง toast policy**: กำหนดว่าการเปลี่ยนแปลงใดต้องมี toast โดยรักษา immediate refresh หลัง mutation ไว้เหมือนเดิม
7. **P2 — ปรับเอกสารและ regression suite**: แก้ README ที่ยังกล่าวถึง 15-second polling และเพิ่ม automated test ยืนยัน no polling, refresh on navigation/manual/mutation, request count ของ same-menu click, UI delete-confirm, direct route และ screenshot comparison หลาย viewport

## Acceptance Criteria หลักหลังปรับปรุง

- Dashboard, `/api/dashboard`, `/api/reminders` และหน้า Reminders ให้สถานะ overdue ตรงกันทุก boundary case
- Customer table และ sidebar ค้นหา phone ได้เหมือนกันโดยไม่ทำให้ status filter เสีย
- งาน done ทุกแถวไม่แสดง due time เป็น completed time; ข้อมูลที่ไม่ทราบต้องสื่อว่าไม่ทราบ
- ไม่เกิด request อัตโนมัติทุก 15 วินาที; เปลี่ยนหน้าผ่านเมนู, ปุ่ม Refresh และทุก mutation ยังคง refresh ตาม requirement
- Regression ของ route/state ต้องยังผ่านครบ และเพิ่มหลักฐาน automated สำหรับ request count, UI delete-confirm และ mobile visual coverage ก่อนรับรอง regression coverage อย่างเป็นทางการ

## เอกสารอ้างอิง

- `reports/00-baseline.md`
- `reports/01-smoke-test.md`
- `reports/02-crud-state-test.md`
- `reports/03-filter-sort-test.md`
- `reports/04-regression-test.md`
- Source copies: `apps/filter_sort/app.py`, `apps/filter_sort/static/app.js`, `apps/crud_state/app.py`, `apps/crud_state/static/app.js`
