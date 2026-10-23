# ให้คะแนนแบบ blind

แต่ละข้อมีคำขอหนึ่งข้อและคำตอบสองแบบ ไม่ต้องรู้ว่าแบบไหนมาจากไหน

1. อ่านคำตอบทีละแบบ คัดลอกช่วงที่ **คนไทยที่เขียนงานแบบนี้เป็นประจำจะไม่เขียนแบบนี้** ลงในช่อง "จุดที่สะดุด" แล้ววงเล็บว่า เล็ก (อ่านแล้วสะดุดนิดหน่อย) หรือ ใหญ่ (ต้องแก้ก่อนส่ง ผิดความหมาย ผิดระดับภาษา)
2. เลือกคำตอบที่คุณจะเขียนเองหรือส่งต่อได้เลยมากกว่า: ใส่ 1, 2 หรือ = (พอ ๆ กัน) ไม่ต้องสนใจความยาวหรือ format
3. ส่งไฟล์กลับเป็น issue หรือ PR ใน `human/<ชื่อเล่น>.md` ใช้เวลาราว 4 นาทีต่อข้อ

---

## tr-readme-contrib

**คำขอ:** แปลส่วนนี้ของ CONTRIBUTING.md เป็นภาษาไทยสำหรับ dev ในทีม: 'Clone the repository, create a feature branch from main and commit small changes. Run the unit tests and the end-to-end suite on the emulator before you push. Open a pull request and ask at least one reviewer to approve it. CI will build the app, run the linter and deploy a preview build to staging. If a test is flaky, re-run the pipeline instead of force-pushing. Never merge with failing checks; resolve merge conflicts locally and keep the changelog up to date.'

**คำตอบ 1**

> 1. Clone repository แล้วแตก feature branch จาก `main` ทำงานเป็นก้อนเล็ก ๆ และ commit บ่อย ๆ
> 2. รัน unit test และ e2e test บน emulator ให้ผ่านก่อน push
> 3. เปิด pull request แล้วขอให้ reviewer อย่างน้อย 1 คน approve
> 4. CI จะ build แอป รัน lint และ deploy preview build ขึ้น staging ให้
> 5. ถ้า test ไหน flaky ให้รัน pipeline ใหม่ ห้าม force-push
> 6. ห้าม merge ตอนที่ check ยังไม่ผ่าน ถ้ามี conflict ให้แก้ในเครื่องก่อน และอัปเดต changelog ให้เป็นปัจจุบันเสมอ

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> **การ contribute โค้ด**
>
> 1. Clone repository แล้วสร้าง feature branch จาก `main` และ commit ทีละน้อยๆ
> 2. รัน unit test และ end-to-end suite บน emulator ให้ผ่านก่อน push
> 3. เปิด pull request และขอให้ reviewer อย่างน้อย 1 คน approve
> 4. CI จะ build แอป รัน linter และ deploy preview build ไปที่ staging ให้อัตโนมัติ
> 5. ถ้าเจอ test ที่ flaky ให้ re-run pipeline ใหม่ อย่า force-push
> 6. ห้าม merge ตอนที่ check ยังไม่ผ่าน ให้แก้ merge conflict ในเครื่องก่อน และอัปเดต changelog ให้เป็นปัจจุบันเสมอ

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## tr-api-doc

**คำขอ:** แปลเอกสาร API นี้เป็นไทยให้ dev ฝั่ง mobile อ่าน: 'Every request must include a bearer token in the Authorization header. The endpoint returns a paginated response; use the cursor from the payload to fetch the next page. Requests are rate limited to 100 per minute; when you hit the limit the server responds with 429 and a Retry-After header. Use the sandbox environment for testing and register a webhook to receive payment events. Deprecated endpoints will be removed in version 3.'

**คำตอบ 1**

> **เอกสาร API (สำหรับ dev ฝั่ง mobile)**
>
> **Authentication**
> ทุก request ต้องแนบ bearer token มาใน header `Authorization`
>
> **Pagination**
> endpoint นี้ส่งข้อมูลกลับมาเป็นหน้า (paginated) ให้ใช้ `cursor` ที่อยู่ใน payload ไปดึงหน้าถัดไป
>
> **Rate limit**
> จำกัดไว้ที่ 100 request ต่อนาที ถ้าเกินลิมิต server จะตอบ `429` พร้อม header `Retry-After` (บอกว่าต้องรอกี่วินาทีก่อนลองใหม่)
>
> **การทดสอบและ Webhook**
> ใช้ sandbox environment สำหรับทดสอบ และลงทะเบียน webhook เพื่อรับ event ที่เกี่ยวกับการชำระเงิน (payment events)
>
> **Deprecated endpoints**
> endpoint ที่ถูกประกาศ deprecated จะถูกลบออกใน version 3
>
> ---
>
> หมายเหตุ: ผมคงศัพท์เทคนิคเป็นภาษาอังกฤษไว้ (bearer token, header, endpoint, cursor, payload, webhook, sandbox) เพราะ dev ไทยใช้กันแบบนี้อยู่แล้ว และค้นหาใน doc อื่นได้ง่ายกว่า ถ้าต้องการให้ไทยมากขึ้นหรือใส่ตัวอย่างโค้ดประกอบ (เช่น การจัดการ 429 ใน Swift/Kotlin) บอกได้ครับ

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> ทุก request ต้องแนบ bearer token ไว้ใน header `Authorization`
>
> endpoint นี้ส่ง response แบบ pagination ให้ใช้ cursor จาก payload เพื่อดึงหน้าถัดไป
>
> request มี rate limit อยู่ที่ 100 ครั้งต่อนาที ถ้าเกิน เซิร์ฟเวอร์จะตอบ 429 พร้อม header `Retry-After`
>
> ใช้ sandbox สำหรับ test และลงทะเบียน webhook เพื่อรับ payment event
>
> endpoint ที่เป็น deprecated จะถูกลบออกในเวอร์ชัน 3

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## tr-release-users

**คำขอ:** Translate these release notes into Thai for our app users (non-technical): 'Version 4.2: We fixed a crash when uploading photos on slow networks, improved login with biometric authentication, and reduced battery usage when push notifications are enabled. We also updated the database to make search faster. If you see a bug, send us feedback from Settings > Help.'

**คำตอบ 1**

> เวอร์ชัน 4.2
>
> - แก้ปัญหาแอปเด้งออกตอนอัปโหลดรูปภาพเมื่ออินเทอร์เน็ตช้า
> - ปรับปรุงการเข้าสู่ระบบด้วยการสแกนลายนิ้วมือหรือใบหน้า
> - ลดการใช้แบตเตอรี่เมื่อเปิดการแจ้งเตือน
> - อัปเดตระบบจัดเก็บข้อมูลให้ค้นหาได้เร็วขึ้น
>
> พบปัญหาการใช้งาน ส่งความคิดเห็นถึงเราได้ที่ การตั้งค่า > ความช่วยเหลือ
>
> (ผมเขียน "การยืนยันตัวตนแบบชีวภาพ" เป็น "สแกนลายนิ้วมือหรือใบหน้า" เพราะผู้ใช้ทั่วไปเข้าใจง่ายกว่า ถ้าแอปรองรับแค่อย่างใดอย่างหนึ่ง ให้ปรับให้ตรงกัน)

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> **เวอร์ชัน 4.2**
>
> - แก้ปัญหาแอปปิดตัวเองตอนอัปโหลดรูปภาพในช่วงที่อินเทอร์เน็ตช้า
> - เข้าสู่ระบบได้สะดวกขึ้นด้วยการสแกนลายนิ้วมือหรือใบหน้า
> - ประหยัดแบตเตอรี่มากขึ้นเมื่อเปิดการแจ้งเตือน
> - ปรับปรุงระบบให้ค้นหาได้เร็วขึ้น
>
> พบปัญหาการใช้งาน แจ้งให้เราทราบได้ที่ การตั้งค่า > ความช่วยเหลือ
>
> **หมายเหตุ**
> - "database" ผมไม่ได้แปลตรงๆ เพราะผู้ใช้ทั่วไปไม่จำเป็นต้องรู้ เลยบอกแค่ผลที่ได้ คือค้นหาเร็วขึ้น
> - ถ้าเมนูในแอปเป็นภาษาอังกฤษ ให้เปลี่ยนบรรทัดสุดท้ายเป็น Settings > Help เพื่อให้ตรงกับที่ผู้ใช้เห็นบนหน้าจอ
> - ถ้าแอปรองรับเฉพาะลายนิ้วมือหรือเฉพาะ Face ID ให้ระบุให้ตรง เช่น "สแกนลายนิ้วมือ" จะชัดกว่า

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## tr-incident-exec

**คำขอ:** แปลสรุป incident นี้เป็นไทยให้ผู้บริหาร (ไม่ใช่สายเทค): 'On Monday a faulty deployment caused a 40-minute outage of the payment service. The root cause was a database migration that locked a table under heavy load. We rolled back the release, restored service and added monitoring alerts for lock time. As a follow-up we will run migrations in a maintenance window and add a canary rollout step to the pipeline.'

**คำตอบ 1**

> **สรุปเหตุการณ์ระบบชำระเงินล่ม (วันจันทร์)**
>
> **เกิดอะไรขึ้น:** ระบบชำระเงินหยุดให้บริการประมาณ 40 นาที สาเหตุมาจากการอัปเดตระบบที่มีข้อบกพร่อง
>
> **สาเหตุหลัก:** การปรับโครงสร้างฐานข้อมูลในช่วงที่มีผู้ใช้งานหนาแน่น ทำให้ตารางข้อมูลถูกล็อก ระบบจึงประมวลผลไม่ได้
>
> **สิ่งที่ทำไปแล้ว:**
> - ย้อนกลับไปใช้เวอร์ชันก่อนหน้าและกู้บริการกลับมาได้
> - เพิ่มระบบแจ้งเตือนอัตโนมัติ หากพบการล็อกข้อมูลนานผิดปกติ จะได้รู้ก่อนที่ลูกค้าจะได้รับผลกระทบ
>
> **แผนป้องกันต่อจากนี้:**
> - ทำการปรับฐานข้อมูลในช่วงปิดปรับปรุงระบบที่กำหนดไว้ ไม่ทำช่วงที่มีผู้ใช้หนาแน่น
> - ปล่อยการอัปเดตแบบทยอยเปิดให้ผู้ใช้กลุ่มเล็กก่อน เพื่อตรวจสอบความผิดปกติก่อนปล่อยให้ทุกคน

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> เมื่อวันจันทร์ ระบบชำระเงินใช้งานไม่ได้ประมาณ 40 นาที เพราะการอัปเดตระบบรอบนั้นมีข้อผิดพลาด
>
> **สาเหตุ**
> ระหว่างอัปเดต ทีมปรับโครงสร้างข้อมูลในฐานข้อมูล ซึ่งตรงกับช่วงที่มีคนใช้งานหนาแน่น ข้อมูลส่วนที่ระบบชำระเงินต้องใช้จึงถูกล็อกไว้ชั่วคราว ระบบเลยทำงานต่อไม่ได้
>
> **สิ่งที่แก้ไปแล้ว**
> - ถอยกลับไปใช้เวอร์ชันก่อนอัปเดต ระบบจึงกลับมาใช้งานได้ตามปกติ
> - เพิ่มการแจ้งเตือนอัตโนมัติ เมื่อข้อมูลถูกล็อกนานผิดปกติ ทีมจะรู้และเข้าแก้ได้เร็วขึ้น
>
> **สิ่งที่จะทำต่อ**
> - ปรับโครงสร้างข้อมูลในช่วงปิดปรับปรุงระบบที่กำหนดไว้ล่วงหน้า ไม่ทำตอนมีคนใช้งานอยู่
> - ปล่อยอัปเดตให้ผู้ใช้กลุ่มเล็กก่อน ถ้าไม่พบปัญหาจึงปล่อยให้ผู้ใช้ทั้งหมด

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## jira-maestro-flaky

**คำขอ:** เขียน comment ใน Jira ว่า e2e test ของ flow checkout ที่เขียนด้วย Maestro flaky บน emulator Android 14 ประมาณ 3 ใน 10 รอบ เพราะ selector จับปุ่มก่อน animation จบ แก้โดยเพิ่ม wait และใช้ test ID แทน text แล้ว rerun pipeline ผ่าน 20 รอบติด ขอ reviewer approve PR #512 เพื่อ merge ก่อน code freeze

**คำตอบ 1**

> ตอนนี้ฉันไม่มีเครื่องมือเชื่อมกับ Jira และไม่ได้รับ ticket key เลยโพสต์ให้ไม่ได้ นี่คือ comment ที่เตรียมไว้ให้ copy ไปแปะได้เลย:
>
> ---
>
> **อัปเดต: แก้ flaky ของ e2e test flow checkout (Maestro)**
>
> **อาการ**
> e2e test ของ flow checkout ที่เขียนด้วย Maestro flaky บน emulator Android 14 ประมาณ 3 ใน 10 รอบ
>
> **สาเหตุ**
> selector จับปุ่มก่อน animation จบ ทำให้ tap พลาดหรือหา element ไม่เจอเป็นบางรอบ
>
> **วิธีแก้**
> - เพิ่ม wait ให้รอจน animation จบก่อนจะ interact กับปุ่ม
> - เปลี่ยนจากจับด้วย text เป็นใช้ test ID แทน เพื่อให้ selector นิ่งและไม่ขึ้นกับข้อความที่แสดง
>
> **ผลการทดสอบ**
> rerun pipeline ผ่านต่อเนื่อง 20 รอบ
>
> **ขอความช่วยเหลือ**
> รบกวน reviewer ช่วย review และ approve PR #512 ด้วยครับ/ค่ะ เพื่อให้ merge ได้ทันก่อน code freeze
>
> ---
>
> ถ้าอยากให้ฉันโพสต์เอง ส่ง ticket key มาให้ และต้องมี Jira connector ในเซสชันนี้ด้วย ฉันเช็กหรือแนะนำ connector ให้ได้ ถ้าต้องการ

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> ผมไม่มี tool เชื่อม Jira เลยยังไม่ได้โพสต์ วางเองได้เลย
>
> ```
> e2e test ของ flow checkout (Maestro) flaky บน emulator Android 14 ประมาณ 3 ใน 10 รอบ สาเหตุคือ selector จับปุ่มก่อน animation จบ
>
> แก้แล้ว 2 จุด
> - เพิ่ม wait ให้ animation จบก่อนแตะปุ่ม
> - เปลี่ยนจากจับด้วย text เป็นใช้ test ID
>
> รัน pipeline ใหม่ ผ่าน 20 รอบติด ไม่มี flaky แล้ว
>
> ขอ reviewer ช่วย approve PR #512 ด้วยครับ จะได้ merge ทันก่อน code freeze
> ```

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## qa-test-plan

**คำขอ:** ช่วยร่าง test plan ภาษาไทยสั้นๆ สำหรับ feature login ด้วย OTP บนแอป ครอบคลุม smoke test, regression test, edge case (OTP หมดอายุ, กรอกผิด 3 ครั้ง, เปลี่ยนเบอร์), test บน real device กับ emulator, automation ด้วย Maestro ใน CI pipeline และ UAT กับทีม business

**คำตอบ 1**

> # Test Plan: Login ด้วย OTP
>
> ## 1. ขอบเขต
> ทดสอบ flow login ด้วยเบอร์โทร: กรอกเบอร์ → ขอ OTP → กรอก OTP → เข้าสู่ระบบ
>
> ## 2. Smoke Test (ทุก build, ~5 นาที)
> - กรอกเบอร์ถูกต้อง แล้วได้รับ OTP
> - กรอก OTP ถูกต้อง แล้วเข้าหน้า Home ได้
> - ปุ่ม "ขอ OTP ใหม่" ทำงาน
> - ปิดแอปแล้วเปิดใหม่ session ยังอยู่
>
> ## 3. Regression Test (ก่อน release)
> - Validation เบอร์: ว่าง, สั้นเกิน, ยาวเกิน, มีตัวอักษร, รูปแบบ +66 กับ 0
> - OTP: ช่อง auto-focus, paste จาก SMS, auto-fill, ลบ/แก้ตัวเลข
> - นับถอยหลัง resend และการ rate limit
> - Logout แล้ว login ซ้ำ
> - Flow อื่นที่เกี่ยวข้อง (สมัครสมาชิก, session/token refresh) ไม่พัง
> - Error message ภาษาไทยและอังกฤษถูกต้อง
> - Network ช้าหรือหลุดระหว่างขอ OTP
>
> ## 4. Edge Cases
> | กรณี | ผลที่คาดหวัง |
> |---|---|
> | OTP หมดอายุ | แสดงข้อความว่าหมดอายุ, ใช้ OTP เดิมไม่ได้, ขอใหม่ได้ และ OTP ใหม่ทำให้อันเก่าใช้ไม่ได้ |
> | กรอกผิด 3 ครั้ง | ล็อกชั่วคราวหรือบังคับขอ OTP ใหม่, แสดงเวลาที่ปลดล็อก, ฆ่าแอปแล้วเปิดใหม่ก็ยังถูกล็อก (นับฝั่ง server) |
> | เปลี่ยนเบอร์ระหว่างรอ OTP | กดย้อนกลับแล้วใส่เบอร์ใหม่, OTP ของเบอร์เก่าใช้ไม่ได้, ตัวนับ resend และ attempt รีเซ็ตตามเบอร์ |
> | อื่นๆ | กดขอ OTP รัวๆ, แอปเข้า background ตอนรอ OTP, เปลี่ยนเวลาเครื่อง |
>
> ## 5. Real Device vs Emulator
> | | Emulator/Simulator | Real Device |
> |---|---|---|
> | ใช้ทดสอบ | UI, validation, flow หลัก, regression อัตโนมัติ | รับ SMS จริง, SMS auto-fill/autofill, keyboard, push, network จริง |
> | ครอบคลุม | Android หลาย API level, iOS หลาย version | อย่างน้อย Android 2 รุ่น (low-end + ใหม่) และ iPhone 2 รุ่น |
>
> หมายเหตุ: Emulator ไม่รับ SMS จริง ใช้เบอร์ทดสอบหรือ OTP คงที่ใน staging
>
> ## 6. Automation ด้วย Maestro ใน CI
> - **เขียน flow:** smoke (happy path) และ edge case ที่ไม่ต้องรอ SMS จริง
> - **OTP:** staging ใช้เบอร์ test กับ OTP คงที่ (เช่น `123456`) หรือ API ดึง OTP ห้ามเปิดใช้บน production
> - **CI trigger:**
>   - ทุก PR: รัน smoke บน emulator
>   - Nightly/ก่อน release: รัน regression เต็มชุด
> - **รันบน:** emulator ใน CI หรือ Maestro Cloud สำหรับ device หลายรุ่น
> - **ผลลัพธ์:** เก็บ report, screenshot และ video เมื่อ fail, block merge ถ้า smoke fail
> - **ความเสถียร:** ใช้ `id`/accessibility label แทนข้อความ, ใส่ `retry` เฉพาะจุดที่ผันผวน
>
> ## 7. UAT กับทีม Business
> - **เตรียม:** build บน staging/TestFlight/Internal App Sharing, เบอร์ทดสอบ, สคริปต์ทดสอบ
> - **Scenario:** login สำเร็จ, OTP หมดอายุ, กรอกผิด, เปลี่ยนเบอร์, ข้อความ error/UX ตรงกับ requirement
> - **ผู้ทดสอบ:** Product Owner และ Business/Ops อย่างน้อย 3–5 คน บนเครื่องจริงของตัวเอง
> - **Exit criteria:** ผ่านทุก scenario หลัก, ไม่มี bug ระดับ Critical/High ค้าง, Business เซ็นอนุมัติ
>
> ## 8. Exit Criteria รวม
> - Smoke และ regression ผ่าน 100%
> - ไม่มี Critical/High ค้าง
> - Maestro pipeline เขียวต่อเนื่องอย่างน้อย 3 รอบ
> - UAT sign-off
>
> ถ้าต้องการ ผมแปลงเป็นตาราง test case ละเอียด (ID, ขั้นตอน, expected) หรือร่าง Maestro flow ตัวอย่างให้ได้

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> # Test Plan: Login ด้วย OTP
>
> **ขอบเขต:** ฟีเจอร์ login ด้วยเบอร์โทร + OTP บน iOS และ Android
>
> ## 1. Smoke test
> รันทุก build ก่อนส่งต่อให้ทีมอื่น
> - เปิดแอป กรอกเบอร์ที่ถูกต้อง แล้วได้รับ OTP
> - กรอก OTP ถูก แล้วเข้าหน้าหลักได้
> - ปิดแอปแล้วเปิดใหม่ session ยังอยู่
>
> ## 2. Regression test
> รันก่อน release และทุกครั้งที่แก้โค้ดส่วน auth
> - login ด้วยวิธีเดิมที่มีอยู่ยังใช้ได้
> - logout แล้ว login ใหม่ได้
> - ขอ OTP ซ้ำ (resend) แล้ว cooldown ทำงานถูกต้อง
> - ข้อความ error และหน้าจอแสดงผลตรงกับ design
>
> ## 3. Edge case
> | เคส | ผลที่คาดหวัง |
> |---|---|
> | OTP หมดอายุ (รอเกิน [X] นาที) | แจ้งว่า OTP หมดอายุ และขอ OTP ใหม่ได้ OTP เก่าใช้ไม่ได้ |
> | กรอกผิด 3 ครั้ง | ล็อกการกรอกตาม spec และบอกผู้ใช้ว่าต้องทำอะไรต่อ เช่น รอหรือขอ OTP ใหม่ |
> | เปลี่ยนเบอร์ระหว่างรอ OTP | OTP ของเบอร์เดิมใช้ไม่ได้ และเบอร์ใหม่ได้ OTP ใหม่ |
> | ขอ OTP ซ้ำหลายครั้งติดกัน | ติด rate limit และใช้ได้เฉพาะ OTP ล่าสุด |
> | เน็ตหลุดตอนกด ยืนยัน | แจ้ง error และกดลองใหม่ได้ ไม่ค้าง |
> | สลับแอปไปมา หรือหมุนหน้าจอ | ค่าที่กรอกและ timer ไม่หาย |
>
> ## 4. เครื่องจริงกับ emulator
> - **Emulator / simulator:** ใช้รันเคสทั่วไปและ automation เพราะเร็วและรันซ้ำได้ ครอบคลุมหลาย OS version และขนาดหน้าจอ
> - **เครื่องจริง:** ใช้เช็กสิ่งที่ emulator จำลองไม่ได้
>   - SMS จริงและการ auto-fill OTP
>   - สัญญาณเน็ตไม่เสถียร (สลับ Wi-Fi/4G/5G)
>   - ความต่างของแต่ละยี่ห้อ เช่น การจัดการ background และ notification
> - ขั้นต่ำ: iOS 1 เครื่อง และ Android 2 เครื่องที่ต่างยี่ห้อ
>
> ## 5. Automation ด้วย Maestro ใน CI/CD
> - เขียน flow สำหรับ smoke test และ edge case ที่ automate ได้ (OTP ผิด, หมดอายุ, resend)
> - ใช้เบอร์และ OTP สำหรับ test บน staging (fixed OTP หรือ mock) ไม่ยิง SMS จริง
> - Pipeline:
>   - ทุก pull request: รัน smoke flow บน emulator
>   - ก่อน release: รัน regression flow ทั้งชุด
>   - build ไม่ผ่านถ้า flow fail และแนบ screenshot/video ให้ดูย้อนหลัง
> - เคสที่ต้องใช้ SMS จริงยัง test มือบนเครื่องจริง
>
> ## 6. UAT กับทีม business
> - ทีม business รันบน staging build ด้วยเครื่องของตัวเอง
> - ให้ทดสอบตาม scenario จริง: login ครั้งแรก, login ซ้ำ, ลืม/หมด OTP, กรอกผิด
> - ตรวจข้อความที่แสดงให้ผู้ใช้ ว่าเข้าใจง่ายและตรงกับที่ตกลงกัน
> - เกณฑ์ผ่าน: ทุก scenario หลักผ่าน และไม่มีบั๊กระดับ critical/major ค้าง
> - ผลที่ได้: sign-off จากทีม business ก่อน release
>
> ## Exit criteria
> - Smoke และ regression ผ่าน 100%
> - Edge case ทุกข้อผ่าน หรือมี ticket รับทราบพร้อมเจ้าของ
> - Maestro flow เขียวใน CI
> - UAT sign-off
>
> `[X]` ในหัวข้อ OTP หมดอายุ คือเวลาหมดอายุจริงตาม spec ใส่ค่าที่ทีมกำหนดไว้ได้เลย

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## pr-desc-upgrade

**คำขอ:** เขียน PR description ภาษาไทย: upgrade React Native จาก 0.74 เป็น 0.76, refactor navigation ไปใช้ library ใหม่, มี breaking change ที่ deep link ต้อง migrate config, เพิ่ม feature flag เพื่อ rollout ทีละ 10%, อัปเดต dependency ใน lockfile, test ผ่านทั้ง unit test และ e2e บน iOS simulator กับ Android emulator

**คำตอบ 1**

> ใส่ชื่อไลบรารีกับชื่อ flag เป็น placeholder ไว้ให้เติมเอง
>
> ```markdown
> ## สรุป
>
> อัปเกรด React Native จาก 0.74 เป็น 0.76 พร้อม refactor navigation ไปใช้ [ชื่อไลบรารีใหม่] และเพิ่ม feature flag เพื่อ rollout ทีละ 10%
>
> ## สิ่งที่เปลี่ยน
>
> - อัปเกรด React Native 0.74 → 0.76
> - refactor navigation จากไลบรารีเดิมไปใช้ [ชื่อไลบรารีใหม่]
> - เพิ่ม feature flag `[ชื่อ flag]` คุมการเปิดใช้งาน rollout ทีละ 10%
> - อัปเดต dependency และ lockfile ให้ตรงกับ React Native เวอร์ชันใหม่
>
> ## Breaking change: deep link
>
> ไลบรารี navigation ใหม่ใช้ config deep link รูปแบบต่างจากเดิม ต้อง migrate config ก่อนใช้งาน ถ้ายังไม่ migrate deep link จะเปิดหน้าไม่ถูก
>
> - แก้ config deep link ตามรูปแบบใหม่ในโค้ดของ PR นี้
> - ทีมที่มี deep link ของตัวเองต้องย้าย config ตามเช่นกัน
>
> ## Rollout
>
> เปิดผ่าน feature flag เริ่มที่ 10% แล้วค่อยเพิ่มทีละ 10% เมื่อไม่พบปัญหา ถ้ามีปัญหาปิด flag เพื่อกลับไปใช้ flow เดิมได้
>
> ## การทดสอบ
>
> - [x] unit test ผ่านทั้งหมด
> - [x] e2e test ผ่านบน iOS simulator
> - [x] e2e test ผ่านบน Android emulator
>
> ## ที่ต้องดูตอน review
>
> - config deep link ที่ migrate ว่าครบทุกเส้นทางไหม
> - การเปลี่ยนเวอร์ชันของ dependency ใน lockfile
>
> 🤖 Generated with [Claude Code](https://claude.com/claude-code)
>
> https://claude.ai/code/session_(removed)
> ```

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> ## อัปเกรด React Native 0.74 → 0.76 และย้าย navigation ไปใช้ `<library ใหม่>`
>
> ### สรุป
> PR นี้อัปเกรด React Native จาก 0.74 เป็น 0.76 และ refactor navigation ทั้งหมดไปใช้ library ใหม่ โดยมี feature flag คุมการ rollout ทีละ 10%
>
> ### สิ่งที่เปลี่ยน
> - อัปเกรด React Native 0.74 → 0.76
> - Refactor navigation จาก `<library เดิม>` ไปใช้ `<library ใหม่>`
> - เพิ่ม feature flag `<ชื่อ flag>` สำหรับ rollout ทีละ 10%
> - อัปเดต dependency และ lockfile ให้ตรงกับเวอร์ชันใหม่
>
> ### ⚠️ Breaking change: Deep link
> Config ของ deep link ใช้รูปแบบเดิมไม่ได้แล้ว ต้อง migrate ตามนี้
>
> ```diff
> - <config เดิม>
> + <config ใหม่>
> ```
>
> - ตรวจสอบ URL scheme / universal link / app link ที่ใช้อยู่ว่า map กับ route ใหม่ครบ
> - ถ้ามี deep link ที่ถูกส่งออกไปแล้ว (เช่น แคมเปญ, push notification, อีเมล) ต้องเช็กว่ายังเปิดหน้าถูกต้อง
>
> ### Rollout plan
> 1. Merge โดย flag ปิดอยู่ (0%)
> 2. เปิดที่ 10% แล้วดู crash rate, navigation error และ deep link success rate
> 3. ถ้าปกติ ค่อยๆ ขยายตามขั้นที่ตกลงกัน
> 4. ถ้ามีปัญหา ปิด flag เพื่อ rollback ได้ทันที โดยไม่ต้อง release ใหม่
>
> ### การทดสอบ
> - [x] Unit test ผ่านทั้งหมด
> - [x] E2E test ผ่านบน iOS Simulator
> - [x] E2E test ผ่านบน Android Emulator
>
> ### สิ่งที่รีวิวเวอร์ควรดูเป็นพิเศษ
> - Config deep link ใหม่ และ route mapping
> - Logic ของ feature flag ว่าสลับระหว่าง navigation เดิมกับใหม่ได้ถูกต้อง
> - การเปลี่ยนแปลงใน lockfile ที่อาจกระทบ native dependency (ต้อง `pod install` ใหม่บน iOS)
>
> ---
> ผมใส่ placeholder `<...>` ไว้ตรงที่ไม่ทราบรายละเอียด เช่น ชื่อ library และ flag ถ้าบอกมา ผมแก้ให้ครบได้ครับ

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## slack-rollback

**คำขอ:** เขียนข้อความ Slack แจ้งทีมว่า hotfix 3.8.1 ที่ deploy ขึ้น production เมื่อชั่วโมงก่อนทำให้ latency ของ API ขึ้นเป็น 2 วินาที monitoring alert ดังแล้ว ตอนนี้ rollback ไป 3.8.0 แล้ว latency กลับมาปกติ กำลังหา root cause ใน log และ stack trace จะอัปเดตอีกทีบ่ายสาม

**คำตอบ 1**

> แจ้งทีมครับ hotfix 3.8.1 ที่ deploy ขึ้น production เมื่อชั่วโมงก่อนทำให้ latency ของ API ขึ้นไปถึง 2 วินาที monitoring alert ดังแล้ว ตอนนี้ rollback กลับไป 3.8.0 แล้ว latency กลับมาปกติ
>
> กำลังไล่หา root cause จาก log กับ stack trace อยู่ จะอัปเดตอีกทีบ่ายสามครับ

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> ```
> 🚨 [Incident] Hotfix 3.8.1 ทำให้ API latency สูง: rollback แล้ว
>
> สถานะ: Rollback ไป 3.8.0 เรียบร้อย latency กลับมาปกติแล้ว
>
> เกิดอะไรขึ้น
> • Hotfix 3.8.1 ถูก deploy ขึ้น production เมื่อประมาณ 1 ชั่วโมงก่อน
> • หลัง deploy API latency พุ่งขึ้นไปที่ ~2 วินาที จน monitoring alert ดัง
> • ทีมตัดสินใจ rollback ไป 3.8.0 และ latency กลับมาอยู่ในเกณฑ์ปกติแล้ว
>
> ตอนนี้
> • กำลังหา root cause จาก log และ stack trace
> • ระหว่างนี้ขอให้ hold การ deploy ใหม่ไปก่อน จนกว่าจะรู้สาเหตุ
>
> อัปเดตถัดไป: วันนี้ 15:00 น. ถ้ามีความคืบหน้าก่อนจะแจ้งใน thread นี้
> ```
>
> ถ้าอยากใส่จำนวน request ที่ได้รับผลกระทบ หรือช่วงเวลาที่ latency สูง (เช่น 13:10–13:45) บอกมาได้ เดี๋ยวเติมให้ครับ

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## explain-cicd-manager

**คำขอ:** อธิบายให้ผู้จัดการฝ่ายขาย (ไม่ใช่สายเทค) เข้าใจว่าทีมทำ CI/CD pipeline ไปเพื่ออะไร ทำไมต้องมี automated test, staging, code review และ feature flag ก่อน deploy ขึ้น production และมันช่วยลด bug กับ downtime ยังไง ขอไม่เกิน 2 ย่อหน้า

**คำตอบ 1**

> CI/CD pipeline คือ "สายพานตรวจคุณภาพ" ของโปรแกรม ก่อนที่ฟีเจอร์หรือการแก้ไขใหม่จะถึงมือลูกค้า ต้องผ่านด่านตรวจอัตโนมัติและด่านที่คนช่วยกันดูมาแล้วหลายชั้น แทนที่จะส่งขึ้นระบบจริงทันที แต่ละด่านมีหน้าที่ต่างกัน **Automated test** คือชุดคำสั่งที่ลองใช้งานระบบให้เราทุกครั้งที่มีการแก้โค้ด เช่น ลองสร้างใบเสนอราคา ลองล็อกอิน ลองชำระเงิน ถ้าของเดิมที่เคยใช้ได้พังจะรู้ทันทีภายในไม่กี่นาที **Code review** คือการให้เพื่อนร่วมทีมอีกคนอ่านและตรวจงานก่อนรวมเข้าระบบ เหมือนมีคนช่วยพิสูจน์อักษรก่อนพิมพ์ใบเสนอราคาส่งลูกค้า ส่วน **Staging** คือระบบจำลองที่หน้าตาและการทำงานเหมือนระบบจริงทุกอย่าง แต่ไม่มีลูกค้าใช้อยู่ ทีมจึงลองของใหม่ได้เต็มที่โดยไม่กระทบใคร
>
> ส่วน **Feature flag** คือสวิตช์เปิด-ปิดฟีเจอร์ ทีมสามารถ deploy โค้ดขึ้นระบบจริงไปก่อน แต่ยังไม่เปิดให้ใช้ แล้วค่อยเปิดให้ลูกค้าบางกลุ่มลองก่อน ถ้าพบปัญหาก็กดปิดได้ทันทีโดยไม่ต้องรอแก้โค้ดหรือ deploy ใหม่ รวมทั้งหมดนี้ช่วยลด bug เพราะปัญหาถูกจับได้ตั้งแต่ก่อนถึงลูกค้า และลด downtime เพราะถ้าพลาดก็ย้อนกลับได้เร็ว ผลที่ฝ่ายขายเห็นได้คือ ระบบล่มน้อยลง ลูกค้าเจอปัญหากลางการใช้งานหรือช่วงสาธิตน้อยลง ฟีเจอร์ใหม่ที่ลูกค้าขอออกได้เร็วและมั่นใจกว่าเดิม และมีเรื่องให้เล่าในการขายว่าระบบเราเสถียรและเชื่อถือได้

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> ทีมทำ CI/CD pipeline เพื่อให้ฟีเจอร์ใหม่และการแก้ไขไปถึงลูกค้าได้เร็วและไม่พัง ลองนึกถึงสายพานตรวจคุณภาพในโรงงาน ของทุกชิ้นต้องผ่านด่านตรวจเหมือนกันทุกครั้ง ไม่ต้องพึ่งความระมัดระวังของใครคนใดคนหนึ่ง ด่านแรกคือการทดสอบอัตโนมัติ ระบบจะเช็กหลายร้อยจุดในไม่กี่นาทีว่าของเดิมที่เคยใช้ได้ยังใช้ได้อยู่ไหม ด่านต่อมาคือให้เพื่อนร่วมทีมอีกคนอ่านตรวจงาน เพราะคนเขียนเองมักมองไม่เห็นจุดพลาดของตัวเอง จากนั้นเอางานไปลองบนระบบจำลองที่เหมือนของจริงทุกอย่าง แต่ยังไม่มีลูกค้าตัวจริงใช้ ถ้าจะพังก็ให้พังตรงนี้ ไม่ใช่ต่อหน้าลูกค้า
>
> ด่านสุดท้ายคือ "สวิตช์เปิดปิดฟีเจอร์" ทีมปล่อยของขึ้นระบบจริงโดยปิดสวิตช์ไว้ก่อน แล้วค่อยเปิดให้ลูกค้าทีละกลุ่มเล็กๆ ถ้าเจอปัญหาก็ปิดสวิตช์ได้ในไม่กี่วินาที ไม่ต้องรอแก้ทั้งระบบ ผลคือบั๊กส่วนใหญ่ถูกจับได้ก่อนถึงมือลูกค้า ส่วนที่หลุดไปก็กระทบแค่วงแคบและแก้ได้เร็ว ระบบล่มจึงน้อยลงและสั้นลง สำหรับงานขาย คุณเดโมให้ลูกค้าได้มั่นใจขึ้น ลูกค้าไม่เจอระบบล่มในช่วงสำคัญ และทีมออกฟีเจอร์ใหม่ที่ลูกค้าถามหาได้ถี่ขึ้นโดยไม่ต้องแลกกับความเสี่ยง

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## email-client-api

**คำขอ:** เขียนอีเมลภาษาไทยถึงลูกค้า (ทีม IT ของธนาคารที่ใช้ API ของเรา) แจ้งว่า endpoint v1 จะ deprecate วันที่ 30 พ.ย. ให้ migrate ไป v2 ซึ่งเปลี่ยน authentication เป็น OAuth, เพิ่ม rate limit 600 request ต่อนาที และ webhook ส่ง payload รูปแบบใหม่ เรามี sandbox ให้ทดสอบและแนบ changelog ไว้ ผมใช้ครับ

**คำตอบ 1**

> **หัวข้อ:** แจ้งยกเลิก API v1 วันที่ 30 พ.ย. 2569 และขอให้ migrate ไป v2
>
> เรียน ทีม IT [ชื่อธนาคาร]
>
> ขอแจ้งว่าเราจะยกเลิกการให้บริการ API endpoint v1 (deprecate) ในวันที่ **30 พฤศจิกายน 2569** หลังจากวันดังกล่าว v1 จะไม่สามารถใช้งานได้ จึงขอให้ทีมของท่านย้ายไปใช้ v2 ก่อนกำหนด
>
> **สิ่งที่เปลี่ยนแปลงใน v2**
>
> 1. **Authentication:** เปลี่ยนมาใช้ OAuth
> 2. **Rate limit:** กำหนดไว้ที่ 600 request ต่อนาที กรุณาตรวจสอบว่าปริมาณการเรียกใช้งานของระบบท่านอยู่ในเกณฑ์นี้ หากมี peak ที่สูงกว่านี้ รบกวนแจ้งให้เราทราบล่วงหน้า
> 3. **Webhook:** payload เปลี่ยนเป็นรูปแบบใหม่ ระบบที่รับ webhook ต้องปรับ parsing ให้รองรับ
>
> **การทดสอบ**
>
> เรามี sandbox สำหรับทดสอบ v2 โดยเฉพาะ ท่านสามารถทดสอบการขอ token ด้วย OAuth การเรียก API และการรับ webhook แบบใหม่ได้ก่อนขึ้นระบบจริง
> - Sandbox: [ลิงก์ sandbox]
> - เอกสาร: [ลิงก์เอกสาร]
>
> รายละเอียดการเปลี่ยนแปลงทั้งหมดอยู่ใน changelog ที่แนบมากับอีเมลนี้
>
> **ขั้นตอนที่แนะนำ**
>
> 1. ศึกษา changelog และประเมินส่วนที่ต้องแก้ในระบบของท่าน
> 2. ปรับระบบและทดสอบบน sandbox
> 3. ขึ้นระบบจริงก่อนวันที่ 30 พฤศจิกายน 2569
>
> หากมีข้อสงสัย ต้องการข้อมูลเพิ่มเติม หรือพบปัญหาระหว่างการ migrate ติดต่อผมได้โดยตรงที่ [อีเมล/เบอร์โทร] หรือทีม support ที่ [ช่องทางติดต่อ] ทีมเรายินดีช่วยเหลือจนการย้ายระบบเสร็จสมบูรณ์
>
> ขอบคุณสำหรับความร่วมมือครับ
>
> ขอแสดงความนับถือ
> [ชื่อ-นามสกุล]
> [ตำแหน่ง]
> [ชื่อบริษัท]
>
> **ไฟล์แนบ:** changelog v2
>
> ---
>
> ผมใส่ปี พ.ศ. 2569 ตามวันที่ปัจจุบัน ถ้า deadline ตรงกับปีอื่นให้แก้ได้เลยครับ ส่วนที่เป็น [ ] ต้องเติมเอง ถ้าอยากให้ระบุรายละเอียดเพิ่ม เช่น OAuth grant type หรือวันที่เปิด sandbox บอกผมได้ครับ

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> ร่างนี้ใช้ครับตามที่ตั้งไว้ และใส่ปี 2569 ให้จากวันที่วันนี้ ส่วนลิงก์และชื่อผู้ติดต่อเว้นเป็น placeholder ให้เติม
>
> ---
>
> เรื่อง: แจ้ง deprecate API v1 วันที่ 30 พ.ย. 2569 และขอให้ migrate ไป v2
>
> เรียน ทีม IT [ชื่อธนาคาร]
>
> endpoint v1 ของ API เราจะเป็น deprecated ตั้งแต่วันที่ 30 พ.ย. 2569 รบกวนทีมวางแผน migrate ไปใช้ v2 ก่อนวันดังกล่าวครับ
>
> v2 มีสิ่งที่เปลี่ยนจาก v1 3 เรื่อง
> - authentication เปลี่ยนเป็น OAuth
> - เพิ่ม limit ที่ 600 request ต่อนาที
> - webhook ส่ง payload รูปแบบใหม่ ทีมที่รับ webhook อยู่ต้องปรับส่วน parse ข้อมูลด้วย
>
> ทีมสามารถทดสอบกับ v2 ได้ที่ sandbox ของเรา [ลิงก์ sandbox] ส่วนรายละเอียดการเปลี่ยนแปลงทั้งหมดอยู่ใน changelog ที่แนบมาครับ
>
> รบกวนแจ้งกลับภายใน [วันที่] ว่าทีมมีแผน migrate เมื่อไร และมีส่วนไหนที่ต้องการให้เราช่วย หากติดปัญหาระหว่างทดสอบ ติดต่อได้ที่ [อีเมล/เบอร์ติดต่อ] ครับ
>
> ขอแสดงความนับถือ
> [ชื่อ-นามสกุล]
> [ตำแหน่ง] บริษัท [ชื่อบริษัท]

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## onboarding-doc

**คำขอ:** เขียน section ภาษาไทยในเอกสาร onboarding dev ใหม่ เรื่อง workflow ของทีม: ตั้งชื่อ branch แบบ feature/JIRA-123, commit message แบบ conventional commits, เปิด PR เข้า develop, ต้องมี reviewer 2 คน approve, CI ต้องผ่าน lint, unit test และ build, deploy ขึ้น staging อัตโนมัติหลัง merge, release ขึ้น production ทุกวันพฤหัสผ่าน release branch

**คำตอบ 1**

> ## Workflow การทำงานของทีม
>
> ส่วนนี้อธิบายขั้นตอนตั้งแต่เริ่มงานจนถึงขึ้น production ทุกคนในทีมใช้แบบเดียวกัน
>
> ### ภาพรวม
>
> ```
> feature/JIRA-123 → PR เข้า develop → review + CI → merge → staging (อัตโนมัติ) → release branch → production (ทุกวันพฤหัสบดี)
> ```
>
> ### 1. ตั้งชื่อ branch
>
> ใช้รูปแบบ `feature/<JIRA-KEY>` โดยอ้างอิง ticket ใน Jira เช่น
>
> ```bash
> git checkout develop
> git pull origin develop
> git checkout -b feature/JIRA-123
> ```
>
> - แตก branch จาก `develop` ที่อัปเดตล่าสุดเสมอ
> - 1 ticket ต่อ 1 branch เพื่อให้ trace งานย้อนกลับไปหา ticket ได้ง่าย
>
> ### 2. Commit message
>
> ใช้ [Conventional Commits](https://www.conventionalcommits.org/) ในรูปแบบ
>
> ```
> <type>(<scope>): <description>
> ```
>
> | type | ใช้เมื่อ |
> |---|---|
> | `feat` | เพิ่มฟีเจอร์ใหม่ |
> | `fix` | แก้ bug |
> | `docs` | แก้เอกสาร |
> | `refactor` | ปรับโครงสร้างโค้ดโดยพฤติกรรมไม่เปลี่ยน |
> | `test` | เพิ่มหรือแก้ test |
> | `chore` | งานจุกจิก เช่น อัปเดต dependency, แก้ config |
>
> ตัวอย่าง
>
> ```
> feat(auth): เพิ่มการ login ด้วย Google
> fix(cart): แก้ยอดรวมผิดเมื่อใช้คูปองซ้อนกัน
> ```
>
> - เขียน description สั้นและชัด บอกว่า "ทำอะไร"
> - ถ้าเป็น breaking change ให้ใส่ `!` หลัง type เช่น `feat(api)!: เปลี่ยน response format`
>
> ### 3. เปิด Pull Request
>
> - เปิด PR จาก `feature/JIRA-xxx` เข้า **`develop`** เท่านั้น ห้ามเปิดเข้า `main` หรือ release branch โดยตรง
> - ใส่ JIRA key ในชื่อ PR เช่น `feat(auth): เพิ่มการ login ด้วย Google (JIRA-123)`
> - ในคำอธิบาย PR ให้ระบุว่าแก้อะไร ทำไมถึงแก้ และวิธีทดสอบ
> - PR ควรมีขนาดเล็กพอให้ review จบได้ภายในรอบเดียว
>
> ### 4. Code Review
>
> - ต้องมี reviewer **อย่างน้อย 2 คน approve** ก่อน merge
> - ถ้ามี comment ให้แก้แล้ว push เพิ่มใน branch เดิม แล้วแจ้ง reviewer ให้ดูอีกรอบ
> - ผู้เขียน PR ห้าม approve งานตัวเอง
>
> ### 5. CI Checks
>
> PR จะ merge ได้ต่อเมื่อ CI ผ่านครบทั้ง 3 ขั้นตอน
>
> 1. **Lint** ตรวจ code style และข้อผิดพลาดเบื้องต้น
> 2. **Unit test** ทุก test ต้องผ่าน
> 3. **Build** build สำเร็จโดยไม่มี error
>
> ถ้า CI ไม่ผ่าน ให้แก้ก่อนขอ review ใหม่ ห้าม merge ข้าม
>
> ### 6. Deploy ขึ้น Staging
>
> เมื่อ merge เข้า `develop` แล้ว ระบบจะ deploy ขึ้น **staging อัตโนมัติ** ไม่ต้องสั่งเอง หลัง deploy เสร็จ ให้ผู้เขียน PR ตรวจงานบน staging อีกครั้งว่าทำงานถูกต้อง
>
> ### 7. Release ขึ้น Production
>
> เรา release ขึ้น production **ทุกวันพฤหัสบดี** ผ่าน release branch
>
> 1. แตก release branch จาก `develop` ก่อนถึงรอบ release
> 2. ทดสอบบน staging ว่า branch นี้พร้อมใช้งาน
> 3. ถ้าเจอ bug ให้แก้ใน release branch แล้วนำกลับไป merge เข้า `develop` ด้วย
> 4. deploy release branch ขึ้น production ในวันพฤหัสบดี
>
> ### Checklist ก่อนเปิด PR
>
> - [ ] ชื่อ branch เป็น `feature/JIRA-xxx`
> - [ ] commit message เป็นไปตาม Conventional Commits
> - [ ] lint, unit test และ build ผ่านบนเครื่องแล้ว
> - [ ] PR เปิดเข้า `develop`
> - [ ] มีคำอธิบายและ JIRA key ใน PR
>
> ---
>
> มีจุดที่ผมเดาเอง และอยากให้ตรวจก่อนใส่ในเอกสารจริง
>
> - **ชื่อ release branch** ผมไม่ได้กำหนดรูปแบบ เช่น `release/2026-10-29` หรือ `release/1.4.0` ถ้าทีมมีรูปแบบอยู่แล้วบอกได้เลย
> - **การ merge release กลับ** ผมเขียนว่า merge กลับเข้า `develop` ถ้าทีมมี `main` เป็น branch production ด้วย ควรเพิ่มขั้นตอน merge release เข้า `main` และติด tag
> - **วิธีทำ hotfix** ที่ต้องแก้ production ระหว่างสัปดาห์ ยังไม่ได้ระบุไว้ ถ้าต้องการ ผมเพิ่มหัวข้อนี้ให้ได้

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> ผมไม่ได้ระบุชื่อ release branch กับขั้นตอนหลังขึ้น production (เช่น merge กลับ develop) เพราะคุณยังไม่ได้บอก ถ้าทีมมีกฎเพิ่มให้เติมในหัวข้อ 7
>
> ## Workflow การทำงานของทีม
>
> งานทุกชิ้นเดินตามลำดับนี้: เปิด branch → commit → เปิด PR เข้า `develop` → review → CI ผ่าน → merge → deploy ขึ้น staging อัตโนมัติ → release ขึ้น production ทุกวันพฤหัสบดี
>
> ### 1. ตั้งชื่อ branch
>
> ตั้งชื่อตามรูปแบบ `feature/JIRA-123` โดยใช้เลข ticket ของงานนั้น เพื่อให้ย้อนจาก branch ไปหา ticket ได้ทันที
>
> ```bash
> git checkout develop
> git pull
> git checkout -b feature/JIRA-123
> ```
>
> ### 2. เขียน commit message
>
> ใช้ [Conventional Commits](https://www.conventionalcommits.org/) ในรูปแบบ `type(scope): คำอธิบายสั้น ๆ`
>
> | type | ใช้เมื่อ |
> |---|---|
> | `feat` | เพิ่มฟีเจอร์ใหม่ |
> | `fix` | แก้บั๊ก |
> | `docs` | แก้เอกสาร |
> | `refactor` | ปรับโค้ดโดยพฤติกรรมไม่เปลี่ยน |
> | `test` | เพิ่มหรือแก้ test |
> | `chore` | งานอื่น ๆ เช่น อัปเดต dependency |
>
> ตัวอย่าง
>
> ```text
> feat(checkout): เพิ่มการชำระเงินด้วย QR
> fix(auth): แก้ token หมดอายุแล้วไม่ redirect ไปหน้า login
> ```
>
> ### 3. เปิด PR เข้า develop
>
> - เปิด PR จาก branch ของตัวเองเข้า `develop` เท่านั้น
> - ใส่เลข ticket ในชื่อ PR และเขียนใน description ว่าเปลี่ยนอะไร เพราะอะไร
> - ทดสอบงานตัวเองให้เรียบร้อยก่อนขอ review
>
> ### 4. Review
>
> - ต้องมี reviewer 2 คน approve ก่อน merge
> - ถ้ามี comment ให้แก้แล้ว push เพิ่มใน branch เดิม แล้วแจ้ง reviewer ให้ดูอีกรอบ
>
> ### 5. CI
>
> PR ต้องผ่านครบ 3 ขั้นนี้ถึงจะ merge ได้
>
> 1. lint
> 2. unit test
> 3. build
>
> ถ้า CI ไม่ผ่าน ให้เปิด log ดูขั้นที่ล้ม แก้ในเครื่อง แล้ว push ใหม่ CI จะรันซ้ำให้เอง
>
> ### 6. Merge และ deploy ขึ้น staging
>
> เมื่อ approve ครบ 2 คนและ CI ผ่านแล้ว merge PR เข้า `develop` ได้เลย หลัง merge ระบบจะ deploy ขึ้น staging ให้อัตโนมัติ ไม่ต้องสั่งเอง ให้เช็กงานของตัวเองบน staging อีกรอบ
>
> ### 7. Release ขึ้น production
>
> - ทีม release ขึ้น production ทุกวันพฤหัสบดี
> - การ release ทำผ่าน release branch ที่ตัดจาก `develop` ไม่ได้ deploy จาก `develop` ตรง ๆ
> - งานที่ merge เข้า `develop` หลังตัด release branch จะไปอยู่ในรอบพฤหัสบดีถัดไป
>
> ถ้าไม่แน่ใจว่าต้องทำอะไรในขั้นไหน ถามในช่องทีมได้เลย

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____

---

## retro-summary

**คำขอ:** สรุป sprint retrospective เป็นภาษาไทยจากโน้ตนี้: 'velocity 34 story points (target 40). blockers: backend API late 3 days, flaky e2e tests. carry-over: 2 stories. went well: pair programming, faster code review. action items: add contract test with backend (owner: Bank), stabilize Maestro tests (owner: Nok), limit WIP to 3 tickets per dev'

**คำตอบ 1**

> ## สรุป Sprint Retrospective
>
> **Velocity:** 34 story points (เป้าหมาย 40) ต่ำกว่าเป้า 6 points
>
> **Blockers**
> - Backend API ส่งมอบช้า 3 วัน
> - E2E tests ไม่เสถียร (flaky)
>
> **Carry-over:** 2 stories
>
> **สิ่งที่ไปได้ดี**
> - Pair programming
> - Code review เร็วขึ้น
>
> **Action Items**
> | งาน | Owner |
> |---|---|
> | เพิ่ม contract test กับ backend | Bank |
> | ทำให้ Maestro tests เสถียร | Nok |
> | จำกัด WIP ไม่เกิน 3 tickets ต่อ dev | ทั้งทีม |
>
> **ภาพรวม:** velocity ไม่ถึงเป้าหลักๆ เพราะต้องรอ backend API และ e2e tests ที่ไม่เสถียร ทำให้งานค้าง 2 stories ข้าม sprint ส่วนข้อดีคือการทำ pair programming และ code review ที่เร็วขึ้น action items ที่วางไว้ตรงกับ blocker ทั้งสองข้อ

จุดที่สะดุดในคำตอบ 1: ____

**คำตอบ 2**

> **สรุป Sprint Retrospective**
>
> **Velocity:** ทำได้ 34 story point จากเป้า 40
>
> **Blocker**
> - backend API ส่งช้ากว่ากำหนด 3 วัน
> - e2e test ไม่เสถียร (flaky)
>
> **Carry-over:** 2 story ยกไป sprint หน้า
>
> **ที่ไปได้ดี**
> - pair programming
> - review โค้ดเร็วขึ้น
>
> **Action item**
> - เพิ่ม contract test กับ backend (owner: Bank)
> - ทำให้ Maestro test เสถียรขึ้น (owner: Nok)
> - จำกัด WIP ไม่เกิน 3 ticket ต่อ developer
>
> ตอนนี้ action item สองข้อแรกมี owner แล้ว แต่ข้อ limit WIP ยังไม่มี owner และยังไม่มีวันที่ของทั้งสามข้อ

จุดที่สะดุดในคำตอบ 2: ____

เลือก: ____  ·  เหตุผลสั้น ๆ: ____
