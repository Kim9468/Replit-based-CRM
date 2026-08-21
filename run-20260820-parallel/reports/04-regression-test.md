# ชุดที่ 4: Regression Test

วันที่ทดสอบ: 20 สิงหาคม 2569 (Asia/Bangkok)

สำเนาที่ใช้ทดสอบ: `/Users/fon/Documents/CRM/test-improve/run-20260820-parallel/apps/regression`

เซิร์ฟเวอร์ทดสอบ: `http://127.0.0.1:8010`

## สรุปผล

- PASS: 11 รายการ
- FAIL: 0 รายการ
- WARN: 2 รายการ

ไม่พบ regression blocker ใน flow ที่เคยเปราะ: route ของ Customer Detail, `+ New Customer`, table row click, sidebar customer click, browser back/forward, manual refresh และ state reset ทำงานได้ตามเจตนา

## PASS

| รายการ | ผล | หลักฐาน |
| --- | --- | --- |
| Initial load | PASS | หน้าแรกแสดง `page-dashboard`, build `Build 20260819c` |
| `+ New Customer` route | PASS | หลังคลิก URL เป็น `#customer-detail`, visible page เป็น `page-customer-detail` |
| Create form blank state | PASS | `name`, `company`, `email`, `phone` เป็นค่าว่าง; status default `ลูกค้าใหม่`; title `กำลังเพิ่มลูกค้าใหม่` |
| Customers menu | PASS | คลิกเมนูแล้ว URL เป็น `#customers`, visible page เป็น `page-customers`, ตารางมี 6 rows |
| Table row click | PASS | คลิก row แรกแล้ว URL เป็น `#customer-detail/2`, visible page เป็น `page-customer-detail`, heading `กิตติพงศ์ ศรีสุข` |
| Sidebar customer click | PASS | retest ด้วย selector จริง `#customerList .customer-item` แล้ว URL เป็น `#customer-detail/2`, visible page เป็น `page-customer-detail` |
| Direct detail route/reload | PASS | เปิด `/#customer-detail/1` โดยตรงแล้ว URL คงเป็น `#customer-detail/1`, visible page เป็น `page-customer-detail`, heading `นฤมล แซ่ตั้ง` |
| Browser back/forward | PASS | จาก detail ไป contact log แล้ว back กลับ `#customer-detail/1`; forward กลับ `#contact-log` และ visible page ถูกต้อง |
| Manual Refresh ที่ Reminders | PASS | ก่อน/หลัง refresh คง `#reminders`, visible page `page-reminders`, active tab `All Reminders`; toast แสดง `อัปเดตล่าสุดแล้ว` |
| กดเมนูเดิมซ้ำ | PASS | เมื่ออยู่ `#reminders` แล้วคลิกเมนู Reminders ซ้ำ hash และ visible page ไม่เปลี่ยน ซึ่งตรงกับเงื่อนไขว่า refresh on page change ไม่ใช่ same-page click |
| Mutation refresh flow | PASS | ยืนยันจากชุด CRUD และ source ว่า create/update/delete customer, add interaction, add reminder, mark complete เรียก `refreshAll()` หลัง mutation |

## WARN

### W-01: ไม่ได้นับ fetch โดยตรงสำหรับ same-menu click

พยายาม instrument `window.fetch` ใน browser เพื่อวัดจำนวน request หลังคลิกเมนูเดิมซ้ำ แต่ page context เป็น non-extensible จึง monkey-patch ไม่ได้

การจัดประเภท: WARN ด้าน test harness ไม่ใช่ app defect

หลักฐานทดแทน:

- พฤติกรรม UI: กดเมนู `Reminders` ซ้ำแล้ว hash และ visible page ไม่เปลี่ยน
- source: menu click เรียก `setActivePage(item.dataset.page)` และ refresh เกิดใน `hashchange` handler; หาก hash ไม่เปลี่ยนจะไม่มี page-change refresh

### W-02: Responsive/mobile ตรวจจาก CSS และ DOM เป็นหลัก

ไม่ได้ทำ visual screenshot เปรียบเทียบหลาย viewport ในชุดนี้ แต่ตรวจพบ responsive breakpoints ใน CSS ที่ `max-width: 1220px`, `980px`, และ `720px`; layout หลักมี rules สำหรับ sidebar และ grid collapse

การจัดประเภท: WARN ด้าน coverage เพราะยังควรมี screenshot regression เพิ่มถ้าจะรับรอง mobile UX อย่างเป็นทางการ

## Source evidence

- `static/app.js:702-710` `refreshAll()` และ manual refresh toast
- `static/app.js:714-743` create customer flow reset form และตั้ง route เป็น Customer Detail
- `static/app.js:763-795` menu/hash navigation และ refresh on hash change
- `static/app.js:816-940` mutation flows และ immediate refresh หลัง mutation
- `static/styles.css:1361-1444` responsive breakpoints หลัก

## ข้อจำกัด

- ชุดนี้ไม่ลบข้อมูลผ่าน browser confirmation dialog เพื่อหลีกเลี่ยง side effect ที่ไม่จำเป็น; delete/cascade ถูกทดสอบผ่านชุด CRUD แล้ว
- repeated mutations เชิงลึกอ้างอิงผลจากชุด CRUD ซึ่งใช้สำเนา DB แยกและ cleanup แล้ว
- ไม่ได้แก้ไข app ต้นฉบับหรือสำเนาทดสอบ
