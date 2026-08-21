# Smoke Test Report

วันที่ทดสอบ: 20 สิงหาคม 2569  
ชุดทดสอบ: 1 Smoke Test  
แอปที่ทดสอบ: สำเนาใน `apps/smoke` บน local server `http://127.0.0.1:8011`

## ผลสรุป

**PASS** Smoke test ผ่านทุกกรณีที่กำหนด ไม่พบ blocker ในการเปิดแอป, API หลัก, route, navigation หรือ manual refresh

## หลักฐานผลทดสอบ

| รายการ | ผล | หลักฐาน |
|---|---|---|
| API customers | PASS | `GET /api/customers` -> HTTP 200, `application/json`, 2,668 bytes |
| API dashboard | PASS | `GET /api/dashboard` -> HTTP 200, `application/json`, 3,288 bytes |
| API interactions | PASS | `GET /api/interactions` -> HTTP 200, `application/json`, 2,676 bytes |
| API reminders | PASS | `GET /api/reminders` -> HTTP 200, `application/json`, 1,932 bytes |
| Static app | PASS | `GET /` -> HTTP 200, HTML 22,019 bytes |
| Build | PASS | UI แสดง `Build 20260819c`; ยืนยันที่ `static/app.js:19,1031-1032` |
| เมนูหลัก | PASS | พบ Dashboard, Customers, Contact Log, Reminders รวม 4 รายการ |
| Page sections | PASS | พบ `page-dashboard`, `page-customers`, `page-customer-detail`, `page-contact-log`, `page-reminders` รวม 5 sections |
| Direct detail route | PASS | เปิด `/#customer-detail/1` แล้ว URL คงอยู่, แสดง `page-customer-detail`, ชื่อลูกค้า `นฤมล แซ่ตั้ง` และมีปุ่ม Refresh |
| Menu navigation | PASS | คลิกเมนูทั้ง 4 รายการแล้ว hash/section เปลี่ยนเป็น `#customers`, `#contact-log`, `#reminders`, `#dashboard` ตามลำดับ |
| Refresh on menu change | PASS | ยืนยันจากการคลิกเมนูและผลข้อมูล/section ใหม่; source handler อยู่ที่ `static/app.js:773-776`, hash handler เรียก `refreshAll()` ที่ `static/app.js:779-795` |
| Manual Refresh | PASS | พบและคลิกได้ครบ 5 จุด: Dashboard, Customers, Customer Detail, Contact Log, Reminders; ทุกจุดแสดง toast `อัปเดตล่าสุดแล้ว` |
| ไม่มี polling 15 วินาที | PASS | ไม่พบ `setInterval(` ใน `static/app.js`; มีเพียง `setTimeout` สำหรับ lifecycle ของ toast ที่ `static/app.js:95-100` |

## WARN / ข้อจำกัด

- การตรวจ network ซ้ำอัตโนมัติใช้หลักฐานจาก source และการนำทางจริงใน browser เป็นหลัก เนื่องจาก server handler ของแอปปิด access log (`static/app.py`/handler `log_message` ไม่แสดง request log) จึงไม่สามารถนับ request ใน network log ได้โดยตรง
- การทดสอบนี้ใช้ฐานข้อมูลสำเนาแยกใน `apps/smoke/data/crm.db`; ไม่มีการแก้ไข app ต้นฉบับ
- ในการคลิก Refresh ต่อเนื่องเร็ว ๆ toast สามารถสะสมหลายรายการใน `#toastStack` ได้ตามการออกแบบ toast stack ไม่ถือเป็น smoke failure

## FAIL

ไม่พบ

