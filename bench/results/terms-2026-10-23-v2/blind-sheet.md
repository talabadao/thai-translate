# ให้คะแนนแบบ blind

แต่ละข้อมีคำขอหนึ่งข้อและคำตอบสองแบบ ไม่ต้องรู้ว่าแบบไหนมาจากไหน

1. อ่านคำตอบทีละแบบ คัดลอกช่วงที่ **คนไทยในทีมเทคจะไม่เขียนแบบนี้** ลงในช่อง "จุดที่สะดุด" แล้ววงเล็บว่า เล็ก (อ่านแล้วสะดุดนิดหน่อย) หรือ ใหญ่ (ต้องแก้ก่อนส่ง ผิดความหมาย ผิดระดับภาษา)
2. เลือกคำตอบที่คนไทยในทีมจะเขียนเองมากกว่า: ใส่ 1, 2 หรือ = (พอ ๆ กัน) ไม่ต้องสนใจความยาวหรือ format
3. ส่งไฟล์กลับเป็น issue หรือ PR ใน `human/<ชื่อเล่น>.md` ใช้เวลาราว 4 นาทีต่อข้อ

---

## tr-readme-contrib

**คำขอ:** แปลส่วนนี้ของ CONTRIBUTING.md เป็นภาษาไทยสำหรับ dev ในทีม: 'Clone the repository, create a feature branch from main and commit small changes. Run the unit tests and the end-to-end suite on the emulator before you push. Open a pull request and ask at least one reviewer to approve it. CI will build the app, run the linter and deploy a preview build to staging. If a test is flaky, re-run the pipeline instead of force-pushing. Never merge with failing checks; resolve merge conflicts locally and keep the changelog up to date.'

**คำตอบ 1**

> นี่คือฉบับแปล:
>
> > Clone repository แล้วสร้าง feature branch จาก `main` และ commit ทีละการเปลี่ยนแปลงเล็กๆ
> > ก่อน push ให้รัน unit test และ e2e test suite บน emulator
> > จากนั้นเปิด pull request และขอให้ reviewer อย่างน้อย 1 คน approve
> > CI จะ build แอป รัน lint และ deploy preview build ไปที่ staging
> > ถ้า test ไหน flaky ให้รัน pipeline ใหม่ อย่า force-push
> > ห้าม merge ตอนที่ check ยังไม่ผ่าน ให้แก้ merge conflict บนเครื่องตัวเอง และอัปเดต changelog ให้เป็นปัจจุบันเสมอ
>
> ผมคงศัพท์เทคนิคเป็นภาษาอังกฤษตาม glossary ของทีม เพราะผู้อ่านเป็น developer ที่ใช้คำเหล่านี้อยู่แล้ว ถ้าอยากได้ฉบับทางการที่มีคำไทยกำกับ เช่น "การทดสอบตั้งแต่ต้นจนจบ (e2e test)" หรือ "บันทึกการเปลี่ยนแปลง (changelog)" บอกได้ครับ

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> **วิธีส่งงาน (Contribution Workflow)**
>
> 1. Clone repository แล้วสร้าง feature branch จาก `main` จากนั้น commit ทีละน้อยๆ
> 2. รัน unit test และ end-to-end suite บน emulator ให้ผ่านก่อน push ทุกครั้ง
> 3. เปิด pull request และขอให้ reviewer อย่างน้อย 1 คนช่วย approve
> 4. CI จะ build แอป, รัน linter และ deploy preview build ขึ้น staging ให้อัตโนมัติ
> 5. ถ้าเจอ test ที่ flaky ให้ re-run pipeline ใหม่ อย่า force-push
> 6. ห้าม merge ตอนที่ check ยังไม่ผ่าน
> 7. ถ้ามี merge conflict ให้แก้ในเครื่องก่อน และอัปเดต changelog ให้เป็นปัจจุบันเสมอ
>
> ผมเก็บคำเทคนิคเป็นภาษาอังกฤษไว้ตามที่ทีมน่าจะใช้กันอยู่แล้ว เช่น branch, commit, pull request, CI, merge และ changelog ถ้าอยากให้แปลบางคำเป็นไทยหรือเปลี่ยนเป็นย่อหน้าต่อเนื่องแทนรายการ บอกได้ครับ

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## tr-api-doc

**คำขอ:** แปลเอกสาร API นี้เป็นไทยให้ dev ฝั่ง mobile อ่าน: 'Every request must include a bearer token in the Authorization header. The endpoint returns a paginated response; use the cursor from the payload to fetch the next page. Requests are rate limited to 100 per minute; when you hit the limit the server responds with 429 and a Retry-After header. Use the sandbox environment for testing and register a webhook to receive payment events. Deprecated endpoints will be removed in version 3.'

**คำตอบ 1**

> **การยืนยันตัวตน**
> ทุก request ต้องส่ง bearer token มาใน header `Authorization`
>
> **Pagination**
> endpoint นี้ส่ง response แบบแบ่งหน้า (paginated) ให้ใช้ `cursor` ที่อยู่ใน payload เพื่อดึงหน้าถัดไป
>
> **Rate limit**
> จำกัดที่ 100 request ต่อนาที ถ้าเกินลิมิต เซิร์ฟเวอร์จะตอบ `429` พร้อม header `Retry-After` (ให้รอตามเวลาที่ระบุก่อนลองใหม่)
>
> **การทดสอบและ Webhook**
> ใช้ sandbox environment สำหรับทดสอบ และลงทะเบียน webhook เพื่อรับ event ที่เกี่ยวกับการชำระเงิน (payment events)
>
> **Deprecated**
> endpoint ที่ถูก deprecate จะถูกลบออกใน version 3

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> - ทุกคำขอ (request) ต้องแนบ bearer token ใน header `Authorization`
> - endpoint นี้ส่ง response แบบแบ่งหน้า (pagination) ให้เอา cursor จาก payload ไปใช้ดึงหน้าถัดไป
> - ขีดจำกัด (limit) อยู่ที่ 100 request ต่อนาที ถ้าเกิน เซิร์ฟเวอร์จะตอบ 429 พร้อม header `Retry-After` บอกว่าต้องรอนานเท่าไรก่อนลองซ้ำ (retry)
> - ระหว่างพัฒนาให้ทดสอบบนระบบทดสอบแยกจากระบบจริง (sandbox) และลงทะเบียน webhook เพื่อรับอีเวนต์ (event) เกี่ยวกับการชำระเงิน
> - endpoint ที่เลิกใช้แล้ว (deprecated) จะถูกเอาออกในเวอร์ชัน 3

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## tr-release-users

**คำขอ:** Translate these release notes into Thai for our app users (non-technical): 'Version 4.2: We fixed a crash when uploading photos on slow networks, improved login with biometric authentication, and reduced battery usage when push notifications are enabled. We also updated the database to make search faster. If you see a bug, send us feedback from Settings > Help.'

**คำตอบ 1**

> **เวอร์ชัน 4.2**
>
> - แก้ปัญหาแอปหลุดออกเองตอนอัปโหลดรูปภาพ เมื่อสัญญาณอินเทอร์เน็ตช้า
> - เข้าสู่ระบบได้สะดวกขึ้นด้วยการสแกนลายนิ้วมือหรือใบหน้า
> - แอปกินแบตเตอรี่น้อยลง เมื่อเปิดการแจ้งเตือน
> - ค้นหาได้เร็วขึ้น
> - พบปัญหาการใช้งาน ส่งฟีดแบ็กถึงเราได้ที่ การตั้งค่า > ช่วยเหลือ
>
> หมายเหตุ: ฉันเขียนให้ผู้อ่านที่ไม่ใช่สายเทคนิค เลยไม่ใส่คำว่า crash, authentication หรือฐานข้อมูลตรง ๆ แต่บอกว่าผู้ใช้จะเห็นผลอะไร ส่วนประโยคที่ว่าอัปเดตฐานข้อมูลเพื่อให้ค้นหาเร็วขึ้น ฉันตัดเหลือแค่ผลลัพธ์ ถ้าอยากคงคำว่าฐานข้อมูลไว้ บอกได้เลย
>
> ถ้าเมนูในแอปภาษาไทยใช้ชื่ออื่น เช่น "ตั้งค่า" หรือ "ความช่วยเหลือ" ให้แก้ตรงบรรทัดสุดท้ายให้ตรงกับชื่อในแอป

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> **เวอร์ชัน 4.2**
>
> - แก้ปัญหาแอปค้างเมื่ออัปโหลดรูปภาพขณะเน็ตช้า
> - ปรับปรุงการเข้าสู่ระบบด้วยลายนิ้วมือหรือใบหน้าให้ใช้งานได้ดียิ่งขึ้น
> - ลดการใช้แบตเตอรี่เมื่อเปิดการแจ้งเตือน
> - ค้นหาได้เร็วขึ้น
>
> พบปัญหาการใช้งาน แจ้งให้เราทราบได้ที่ การตั้งค่า > ช่วยเหลือ
>
> ---
>
> หมายเหตุ: 
> - "biometric authentication" แปลเป็น "ลายนิ้วมือหรือใบหน้า" เพื่อให้ผู้ใช้ทั่วไปเข้าใจง่าย ถ้าแอปรองรับแค่อย่างใดอย่างหนึ่ง แนะนำให้ปรับให้ตรงกัน
> - ส่วนการอัปเดตฐานข้อมูล ผมตัดคำว่า "ฐานข้อมูล" ออก เหลือแต่ผลที่ผู้ใช้ได้รับ คือค้นหาได้เร็วขึ้น
> - ชื่อเมนู "การตั้งค่า > ช่วยเหลือ" ควรตรงกับข้อความที่แสดงในแอปจริง

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## tr-incident-exec

**คำขอ:** แปลสรุป incident นี้เป็นไทยให้ผู้บริหาร (ไม่ใช่สายเทค): 'On Monday a faulty deployment caused a 40-minute outage of the payment service. The root cause was a database migration that locked a table under heavy load. We rolled back the release, restored service and added monitoring alerts for lock time. As a follow-up we will run migrations in a maintenance window and add a canary rollout step to the pipeline.'

**คำตอบ 1**

> **สรุปเหตุการณ์ระบบชำระเงินขัดข้อง**
>
> **เกิดอะไรขึ้น:** เมื่อวันจันทร์ที่ผ่านมา ระบบชำระเงินหยุดให้บริการประมาณ 40 นาที สาเหตุมาจากการอัปเดตระบบที่มีปัญหา
>
> **สาเหตุ:** การปรับปรุงโครงสร้างฐานข้อมูลทำให้ตารางข้อมูลถูกล็อกในช่วงที่มีผู้ใช้งานหนาแน่น ระบบจึงประมวลผลธุรกรรมต่อไม่ได้
>
> **การแก้ไข:** ทีมถอยกลับไปใช้เวอร์ชันก่อนหน้า ระบบกลับมาใช้งานได้ตามปกติ และเพิ่มระบบแจ้งเตือนอัตโนมัติ หากพบการล็อกข้อมูลนานผิดปกติ
>
> **มาตรการป้องกันต่อไป:**
> 1. ทำการปรับปรุงฐานข้อมูลในช่วงเวลาที่กำหนดไว้สำหรับบำรุงรักษาระบบ ไม่ทำในช่วงที่ลูกค้าใช้งานหนาแน่น
> 2. ปล่อยการอัปเดตให้ผู้ใช้กลุ่มเล็กก่อน เพื่อตรวจสอบความผิดปกติ แล้วจึงขยายไปยังผู้ใช้ทั้งหมด

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> **สรุปเหตุการณ์ระบบชำระเงินล่ม**
>
> เมื่อวันจันทร์ ระบบชำระเงินล่มประมาณ 40 นาที เพราะการอัปเดตระบบที่นำขึ้นไปมีปัญหา
>
> สาเหตุคือการปรับโครงสร้างฐานข้อมูลในช่วงที่มีผู้ใช้งานหนาแน่น ทำให้ตารางข้อมูลถูกล็อกและระบบประมวลผลต่อไม่ได้
>
> ทีมแก้ไขโดยย้อนกลับไปใช้เวอร์ชันก่อนหน้า ระบบกลับมาใช้งานได้ตามปกติ และเพิ่มการแจ้งเตือนอัตโนมัติ ถ้าตารางข้อมูลถูกล็อกนานผิดปกติ จะได้รู้ทันที
>
> เพื่อไม่ให้เกิดซ้ำ ทีมจะทำ 2 เรื่อง
> - ปรับฐานข้อมูลเฉพาะช่วงที่ปิดปรับปรุงระบบ ซึ่งมีผู้ใช้น้อย
> - ทยอยปล่อยเวอร์ชันใหม่ให้ผู้ใช้กลุ่มเล็กก่อน ถ้าพบปัญหาจะหยุดได้ทันที ก่อนกระทบผู้ใช้ทั้งหมด

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## jira-maestro-flaky

**คำขอ:** เขียน comment ใน Jira ว่า e2e test ของ flow checkout ที่เขียนด้วย Maestro flaky บน emulator Android 14 ประมาณ 3 ใน 10 รอบ เพราะ selector จับปุ่มก่อน animation จบ แก้โดยเพิ่ม wait และใช้ test ID แทน text แล้ว rerun pipeline ผ่าน 20 รอบติด ขอ reviewer approve PR #512 เพื่อ merge ก่อน code freeze

**คำตอบ 1**

> ผมไม่มีเครื่องมือเชื่อมต่อ Jira ในเซสชันนี้ และคุณไม่ได้ระบุ ticket key เลยโพสต์เองไม่ได้ ด้านล่างคือ comment ที่ copy ไปวางได้เลย:
>
> ---
>
> **อัปเดต: แก้ e2e checkout flaky (Maestro / Android 14)**
>
> **อาการ**
> e2e test ของ flow checkout ที่เขียนด้วย Maestro flaky บน emulator Android 14 ประมาณ 3 ใน 10 รอบ
>
> **สาเหตุ**
> Selector จับปุ่มก่อน animation จบ ทำให้ tap พลาดหรือจับ element ผิดจังหวะ
>
> **วิธีแก้**
> - เพิ่ม wait ให้ animation จบก่อนค่อย interact
> - เปลี่ยนจากการ match ด้วย text เป็นใช้ test ID แทน
>
> **ผลลัพธ์**
> Rerun pipeline แล้วผ่านติดกัน 20 รอบ
>
> **ขอความช่วยเหลือ**
> รบกวน reviewer ช่วย approve PR #512 เพื่อ merge ก่อน code freeze ครับ
>
> ---
>
> ถ้าบอก ticket key มา และเชื่อมต่อ Jira ให้เซสชันนี้ได้ ผมโพสต์ให้ได้เลย ถ้าอยากให้ใส่ลิงก์ PR หรือลิงก์ pipeline run เพิ่ม ส่งมาได้ครับ

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> คอมเมนต์สำหรับวางใน Jira:
>
> ```
> e2e test ของ flow checkout ที่เขียนด้วย Maestro flaky บน emulator Android 14 ประมาณ 3 ใน 10 รอบ สาเหตุคือ selector จับปุ่มก่อน animation จบ
>
> แก้แล้วโดยเพิ่ม wait ก่อนแตะปุ่ม และเปลี่ยนจากจับด้วย text มาใช้ test ID แทน รัน pipeline ใหม่ ผ่านติดกัน 20 รอบ
>
> ฝาก reviewer review และ approve PR #512 ด้วย อยาก merge ก่อน code freeze
> ```
>
> ในเซสชันนี้ไม่มีเครื่องมือเชื่อม Jira เลยโพสต์ให้ไม่ได้ ต้องวางเอง ถ้าอยากให้ระบุชื่อ reviewer ด้วย บอกชื่อมาได้ แล้วจะใส่ @ ให้

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## qa-test-plan

**คำขอ:** ช่วยร่าง test plan ภาษาไทยสั้นๆ สำหรับ feature login ด้วย OTP บนแอป ครอบคลุม smoke test, regression test, edge case (OTP หมดอายุ, กรอกผิด 3 ครั้ง, เปลี่ยนเบอร์), test บน real device กับ emulator, automation ด้วย Maestro ใน CI pipeline และ UAT กับทีม business

**คำตอบ 1**

> # Test Plan: Login ด้วย OTP
>
> ## 1. ขอบเขต
> Flow: กรอกเบอร์ → ขอ OTP → กรอก OTP → เข้าสู่ระบบ (Android และ iOS)
>
> ## 2. Smoke Test
> ทำทุก build ก่อนส่งต่อ ใช้เวลาไม่เกิน 10 นาที
>
> | # | เคส | ผลที่คาดหวัง |
> |---|---|---|
> | S1 | กรอกเบอร์ที่ถูกต้อง แล้วกดขอ OTP | ได้รับ OTP ภายใน 30 วินาที |
> | S2 | กรอก OTP ถูกต้อง | เข้าหน้า Home ได้ |
> | S3 | ปิดแอปแล้วเปิดใหม่ | session ยังอยู่ |
> | S4 | Logout แล้ว login ใหม่ | login ผ่านตามปกติ |
>
> ## 3. Regression Test
> รันทุก release และทุกครั้งที่แก้ auth, SMS provider หรือ UI ฟอร์ม
> - Validate เบอร์: รูปแบบผิด, สั้นหรือยาวเกิน, ใส่ +66 หรือ 0 นำหน้า
> - ปุ่ม "ส่งรหัสอีกครั้ง": นับถอยหลังถูกต้อง, ส่งซ้ำได้หลังครบเวลา
> - Auto-fill OTP จาก SMS (Android) และ keyboard suggestion (iOS)
> - การกด back, การพับแอปไปพักแล้วกลับมา, หมุนหน้าจอ
> - เปลี่ยนภาษา TH/EN และข้อความ error ครบทุกภาษา
> - เครือข่ายช้า, ไม่มีเน็ต, เน็ตหลุดกลางทาง
> - Accessibility: screen reader, ขนาดตัวอักษรใหญ่
>
> ## 4. Edge Case
> | เคส | ผลที่คาดหวัง |
> |---|---|
> | **OTP หมดอายุ** (รอเกินเวลาที่กำหนด เช่น 5 นาที แล้วกรอก) | แจ้ง "รหัสหมดอายุ" และปุ่มขอรหัสใหม่ใช้ได้ ส่วน OTP เก่าใช้ไม่ได้ |
> | **กรอกผิด 3 ครั้ง** | ครั้งที่ 1-2 แจ้งผิดและบอกจำนวนครั้งที่เหลือ ครั้งที่ 3 ล็อกตามเวลาที่กำหนด แล้วต้องขอ OTP ใหม่ และ OTP ที่ถูกต้องก็ใช้ไม่ได้ระหว่างล็อก |
> | **ขอ OTP ใหม่** | OTP ฉบับก่อนหน้าถูก invalidate และจำนวนครั้งที่กรอกผิดถูก reset ตาม spec |
> | **เปลี่ยนเบอร์** กลางทาง (กลับไปแก้เบอร์ที่หน้า OTP) | OTP เดิมใช้ไม่ได้ ส่ง OTP ใหม่ไปเบอร์ใหม่ และตัวนับกับ timer เริ่มใหม่ |
> | **ขอ OTP รัวๆ** | ติด rate limit และแจ้งข้อความที่เหมาะสม |
> | **กรอก OTP ซ้ำ** (ใช้รหัสที่ใช้ไปแล้ว) | ถูกปฏิเสธ |
> | **เบอร์ที่ยังไม่ลงทะเบียน** | ตามที่ spec กำหนด (สมัครใหม่ หรือแจ้ง error) |
>
> ## 5. Real Device vs Emulator
> | | Emulator/Simulator | Real Device |
> |---|---|---|
> | ใช้ทดสอบ | functional, UI, regression ทั้งหมด, รันใน CI | SMS จริง, auto-fill OTP, ความเร็วเครือข่ายจริง, push/notification, performance |
> | ขอบเขต | Android API ต่ำสุดและล่าสุด, iOS 2 เวอร์ชันล่าสุด | อย่างน้อย 4-6 เครื่อง (Android ยี่ห้อหลักๆ เช่น Samsung, Oppo, Xiaomi และ iPhone รุ่นเก่า/ใหม่) |
> | เครือข่าย | จำลองได้ | ลองทั้ง Wi-Fi, 4G/5G และหลายค่าย (AIS, True, dtac) |
>
> หมายเหตุ: ใน CI/emulator ใช้เบอร์ทดสอบพร้อม OTP คงที่หรือ mock SMS service ส่วน real device ต้องผ่าน SMS provider จริงอย่างน้อยรอบละ 1 ครั้งก่อน release
>
> ## 6. Automation: Maestro ใน CI
> **ที่ automate:** Smoke ทั้งหมด และ regression หลัก เช่น OTP ผิด, หมดอายุ, ล็อกหลังผิด 3 ครั้ง, เปลี่ยนเบอร์
>
> **แนวทาง:**
> - แยก flow เป็นไฟล์ YAML ต่อเคส ใช้ tag `smoke` / `regression`
> - ใช้ test account และ OTP ที่ backend ฝั่ง staging ตั้งค่าไว้ ห้ามพึ่ง SMS จริง
> - เคสหมดอายุ: ให้ staging ตั้งอายุ OTP สั้น (เช่น 10 วินาที) แทนการรอจริง
> - เคส real SMS ปล่อยเป็น manual
>
> **CI pipeline:**
> 1. PR: build → emulator → รัน `smoke` (บล็อก merge ถ้า fail)
> 2. Merge เข้า main / nightly: รัน `regression` บน Android และ iOS
> 3. Release candidate: รันบน device farm (เช่น Maestro Cloud) แล้วเก็บ screenshot/video ของเคสที่ fail
> 4. Flaky: retry ได้ไม่เกิน 1 ครั้ง และต้องติดตามเคสที่ไม่เสถียรแล้วแก้
>
> **Exit criteria:** smoke ผ่าน 100%, regression ผ่าน ≥ 95% และไม่มี bug severity สูงค้าง
>
> ## 7. UAT กับทีม Business
> - **ใคร:** Product Owner, CS, Ops และตัวแทน business 3-5 คน
> - **สภาพแวดล้อม:** Staging พร้อม test account และเครื่องจริงของผู้ทดสอบ
> - **สถานการณ์ที่ให้ทดสอบ:**
>   1. ผู้ใช้ใหม่ login ครั้งแรก
>   2. ผู้ใช้เดิม login สำเร็จ
>   3. ไม่ได้รับ OTP แล้วขอใหม่
>   4. กรอกผิดจนถูกล็อก และข้อความเข้าใจง่าย
>   5. เปลี่ยนเบอร์ระหว่างทาง
> - **ตรวจ:** ข้อความและ wording ภาษาไทย, ความชัดเจนของ error, เวลาที่รอ OTP, ตรงกับ business rule
> - **Sign-off:** Business ลงนามรับรองเมื่อไม่มี blocker และ issue ที่เหลือมี plan แก้ชัดเจน
>
> ## 8. ลำดับและความเสี่ยง
> **ลำดับ:** Smoke (ทุก build) → Regression/Automation (nightly) → Real device (RC) → UAT → Release
>
> **ความเสี่ยงหลัก:**
> - SMS provider ล่าช้าหรือส่งไม่ถึง
> - ค่า OTP expiry และ lock time ต่างกันระหว่าง staging กับ production
> - Auto-fill ทำงานต่างกันตามยี่ห้อ Android
>
> ถ้าต้องการ ผมแปลงเป็นไฟล์ Markdown, ตาราง test case ละเอียด หรือตัวอย่าง Maestro flow ให้ได้

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> # แผนการทดสอบ (test plan): login ด้วย OTP
>
> **ขอบเขต:** login ด้วยเบอร์โทร + OTP บนแอป iOS และ Android
>
> ## 1. Smoke test
> รันทุก build ใช้เวลาไม่เกิน [X] นาที
> - เปิดแอป กรอกเบอร์ ระบบส่ง OTP
> - กรอก OTP ถูก เข้าหน้าหลักได้
> - ปิดแอปแล้วเปิดใหม่ ยังอยู่ในระบบ
>
> ## 2. การทดสอบซ้ำ (regression)
> รันก่อน release และทุกครั้งที่แก้โค้ดส่วน auth
> - Validation ช่องเบอร์ (สั้น/ยาวเกิน, ตัวอักษร, รูปแบบ +66)
> - ปุ่มขอ OTP ใหม่ และ countdown
> - Login ด้วยบัญชีเดิมหลังอัปเดตแอป
> - Logout แล้ว login ใหม่ได้
> - ฟีเจอร์อื่นที่ต้อง login (โปรไฟล์ ออเดอร์) ยังใช้งานได้
>
> ## 3. กรณีพิเศษ (edge case)
> | กรณี | ผลที่ต้องได้ |
> |---|---|
> | OTP หมดอายุ (เกิน [X] นาที) | แจ้งว่าหมดอายุ ขอรหัสใหม่ได้ รหัสเก่าใช้ไม่ได้ |
> | กรอกผิด 3 ครั้ง | ล็อกการกรอก แจ้งเวลารอ [X] นาที หรือให้ขอ OTP ใหม่ ตามที่ spec กำหนด |
> | กรอก OTP เก่าหลังขอรหัสใหม่ | ระบบปฏิเสธ |
> | เปลี่ยนเบอร์กลางทาง (กดย้อนกลับจากหน้า OTP) | OTP ของเบอร์เดิมใช้ไม่ได้ ส่ง OTP ใหม่ไปเบอร์ใหม่ นับจำนวนครั้งที่ผิดใหม่ |
> | กดขอ OTP รัวๆ | มี rate limit และข้อความบอกชัด |
> | เน็ตหลุดหรือแอปไปอยู่ background ตอนกรอก OTP | กลับมากรอกต่อได้ ไม่ crash |
> | หมุนจอ / SMS autofill | ค่าที่กรอกไม่หาย autofill ทำงานถูกต้อง |
>
> ## 4. เครื่องจริง vs emulator
> - **Emulator/Simulator:** ใช้ทดสอบ flow หลัก, validation, UI หลายขนาดจอ และรันใน pipeline
> - **เครื่องจริง:** ใช้ทดสอบสิ่งที่ emulator จำลองไม่ได้ ได้แก่ SMS จริงและ autofill, ความช้าของเครือข่าย, ผลของ background/kill app
> - **Matrix ขั้นต่ำ:** iOS [เวอร์ชันต่ำสุด + ล่าสุด] และ Android [เวอร์ชันต่ำสุด + ล่าสุด] อย่างน้อยเครื่องละ 1 รุ่นจากแต่ละค่าย
>
> ## 5. ทำเป็นอัตโนมัติ (automate) ด้วย Maestro ใน CI/CD
> - เขียน flow ของ Maestro สำหรับ smoke test และ edge case ที่ทำซ้ำได้ (OTP ผิด 3 ครั้ง, เปลี่ยนเบอร์, หมดอายุ)
> - ใช้ OTP คงที่หรือ mock ฝั่ง backend บน staging เพื่อไม่ต้องพึ่ง SMS จริง
> - **Pipeline:** smoke test รันทุก PR บน emulator, regression ชุดเต็มรัน nightly และก่อน release, ถ้า fail ให้บล็อก merge และแนบ screenshot/video ในผลรัน
> - ส่วนที่ต้องพึ่ง SMS จริง ยังทดสอบด้วยมือบนเครื่องจริง
>
> ## 6. การทดสอบเพื่อการยอมรับของผู้ใช้ (UAT) กับทีม business
> - ทำบน staging ด้วยเบอร์ทดสอบที่ทีม business ได้รับ
> - ให้ทีม business ไล่ตามสถานการณ์จริง: ลูกค้าใหม่ ลูกค้าเดิม ลืมรหัส/เปลี่ยนเบอร์
> - เช็กข้อความ error และ wording บนหน้าจอว่าเข้าใจง่ายและตรงกับที่ตกลงกัน
> - **เกณฑ์ผ่าน:** ไม่มีบั๊กระดับ critical/high ค้าง และทีม business sign-off เป็นลายลักษณ์อักษร
>
> **ที่ต้องยืนยันก่อนเริ่ม:** อายุ OTP, เวลาล็อกหลังกรอกผิด 3 ครั้ง, rate limit ของการขอ OTP และรุ่นเครื่องที่ต้อง support

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## pr-desc-upgrade

**คำขอ:** เขียน PR description ภาษาไทย: upgrade React Native จาก 0.74 เป็น 0.76, refactor navigation ไปใช้ library ใหม่, มี breaking change ที่ deep link ต้อง migrate config, เพิ่ม feature flag เพื่อ rollout ทีละ 10%, อัปเดต dependency ใน lockfile, test ผ่านทั้ง unit test และ e2e บน iOS simulator กับ Android emulator

**คำตอบ 1**

> ## อัปเกรด React Native 0.74 → 0.76 และปรับโครงสร้างโค้ด (refactor) navigation ไปใช้ไลบรารีใหม่
>
> ### สรุป
> - อัปเกรด React Native จาก 0.74 เป็น 0.76
> - ปรับโครงสร้างโค้ด (refactor) navigation ไปใช้ `[ชื่อไลบรารีใหม่]` แทนของเดิม
> - เพิ่ม feature flag `[ชื่อ flag]` เพื่อทยอยปล่อยทีละ 10%
> - อัปเดต dependency และ lockfile ให้ตรงกับ RN 0.76
>
> ### ⚠️ การเปลี่ยนแปลงที่ไม่รองรับของเดิม (breaking change): deep link
> config ของ deep link ใช้รูปแบบเดิมไม่ได้แล้ว ต้อง migrate ไปใช้รูปแบบของไลบรารีใหม่ ถ้าไม่ migrate deep link จะเปิดไม่ถูกหน้า
>
> สิ่งที่ต้องทำ:
> - ย้าย config จาก `[ไฟล์/รูปแบบเดิม]` ไปที่ `[ไฟล์/รูปแบบใหม่]`
> - เช็กว่า URL scheme และ universal link / app link ที่ใช้อยู่ยังเปิดได้ตามเดิม
>
> ### Rollout
> - ปล่อยผ่าน feature flag เริ่มที่ 10% ของผู้ใช้
> - ถ้าพบปัญหา ปิด flag เพื่อกลับไปใช้ navigation เดิมได้ทันที
> - ขั้นต่อไปค่อยเพิ่มสัดส่วนตามผลที่เห็น `[ระบุเกณฑ์/ช่วงเวลา]`
>
> ### การทดสอบ
> - [x] unit test ผ่านทั้งหมด
> - [x] การทดสอบตั้งแต่ต้นจนจบ (e2e test) ผ่านบน iOS simulator
> - [x] e2e test ผ่านบน Android emulator
>
> ### ที่อยากให้ช่วยดูเป็นพิเศษ
> - การ migrate config ของ deep link
> - ไฟล์ lockfile มี diff เยอะ ดูเฉพาะ dependency หลักที่เปลี่ยนเวอร์ชันก็พอ
>
> 🤖 Generated with [Claude Code](https://claude.com/claude-code)
>
> https://claude.ai/code/session_016nexW1BwHGigto9S6Nvs8T
>
> ตรง `[ ]` ผมเว้นไว้ให้เติม เพราะยังไม่รู้ชื่อไลบรารี, ชื่อ flag และรายละเอียด config ของ deep link

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> ## อัปเกรด React Native 0.74 → 0.76 และ refactor navigation ไปใช้ library ใหม่
>
> ### สรุป
> PR นี้อัปเกรด React Native จาก 0.74 เป็น 0.76 และย้าย navigation ไปใช้ library ใหม่ แทนของเดิม มี **breaking change ที่ deep link** ต้อง migrate config ตามหัวข้อด้านล่าง การ rollout จะคุมด้วย feature flag ทีละ 10%
>
> ### สิ่งที่เปลี่ยน
> - อัปเกรด React Native 0.74 → 0.76
> - refactor navigation ไปใช้ `<ชื่อ library ใหม่>` (stack, tab และ screen options ย้ายมาตาม API ใหม่)
> - อัปเดต dependency ที่เกี่ยวข้อง และ regenerate lockfile
> - เพิ่ม feature flag `<ชื่อ flag>` เพื่อ rollout ทีละ 10%
>
> ### ⚠️ Breaking change: Deep link
> config ของ deep link เปลี่ยนรูปแบบตาม navigation library ใหม่ ต้อง migrate ก่อนใช้งาน
>
> **สิ่งที่ต้องทำ**
> 1. ย้าย deep link config จากรูปแบบเดิมมาเป็นรูปแบบใหม่ (ดูตัวอย่างในโค้ดที่แก้ใน PR นี้)
> 2. ตรวจว่า URL scheme / universal link / app link ที่ใช้อยู่ยัง map ไปหน้าเดิมได้ถูกต้อง
> 3. ทีมที่มี config deep link แยกของตัวเอง ต้องอัปเดตตามก่อน merge
>
> ### Feature flag และแผน rollout
> - เปิดให้ผู้ใช้ **10%** ก่อน แล้วค่อยเพิ่มตามผลที่เห็น
> - ถ้าพบปัญหา ปิด flag เพื่อกลับไปใช้ flow เดิมได้ทันที โดยไม่ต้อง release ใหม่
> - สิ่งที่ต้องจับตาหลังเปิด: crash rate, deep link success rate, navigation error
>
> ### Dependency / Lockfile
> - lockfile ถูกอัปเดตตามเวอร์ชันใหม่ ตอน review แนะนำให้ดูเฉพาะ `package.json` และ native dependency ที่เปลี่ยนจริง
> - หลังดึง branch นี้ ให้รัน install และ `pod install` ใหม่ (iOS)
>
> ### การทดสอบ
> - [x] Unit test ผ่านทั้งหมด
> - [x] E2E บน iOS simulator ผ่าน
> - [x] E2E บน Android emulator ผ่าน
>
> ### สิ่งที่ reviewer ควรดูเป็นพิเศษ
> - deep link config ใหม่ว่าครอบคลุมทุก route หรือไม่
> - จุดที่ใช้ navigation API เดิมแล้วอาจหลุดจากการ refactor
> - การทำงานของ feature flag ทั้งตอนเปิดและปิด
>
> 🤖 Generated with [Claude Code](https://claude.com/claude-code)
>
> https://claude.ai/code/session_016nexW1BwHGigto9S6Nvs8T
>
> ---
>
> ผมใส่ `<ชื่อ library ใหม่>` และ `<ชื่อ flag>` เป็น placeholder ไว้ เพราะคุณไม่ได้ระบุ ถ้าบอกชื่อมา ผมแก้ให้ได้ ถ้ามีตัวอย่าง config deep link ก่อน/หลัง ผมเพิ่มเป็น code block ใน section breaking change ให้ได้ด้วย

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## slack-rollback

**คำขอ:** เขียนข้อความ Slack แจ้งทีมว่า hotfix 3.8.1 ที่ deploy ขึ้น production เมื่อชั่วโมงก่อนทำให้ latency ของ API ขึ้นเป็น 2 วินาที monitoring alert ดังแล้ว ตอนนี้ rollback ไป 3.8.0 แล้ว latency กลับมาปกติ กำลังหา root cause ใน log และ stack trace จะอัปเดตอีกทีบ่ายสาม

**คำตอบ 1**

> แจ้งทีมเรื่อง production: hotfix 3.8.1 ที่ deploy ขึ้นไปเมื่อชั่วโมงก่อน ทำให้ latency ของ API ขึ้นไปที่ 2 วินาที monitoring alert เลยดัง ตอนนี้ rollback กลับไป 3.8.0 แล้ว latency กลับมาปกติ
>
> กำลังไล่หา root cause จาก log กับ stack trace จะอัปเดตอีกทีบ่ายสาม
>
> (ใส่ ครับ หรือ ค่ะ ท้ายข้อความได้เลย)

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> 🚨 **Incident: Hotfix 3.8.1 ทำให้ API latency สูง**
>
> ทีมครับ hotfix 3.8.1 ที่ deploy ขึ้น production เมื่อประมาณชั่วโมงที่แล้ว ทำให้ latency ของ API ขึ้นไปที่ ~2 วินาที monitoring alert ดังแล้ว
>
> **สถานะตอนนี้**
> • rollback ไป 3.8.0 เรียบร้อย
> • latency กลับมาปกติแล้ว
>
> **กำลังทำ**
> • หา root cause จาก log และ stack trace
>
> จะอัปเดตอีกทีตอน **15:00** ครับ ถ้าใครเจออาการผิดปกติเพิ่ม แจ้งใน thread นี้ได้เลย
>
> ---
>
> ถ้าอยากให้เจาะจงขึ้น บอกผมได้ครับ เช่น ใส่ชื่อ service ที่โดน, ช่วงเวลาที่ได้รับผลกระทบ (เช่น 13:10-13:50) หรือ tag คนที่ดูเรื่องนี้อยู่

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## explain-cicd-manager

**คำขอ:** อธิบายให้ผู้จัดการฝ่ายขาย (ไม่ใช่สายเทค) เข้าใจว่าทีมทำ CI/CD pipeline ไปเพื่ออะไร ทำไมต้องมี automated test, staging, code review และ feature flag ก่อน deploy ขึ้น production และมันช่วยลด bug กับ downtime ยังไง ขอไม่เกิน 2 ย่อหน้า

**คำตอบ 1**

> CI/CD pipeline คือ "สายพานตรวจคุณภาพ" ของซอฟต์แวร์ ทุกครั้งที่ทีมแก้โค้ด ระบบจะพาโค้ดนั้นผ่านด่านตรวจอัตโนมัติก่อนถึงมือลูกค้า แทนที่จะให้คนนั่งเช็กเองทุกรอบ เป้าหมายคือส่งฟีเจอร์ใหม่ให้ลูกค้าได้เร็วขึ้นและบ่อยขึ้น โดยไม่ทำให้ของเดิมที่ใช้งานได้อยู่พัง เปรียบเทียบง่ายๆ เหมือนโรงงานที่มี QC หลายจุดก่อนสินค้าขึ้นชั้นวาง ไม่ใช่รอให้ลูกค้าซื้อไปแล้วค่อยรู้ว่าสินค้ามีตำหนิ
>
> แต่ละด่านดักปัญหาคนละแบบ **Automated test** คือชุดทดสอบที่รันเองทุกครั้ง เช็กว่าฟังก์ชันสำคัญ เช่น การสั่งซื้อ การออกใบเสนอราคา ยังทำงานปกติ ช่วยจับ bug ได้ตั้งแต่ก่อนถึงลูกค้า **Code review** คือให้เพื่อนร่วมทีมอีกคนตรวจงานก่อนรวมเข้าระบบ ช่วยจับข้อผิดพลาดที่เครื่องมือมองไม่เห็น **Staging** คือระบบจำลองที่เหมือนของจริง ใช้ซ้อมก่อนขึ้นจริง จึงพบปัญหาบนสภาพแวดล้อมจริงโดยที่ลูกค้าไม่โดนผลกระทบ ส่วน **feature flag** คือสวิตช์เปิด-ปิดฟีเจอร์ ทีมเปิดให้ลูกค้าบางกลุ่มลองก่อนได้ และถ้ามีปัญหาก็ปิดสวิตช์ได้ทันทีโดยไม่ต้อง deploy ใหม่ รวมกันแล้วช่วยให้ bug หลุดถึงลูกค้าน้อยลง และถ้าหลุดไปก็แก้ไขหรือย้อนกลับได้เร็ว ระบบจึงล่มสั้นลงหรือไม่ล่มเลย ซึ่งส่งผลดีกับงานขายโดยตรง เพราะเดโมไม่สะดุด ลูกค้าเดิมไม่หงุดหงิด และทีมขายมีฟีเจอร์ใหม่ไปเสนอได้สม่ำเสมอ

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> CI/CD pipeline คือระบบที่ทีมสร้างขึ้นเพื่อให้ทุกครั้งที่แก้หรือเพิ่มของใหม่ในระบบ งานผ่านขั้นตอนตรวจสอบเดิมทุกครั้งโดยอัตโนมัติ ไม่ต้องพึ่งความจำหรือความรอบคอบของใครคนใดคนหนึ่ง เปรียบเหมือนโรงงานที่มีจุด QC ก่อนสินค้าออกจากไลน์ ได้แก่ ชุดทดสอบอัตโนมัติ (automated test) ที่เช็กหลายร้อยจุดภายในไม่กี่นาทีว่าของเก่ายังใช้ได้ การรีวิวโค้ดที่ให้อีกคนช่วยดูก่อนปล่อย เพราะคนเขียนมักมองไม่เห็นจุดพลาดของตัวเอง และ staging ซึ่งเป็นระบบจำลองที่หน้าตาเหมือนระบบจริงทุกอย่าง ใช้ลองของใหม่ให้มั่นใจก่อน โดยลูกค้าไม่เห็นและไม่ได้รับผลกระทบ
>
> ส่วน feature flag คือสวิตช์เปิด/ปิดฟีเจอร์ใหม่บนระบบจริง ทีมจึงเปิดให้ลูกค้ากลุ่มเล็กลองก่อนแล้วค่อยขยาย ถ้าพบปัญหาก็ปิดสวิตช์ได้ทันทีโดยไม่ต้องรื้อระบบ ผลที่ได้คือบั๊กส่วนใหญ่ถูกจับได้ก่อนถึงมือลูกค้า ถ้าหลุดไปก็กระทบแค่กลุ่มเล็กและแก้ไขได้เร็ว ระบบจึงล่มหรือใช้งานไม่ได้น้อยลง และทีมปล่อยฟีเจอร์ใหม่ได้บ่อยขึ้นโดยไม่ต้องเสี่ยง สำหรับฝ่ายขาย นี่หมายถึงมีของใหม่ไปเสนอลูกค้าได้ต่อเนื่อง และมีเรื่องต้องขอโทษลูกค้าเพราะระบบมีปัญหาน้อยลง

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## email-client-api

**คำขอ:** เขียนอีเมลภาษาไทยถึงลูกค้า (ทีม IT ของธนาคารที่ใช้ API ของเรา) แจ้งว่า endpoint v1 จะ deprecate วันที่ 30 พ.ย. ให้ migrate ไป v2 ซึ่งเปลี่ยน authentication เป็น OAuth, เพิ่ม rate limit 600 request ต่อนาที และ webhook ส่ง payload รูปแบบใหม่ เรามี sandbox ให้ทดสอบและแนบ changelog ไว้ ผมใช้ครับ

**คำตอบ 1**

> **หัวข้อ:** แจ้งยกเลิกการรองรับ API v1 ในวันที่ 30 พ.ย. และขอให้ migrate ไป v2
>
> เรียน ทีม IT [ชื่อธนาคาร]
>
> ทางเราขอแจ้งว่า API endpoint v1 จะเลิกให้บริการ (deprecate) ในวันที่ **30 พฤศจิกายน 2569** จึงขอให้ทีมของท่านย้ายไปใช้ v2 ก่อนวันดังกล่าว เพื่อไม่ให้กระทบการทำงานของระบบ
>
> **สิ่งที่เปลี่ยนแปลงใน v2**
>
> 1. **Authentication:** เปลี่ยนจากรูปแบบเดิมเป็น OAuth
> 2. **Rate limit:** กำหนดไว้ที่ 600 request ต่อนาที
> 3. **Webhook:** payload ที่ส่งไปใช้รูปแบบใหม่ ซึ่งอาจต้องปรับส่วนที่รับและประมวลผลข้อมูลฝั่งท่าน
>
> **การทดสอบ**
> เรามี sandbox ให้ทดสอบการเชื่อมต่อกับ v2 ได้ก่อนขึ้นระบบจริง โดยเข้าใช้งานได้ที่ [ลิงก์ sandbox] ส่วนรายละเอียดการเปลี่ยนแปลงทั้งหมด ผมแนบ changelog มาในอีเมลฉบับนี้แล้ว
>
> เนื่องจากเหลือเวลาไม่มากนัก ขอแนะนำให้เริ่มทดสอบใน sandbox โดยเร็ว หากพบปัญหาหรือต้องการให้ช่วยวางแผน migration สามารถติดต่อผมได้ที่ [อีเมล/เบอร์โทร] ทีมของเรายินดีช่วยเหลือครับ
>
> ขอแสดงความนับถือ
> [ชื่อ-นามสกุล]
> [ตำแหน่ง] | [ชื่อบริษัท]
> [อีเมล/เบอร์โทร]
>
> **ข้อสังเกตก่อนส่ง**
> - ผมใช้คำว่า "เลิกให้บริการ" ตามความหมายของ deprecate ถ้าจริง ๆ v1 ยังใช้ได้อีกช่วงหนึ่งหลังวันที่ 30 พ.ย. ควรปรับประโยคนี้ให้ตรง
> - ถ้ามี endpoint ใหม่หรือเอกสาร OAuth (เช่น วิธีขอ client credentials) ควรใส่ลิงก์เพิ่ม เพราะทีม IT ธนาคารมักต้องขออนุมัติภายในก่อนเริ่มทำ
> - อย่าลืมแนบ changelog และใส่ลิงก์ sandbox ก่อนส่ง

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> **หัวเรื่อง:** [Action Required] endpoint API v1 จะเลิกใช้วันที่ 30 พ.ย. 2569 ขอให้ migrate ไป v2
>
> เรียน ทีม IT [ชื่อธนาคาร]
>
> endpoint ของ API v1 จะเลิกใช้ (deprecated) ในวันที่ 30 พ.ย. 2569 รบกวนทีมย้ายไปใช้ v2 ก่อนวันดังกล่าวครับ
>
> สิ่งที่เปลี่ยนใน v2 มี 3 เรื่อง
> - การยืนยันตัวตน (authentication) เปลี่ยนมาใช้ OAuth
> - มี rate limit 600 request ต่อนาที
> - webhook ส่ง payload รูปแบบใหม่ ฝั่งที่รับ webhook ต้องปรับให้รองรับ
>
> ทีมสามารถทดสอบการ migrate ได้ในระบบทดสอบแยกจากระบบจริง (sandbox) ที่ [ลิงก์ sandbox] ส่วนรายละเอียดของแต่ละ endpoint ดูได้ในบันทึกการเปลี่ยนแปลง (changelog) ที่แนบมาพร้อมอีเมลนี้
>
> หากติดขัดตรงไหน หรืออยากนัดคุยแผน migrate ติดต่อได้ที่ [อีเมล/เบอร์โทร] ครับ
>
> ขอแสดงความนับถือ
> [ชื่อ-นามสกุล]
> [ตำแหน่ง] [บริษัท]
>
> ---
> ผมใส่ `[ ]` ไว้ 3 จุดที่ต้องกรอกเอง ได้แก่ชื่อธนาคาร ลิงก์ sandbox และข้อมูลติดต่อ ผมไม่ได้เขียนว่าหลัง 30 พ.ย. v1 จะเกิดอะไรขึ้น เพราะไม่มีข้อมูลตรงนี้ ถ้ามี เช่น v1 จะถูกปิดทันที ควรเพิ่มไว้ในย่อหน้าแรก

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## onboarding-doc

**คำขอ:** เขียน section ภาษาไทยในเอกสาร onboarding dev ใหม่ เรื่อง workflow ของทีม: ตั้งชื่อ branch แบบ feature/JIRA-123, commit message แบบ conventional commits, เปิด PR เข้า develop, ต้องมี reviewer 2 คน approve, CI ต้องผ่าน lint, unit test และ build, deploy ขึ้น staging อัตโนมัติหลัง merge, release ขึ้น production ทุกวันพฤหัสผ่าน release branch

**คำตอบ 1**

> ## Workflow ของทีม
>
> หัวข้อนี้อธิบายขั้นตอนตั้งแต่เริ่มทำงานจนโค้ดขึ้น production ทุกคนในทีมใช้ flow เดียวกัน
>
> ### ภาพรวม
>
> ```
> feature/JIRA-123 → PR เข้า develop → review + CI → merge → staging (อัตโนมัติ)
>                                                           ↓
>                           production ← release branch (ทุกวันพฤหัส)
> ```
>
> ### 1. ตั้งชื่อ branch
>
> ให้สร้าง branch จาก `develop` และตั้งชื่อตามรูปแบบ `feature/JIRA-123` โดยใช้เลข ticket ใน Jira
>
> ```bash
> git checkout develop
> git pull
> git checkout -b feature/JIRA-123
> ```
>
> ถ้าอยากให้อ่านง่ายขึ้น จะต่อ description สั้นๆ ท้ายชื่อก็ได้ เช่น `feature/JIRA-123-login-page` แต่เลข ticket ต้องมีเสมอ
>
> ### 2. เขียน commit message
>
> ทีมใช้ [Conventional Commits](https://www.conventionalcommits.org/) รูปแบบคือ
>
> ```
> <type>(<scope>): <description>
> ```
>
> type ที่ใช้บ่อย
>
> | type | ใช้เมื่อ |
> |---|---|
> | `feat` | เพิ่มฟีเจอร์ใหม่ |
> | `fix` | แก้บั๊ก |
> | `docs` | แก้เอกสาร |
> | `refactor` | ปรับโครงสร้างโค้ดโดยไม่เปลี่ยนพฤติกรรม |
> | `test` | เพิ่มหรือแก้ test |
> | `chore` | งานจิปาถะ เช่น อัปเดต dependency, แก้ config |
>
> ตัวอย่าง
>
> ```
> feat(auth): add login with Google
> fix(cart): correct total price when coupon applied
> ```
>
> ### 3. เปิด Pull Request
>
> - เปิด PR เข้า `develop` เท่านั้น ห้ามเปิดเข้า `main` หรือ release branch โดยตรง
> - ใส่เลข ticket ในชื่อ PR เช่น `[JIRA-123] Add login with Google`
> - อธิบายในคำอธิบาย PR ว่าเปลี่ยนอะไร ทำไมถึงเปลี่ยน และทดสอบอย่างไร
> - ถ้างานยังไม่เสร็จ ให้เปิดเป็น Draft PR ก่อน
>
> ### 4. Code Review
>
> - ทุก PR ต้องได้รับ approve จาก reviewer **2 คน** ก่อน merge
> - ถ้ามีการ push commit ใหม่หลังได้ approve แล้ว ให้แจ้ง reviewer ให้กลับมาดูอีกรอบ
> - ผู้เขียน PR ต้องตอบทุก comment ให้ครบก่อน merge
>
> ### 5. CI Checks
>
> PR จะ merge ได้ต่อเมื่อ CI ผ่านครบทั้ง 3 ขั้นตอน
>
> 1. **Lint** ตรวจ code style
> 2. **Unit test** ทดสอบโค้ด
> 3. **Build** build โปรเจกต์ให้ผ่าน
>
> ถ้า CI ไม่ผ่าน ให้แก้ที่ branch ของตัวเองแล้ว push ใหม่ ระบบจะรันให้เอง ไม่ต้องเปิด PR ใหม่
>
> ### 6. Deploy ขึ้น Staging
>
> เมื่อ merge เข้า `develop` แล้ว ระบบจะ deploy ขึ้น **staging** ให้อัตโนมัติ ไม่ต้องสั่งเอง หลัง deploy ให้ตรวจสอบงานของตัวเองบน staging อีกรอบ ถ้าพบปัญหาให้แจ้งในทีมทันที
>
> ### 7. Release ขึ้น Production
>
> - ทีมจะ release ขึ้น production **ทุกวันพฤหัสบดี**
> - การ release ทำผ่าน **release branch** ที่แตกออกจาก `develop`
> - ถ้ามีงานด่วนที่รอถึงวันพฤหัสไม่ได้ ให้คุยกับ tech lead ก่อน
>
> ### Checklist ก่อนกด merge
>
> - [ ] ชื่อ branch เป็น `feature/JIRA-xxx`
> - [ ] commit message เป็นไปตาม Conventional Commits
> - [ ] PR เปิดเข้า `develop`
> - [ ] มี approve ครบ 2 คน
> - [ ] CI ผ่านทั้ง lint, unit test และ build
>
> ---
>
> ส่วนที่ผมเดาเอง และอาจไม่ตรงกับที่ทีมทำจริง มี 3 ข้อ ลองตรวจดู
>
> - **ขั้นตอนหลัง release:** ตอนนี้ผมไม่ได้เขียนว่า release branch merge กลับเข้า `main` หรือ `develop` ยังไง ถ้าทีมมีขั้นตอนนี้ เช่น tag version หรือ merge back ควรเพิ่มในข้อ 7
> - **งานด่วน:** ข้อ 7 บอกให้คุยกับ tech lead ถ้าทีมมี hotfix flow ของตัวเอง ให้เปลี่ยนเป็นขั้นตอนนั้น
> - **Draft PR:** ข้อ 3 เป็นข้อที่ผมเพิ่มเอง ถ้าทีมไม่ได้ใช้ ลบทิ้งได้
>
> ถ้าต้องการ ผมแปลงเป็นไฟล์ `.md` หรือใส่ใน doc ของทีมให้ได้

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> ## เวิร์กโฟลว์การทำงานของทีม
>
> ทุกงานผ่านขั้นตอนเดียวกัน ตั้งแต่เปิด branch จนถึงออกเวอร์ชันขึ้นระบบจริง (production)
>
> ```text
> feature/JIRA-123 → PR เข้า develop → review + CI → merge → staging อัตโนมัติ → release branch → production (ทุกวันพฤหัสบดี)
> ```
>
> ### 1. ตั้งชื่อ branch
>
> ตั้งชื่อตามรูปแบบ `feature/JIRA-123` โดย `JIRA-123` คือเลข ticket ของงานนั้น เพื่อให้ย้อนจาก branch ไปหา ticket ได้ทันที
>
> ```bash
> git checkout develop
> git pull
> git checkout -b feature/JIRA-123
> ```
>
> ### 2. เขียน commit message
>
> ใช้รูปแบบ conventional commits คือ `ประเภท: คำอธิบายสั้น ๆ`
>
> ```text
> feat: เพิ่มหน้ากรอก OTP
> fix: แก้ retry ไม่ reset หลัง success
> docs: อัปเดตขั้นตอนติดตั้งใน README
> ```
>
> ประเภทที่ใช้บ่อยมี `feat` (ฟีเจอร์ใหม่), `fix` (แก้บั๊ก), `docs` (เอกสาร), `refactor` (จัดโครงสร้างโค้ดโดยพฤติกรรมไม่เปลี่ยน), `test` (เพิ่มหรือแก้ test) และ `chore` (งานจิปาถะที่ไม่แตะโค้ดหลัก) เขียนคำอธิบายเป็นกริยาขึ้นต้น บอกว่าเปลี่ยนอะไร
>
> ### 3. เปิด PR เข้า develop
>
> เมื่องานพร้อม ให้ push branch แล้วเปิด PR เข้า `develop` ใส่เลข ticket ในชื่อ PR และเขียนในคำอธิบายว่าเปลี่ยนอะไร เพราะอะไร และทดสอบอย่างไร
>
> ### 4. Review และ approve
>
> PR ต้องมี reviewer 2 คน approve ก่อนจึงจะ merge ได้ ถ้าได้รับ comment ให้แก้แล้ว push เพิ่มใน branch เดิม ไม่ต้องเปิด PR ใหม่
>
> ### 5. CI ต้องผ่าน
>
> ทุก PR ต้องผ่าน 3 ขั้นนี้ ถ้าขั้นใดไม่ผ่านจะ merge ไม่ได้
>
> | ขั้น | ตรวจอะไร |
> |---|---|
> | lint | รูปแบบโค้ดตามกฎของทีม |
> | unit test | test ทั้งหมดผ่าน |
> | build | build โปรเจกต์สำเร็จ |
>
> ถ้า CI ไม่ผ่าน ให้เปิด log ดูว่าตกขั้นไหน แก้ แล้ว push ใหม่ CI จะรันซ้ำเอง
>
> ### 6. Deploy ขึ้น staging
>
> หลัง merge เข้า `develop` ระบบ deploy ขึ้น staging ให้อัตโนมัติ ไม่ต้องสั่งเอง เมื่อ deploy เสร็จให้เช็กงานของตัวเองบน staging อีกรอบ
>
> ### 7. Release ขึ้น production
>
> ทีมออกเวอร์ชันขึ้น production ทุกวันพฤหัสบดี โดยตัด release branch จาก `develop` แล้ว deploy จาก branch นั้น งานที่ merge เข้า `develop` หลังตัด release branch แล้วจะไปรอบพฤหัสบดีถัดไป
>
> ### สรุปสิ่งที่ต้องจำ
>
> - branch ชื่อ `feature/JIRA-123`
> - commit message ใช้ conventional commits
> - เปิด PR เข้า `develop` เท่านั้น
> - ต้องมี reviewer 2 คน approve
> - CI ต้องผ่านทั้ง lint, unit test และ build
> - merge แล้ว staging อัปเดตเอง ส่วน production ออกทุกวันพฤหัสบดี
>
> ---
>
> ผมไม่ได้เพิ่มเรื่อง hotfix และรูปแบบชื่อ release branch เพราะยังไม่มีข้อมูล ถ้าทีมมีกติกาส่วนนี้ บอกมาได้เลย แล้วจะเติมเข้าไปให้

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## retro-summary

**คำขอ:** สรุป sprint retrospective เป็นภาษาไทยจากโน้ตนี้: 'velocity 34 story points (target 40). blockers: backend API late 3 days, flaky e2e tests. carry-over: 2 stories. went well: pair programming, faster code review. action items: add contract test with backend (owner: Bank), stabilize Maestro tests (owner: Nok), limit WIP to 3 tickets per dev'

**คำตอบ 1**

> # สรุป Sprint Retrospective
>
> **Velocity:** ทำได้ 34 story points จากเป้า 40 (ต่ำกว่าเป้า 6 points)
>
> **Blockers**
> - Backend API ส่งมอบช้าไป 3 วัน
> - E2E test ไม่เสถียร (flaky)
>
> **Carry-over:** 2 stories ยกไป sprint หน้า
>
> **สิ่งที่ไปได้ดี**
> - Pair programming
> - Code review เร็วขึ้น
>
> **Action items**
>
> | สิ่งที่ต้องทำ | Owner |
> |---|---|
> | เพิ่ม contract test กับ backend | Bank |
> | ทำให้ Maestro test เสถียรขึ้น | Nok |
> | จำกัด WIP ไม่เกิน 3 tickets ต่อ dev | ทั้งทีม |
>
> **ภาพรวม:** velocity ต่ำกว่าเป้าเพราะรอ backend และ e2e test ที่ไม่นิ่ง การเพิ่ม contract test น่าจะช่วยลดปัญหาที่ต้องรอ API ได้ ส่วนการจำกัด WIP จะช่วยให้งานปิดได้เร็วขึ้นและ carry-over น้อยลง
>
> โน้ตไม่ได้ระบุ owner ของข้อ WIP limit ผมเลยใส่ "ทั้งทีม" ไว้ ถ้ามีคนรับผิดชอบเฉพาะ แก้ได้เลย

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> **สรุป Sprint Retrospective**
>
> **ภาพรวม**
> Velocity ได้ 34 story point จากเป้า 40 และมี story ที่ต้อง carry-over ไป sprint หน้า 2 เรื่อง
>
> **Blocker**
> - Backend API ส่งมาช้า 3 วัน
> - e2e test ไม่เสถียร (flaky)
>
> **ที่ไปได้ดี**
> - Pair programming
> - Review โค้ดเร็วขึ้น
>
> **Action item**
> - เพิ่ม contract test กับ backend (เจ้าของงาน: Bank)
> - ทำให้ Maestro test เสถียรขึ้น (เจ้าของงาน: Nok)
> - จำกัด WIP ไว้ที่ 3 ticket ต่อ developer

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____
