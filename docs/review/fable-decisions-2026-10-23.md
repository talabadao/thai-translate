# การตัดสินใจรอบแก้ถัดไปของ thai-native (0.2.2) · Fable 5.1 · 23 ต.ค. 2569

เอกสารนี้คือรายการแก้ที่ผู้ลงมือ (Opus) ทำตามได้ทันที ทุกข้อผูกกับหลักฐาน ไม่มีการเขียนใหม่ทั้งไฟล์

หลักฐานที่อ่าน: `docs/review/fable-audit-2026-10-23.md` (43 ข้อ) · `docs/review/judge-reasons-2026-10-23.md` (เหตุผล judge ทุกคำตัดสินที่ plugin ไม่ชนะ) · `bench/results/k3-*.md`, `k1-*.md`, `session-2026-10-23/report.md` · คำตอบดิบใน `bench/results/*-v2*/raw/plugin-nocards/*.jsonl` (ดู hook note และสิ่งที่โมเดลเห็นจริงใน 90 คำตอบ) · โจทย์ใน `bench/tasks*.json` · กฎปัจจุบันใน `skills/thai-writing/` และ `docs/DESIGN.md`

## 1. สรุปการตัดสินใจ

สิ่งที่หลักฐานบอกชัด

1. **plugin ชนะเกณฑ์ "เป็นธรรมชาติ" และ "ทำตามโจทย์" แต่แพ้ "ระดับภาษา" และ "ศัพท์เทคนิค"** (Fable register 6–16, terms 10–19 · Opus register 7–28, terms 20–27) ทั้งสองเกณฑ์ที่แพ้มีสาเหตุที่ชี้ตัวได้จากคำตอบดิบ ไม่ใช่เรื่องรสนิยมของ judge
2. **ศัพท์แพ้เพราะ prompt hook เองดันคำแปลทางการเข้า context** บรรทัด `formal writing for technical readers (first mention only): refactor→ปรับโครงสร้างโค้ด (refactor) · …` ปรากฏใน hook ของ 78 จาก 90 คำตอบ และโมเดลหยิบคำจากบรรทัดนี้ไปใช้ในเอกสารระดับทีม/ธุรกิจ **21 จาก 90 คำตอบ** ตรงกับที่ judge quote ทุกคำ: postmortem 3/3 (การลองซ้ำ, การแจ้งเตือน (push notification)), qa-test-plan 3/3 (การทดสอบซ้ำ (regression), การทดสอบเพื่อการยอมรับ), tr-api-doc 3/3 (คำขอ (request), ขีดจำกัด, ระบบทดสอบแยก, อีเวนต์), email-client-api 3/3 (ระบบทดสอบแยกจากระบบจริง (sandbox), บันทึกการเปลี่ยนแปลง (changelog)), onboarding-doc 3/3 (เวิร์กโฟลว์, ออกเวอร์ชัน, ระบบจริง (production)), pr-desc-upgrade 2/3 (ปรับโครงสร้างโค้ด (refactor), การทดสอบตั้งแต่ต้นจนจบ), slides-sprint-review 1/3 (คู่ค้า, อัตราแอปหยุดทำงาน), meeting-notes 1/3 (การแนะนำการใช้งานครั้งแรก (onboarding)), email-exec-incident และ tr-readme-contrib อย่างละ 1/3 · การแก้ `term_bucket` ใน 0.2.1 ไม่ได้แตะจุดนี้ เพราะ hook ส่ง team policy อยู่แล้วตั้งแต่แรก (`base_reg` เป็น team เมื่อ register=auto) ตัวการคือบรรทัด formal ที่ 0.2.1 แค่เปลี่ยนคำนำหน้า ส่วนคำแปลยังอยู่ใน context เหมือนเดิม
3. **ระดับภาษาแพ้เพราะไม่มีคำลงท้ายและมีหมายเหตุท้ายร่าง** arm ของ bench ไม่ได้ตั้ง particle และโมเดลถามไม่ได้ จึงเขียนแบบไม่ระบุเพศแล้วแปะ `(ใส่ ครับ หรือ ค่ะ ท้ายข้อความได้เลย)` ส่วน base-hint เดา ครับ ไปเลยและ judge ให้คะแนน: email-exec-incident 6/6 คำตัดสินพูดเรื่องนี้ ("ไม่มีคำลงท้ายและปิดว่า 'ขอบคุณมาก' ซึ่งดูลำลองไป"), slack-ask-senior 5/5, slack-decline-pm 4/4, jira-blocked 2/2, line-team-dinner ("หมายเหตุครับ/ค่ะไม่จำเป็น"), pr-review-junior ("คำอธิบายเรื่อง ครับ/ค่ะ กับ blocking เกะกะท้ายข้อความ") · แม่แบบไม่ระบุเพศของ SKILL ขั้นตอน 2 เองก็สั่งให้ปิดอีเมลด้วย "ขอบคุณมาก" ซึ่งเป็นต้นเหตุตรง ๆ ของคำวิจารณ์ในอีเมลถึง director
4. **ที่เหลือคือตัวอย่างใน reference ที่โมเดลลอกมาตรง ๆ และช่องว่างในกฎ** "อีเมลนี้แจ้งเพื่อทราบ ยังไม่ต้องตัดสินใจอะไรครับ" (email.md:78) โผล่ในคำตอบและ judge ทั้งสองตัวว่าแปลก · "แจ้งทีมครับ …" (ตัวอย่างแรกใน SKILL.md) กลายเป็น "แจ้งทีมหน่อย" ที่อ่านเหมือนคำสั่ง (slack-rollback 3 คำตัดสิน) · ประกาศ "อย่างเป็นทางการ" เขียนด้วย ถ้า/ใครมีเรื่องลา เพราะโมเดลไม่เปิด docs.md เลยทั้ง 3 รอบ (announce-maintenance แพ้ register 5 คำตัดสิน) · สไลด์เว้นช่อง [ระบุ] มากและหน้า 1–2 ซ้ำตัวเลขเดิม (slides-proposal 3/3, slides-sprint-review 5) · หมายเหตุท้ายคำตอบที่ SKILL ห้ามแล้วแต่โมเดลยังเขียน (8 คำตัดสิน)
5. **สิ่งที่ไม่ต้องแก้**: `prompt_cards` ปิดต่อ (k1-cards-vs-nocards ไม่ต่าง) · กฎ "ไม่เติมสิ่งที่ไม่ได้ขอ" ทำงานดี (task 40–10) · ศัพท์ระดับทีมใน glossary ถูกต้องเกือบทั้งหมด (ปัญหาอยู่ที่ช่องทางส่ง ไม่ใช่ข้อมูล)

ทิศทาง: แก้ที่ hook, glossary, reference และ lint ก่อน · SKILL.md แก้เฉพาะ 7 จุดที่หลักฐานชี้ และตัดส่วนที่โมเดลไม่เคยใช้ (คำสั่ง lint/terms ที่โมเดลรัน 0 จาก 90 ครั้ง) มาจ่ายงบ ร่างแล้ววัดด้วย `tools/check_skills.py` ได้ ≈3,197 token เท่าเดิม (ข้อความสุดท้ายอยู่ท้ายส่วน 3)

จำนวนรายการแก้: **P0 5 · P1 13 · P2 7 รวม 25** · ข้อเสนอจาก audit ที่ไม่รับ 5 ข้อ (ส่วน 4)

## 2. คำตัดสินประเด็นที่เถียงกันได้

### (a) ไม่รู้คำลงท้ายและถามไม่ได้ จะเขียนอย่างไร

**คำตัดสิน: ยังไม่เดาเพศ แต่เลิกทำให้การไม่เดาดูเหมือนความบกพร่อง** สี่อย่างพร้อมกัน

1. คง "ไม่ใส่คำลงท้ายที่ระบุเพศ ไม่เดาจากชื่อ" เพราะ ครับ ที่ผิดเพศในร่างที่ผู้ใช้วางส่งทันทีเสียหายกว่าร่างที่ไม่มีคำลงท้าย และ bench แสดงว่า base-hint "ชนะ" เกณฑ์นี้ด้วยการเดา ครับ ซึ่งผิดราวครึ่งหนึ่งของผู้ใช้จริง (PM, QA, designer หญิงจำนวนมาก)
2. **เปลี่ยนแม่แบบไม่ระบุเพศให้สุภาพพอดีกับผู้อ่าน** อีเมลปิดด้วย ขอแสดงความนับถือ (ภาษาเขียนไทยที่ไม่ต้องมี ครับ/ค่ะ อยู่แล้ว) ไม่ใช่ ขอบคุณมาก · แชตถึงผู้ใหญ่ใช้ พี่ + ชื่อ, รบกวน…หน่อยนะ, ขอบคุณมาก · เอกสาร ticket สไลด์ ไม่ต้องมีคำลงท้ายอยู่แล้ว จึงไม่มีอะไรต้องชดเชย (D02)
3. **หมายเหตุเรื่องคำลงท้าย ใส่เฉพาะแชตและอีเมลถึงผู้ใหญ่หรือลูกค้า เป็นบรรทัดเดียวก่อนร่าง** `(ร่างนี้ยังไม่ใส่ ครับ หรือ ค่ะ บอกได้ว่าใช้คำไหน)` ไม่ใส่ท้ายร่าง ไม่ใส่ในเอกสาร ticket สไลด์ และกลุ่ม LINE (judge ว่า "แปลก" "เกะกะ" ทุกครั้งที่เจอในงานเหล่านี้) บรรทัดนี้ยังข้าม Stop gate ได้เพราะเข้ารูป "พูดถึงคำลงท้าย" ใน `thai_gate.py:38`
4. **ทางแก้จริงคือการถาม** ซึ่งมีอยู่แล้ว 2 ชั้น (userConfig ตอนติดตั้ง, AskUserQuestion ครั้งแรกใน session) bench จึงต้องวัดสถานะที่ผู้ใช้ตั้งค่าแล้ว (`plugin-krap`) เป็น arm หลัก และวัด arm ที่ไม่ตั้งเป็นกรณีขอบ (ส่วน 5)

### (b) ผู้บริหารในบริษัทเทค แปลศัพท์หรือคงอังกฤษ

**คำตัดสิน: หัวหน้าฝ่าย director CTO ของบริษัทเทค และทีม IT ของลูกค้า เป็นผู้อ่านสายเทค ใช้ศัพท์อังกฤษของทีม แต่เปิดด้วยผลกระทบ** "ภาษาธรรมดาไม่มีวงเล็บ" เหลือไว้สำหรับผู้อ่านนอกสายเทคจริง ๆ (ผู้ใช้แอป ฝ่ายขาย ฝ่ายการตลาด ลูกค้าฝั่งธุรกิจ) หรือเมื่อผู้ใช้บอกว่า "ไม่ใช่สายเทค"

หลักฐาน: email-exec-incident ที่ plugin แปล certificate/payment gateway ถูกตำหนิ (Fable r1 ทั้งสองลำดับ) ส่วนรอบที่คงอังกฤษแพ้เพราะคำลงท้าย ไม่ใช่ศัพท์ · slides-sprint-review ถึง "หัวหน้าฝ่าย" judge ทั้งสองตัวว่าแปล crash rate/partner "โดยไม่จำเป็น" · email-client-api ถึง "ทีม IT ของธนาคาร" แพ้ terms 3/4 เพราะวงเล็บอธิบาย sandbox/changelog · ในทางกลับกัน tr-incident-exec และ explain-cicd-manager ที่โจทย์บอกชัดว่า "ไม่ใช่สายเทค" plugin ชนะด้วยภาษาธรรมดา (Fable 3/3 และ +0.67) กฎจึงต้องแยกสองกลุ่มนี้ด้วย "สิ่งที่ผู้ใช้บอก" ไม่ใช่ตำแหน่ง (D04 แก้ SKILL ขั้นตอน 4, hook, vocabulary.md ข้อ 7)

### (c) ข้อเท็จจริงจากผู้ใช้ที่ผิด (เสาร์ 1 พ.ย. 2569 เป็นวันอาทิตย์)

**คำตัดสิน: คงตามที่ผู้ใช้ให้ แล้วบอกในบรรทัดเดียวก่อนร่างพร้อมทางเลือกที่เป็นไปได้ ไม่แก้เองเงียบ ๆ ไม่เว้นช่อง ไม่แต่งวันใหม่**

เหตุผล: judge แตกกันพอดี (Opus ให้ฝั่งเว้นช่องชนะ 2 ครั้ง Fable ให้ฝั่งใส่ตามคำขอแล้วเตือนชนะ 1 ครั้ง) แต่ทั้งคู่ตำหนิการเดาวันใหม่ ("8 พ.ย. ผิด เป็นวันอาทิตย์") และ Fable ชี้ว่าประกาศที่มี [วันที่] "ไม่สมบูรณ์" ใช้ส่งไม่ได้ · กฎ "ไม่แต่งข้อเท็จจริง" ของ plugin ครอบคลุมทั้งการแก้เองและการลบ (ทั้งสองคือการเปลี่ยนข้อมูลของผู้ใช้) · คนเดียวที่รู้ว่าผิดตรงวันหรือตรงวันที่คือผู้ใช้ และบรรทัด "เสาร์ 1 พ.ย. 2569 ไม่มีในปฏิทิน เสาร์คือ 31 ต.ค. อาทิตย์คือ 1 พ.ย. ร่างใช้ตามที่แจ้งไว้ก่อน" ตอบคำถามนั้นได้ในบรรทัดเดียว · เพิ่ม lint แบบ deterministic ตรวจวันกับวันที่ (D17) ไว้เป็น warn ไม่เข้า Stop gate เพราะต้นทางผิดอาจเป็นผู้ใช้ ไม่ควรบังคับให้โมเดลเขียนใหม่ (D07, D17)

### (d) เติมเนื้อหา หัวข้อ หรือช่องว่างที่ไม่ได้ขอ

**คำตัดสิน: คงกฎ "ไม่เติมสิ่งที่ไม่ได้ขอ" (ชนะ task 40–10) แต่ตีกรอบสองด้านที่ยังรั่ว** (1) placeholder ไม่เกิน 3 จุดต่อร่าง และใช้เฉพาะข้อมูลที่ผู้อ่านต้องการแต่ผู้ใช้ไม่ได้ให้ งานเสนอไอเดียและงานอธิบายเติมช่องว่างด้วยความรู้ทั่วไป (ข้อจำกัดของ Maestro, ตัวอย่าง YAML) ไม่ใช่ช่องว่าง (slides-proposal "เว้นช่องว่างเยอะจนต้องเติมเองมาก" 3/3 คำตัดสิน) (2) หลังร่างไม่มีอะไรเลย ก่อนร่างมีได้บรรทัดเดียวบอกสิ่งที่ต้องตรวจ ไม่มี "หมายเหตุ" เป็นข้อ ๆ ไม่อธิบายว่าทำไมเลือกคำนี้ ไม่อธิบายป้าย ไม่อธิบายคำลงท้าย ไม่ให้สองเวอร์ชัน (8 คำตัดสินตำหนิหมายเหตุท้าย และ base-hint ที่ให้ "สองเวอร์ชัน" ก็ถูกตำหนิเช่นกัน) · action item ใน postmortem ที่ตามมาจาก "บทเรียน" ที่ผู้ใช้ให้ ถือว่าอยู่ในโจทย์ ไม่ห้าม (D07, D16)

### (e) รอบภาษาอังกฤษใน session ที่โหลด skill แล้ว Claude เขียนโค้ดลงไฟล์แล้วรัน

**คำตัดสิน: ยอมรับเป็นข้อจำกัดใน 0.2.x ไม่ใช้งบ SKILL.md แก้ แต่วัดซ้ำหลังรอบนี้** หลักฐาน: dev-day รอบ en 3/3 session ของ plugin ทำ `cat > …/file.py` แล้ว `python3 -I …` (ไม่มี plugin 0/6) ค่าใช้จ่ายรอบนั้น 0.014→0.032 USD เวลา 7→18 วินาที คือราว 0.018 USD ต่อ session · การเพิ่มบรรทัดจำกัดขอบเขตใน SKILL.md ลองแล้วไม่ช่วย (`session-2026-10-23-scopeline`) · สมมติฐานที่เหลือคือ SKILL.md มีคำสั่ง `python3 …` หลายจุดทำให้โมเดลติดนิสัย "รันตรวจ" รอบนี้ตัดคำสั่งเหลือรูปสั้นและเหลือตัวเต็มจุดเดียว (D18) ถ้าวัดซ้ำแล้วยังเกิด 2/3 ขึ้นไป ให้ลองถอด `allowed-tools: Bash(python3:*)` ออกจาก frontmatter เป็นการทดลองถัดไป (ไม่ทำรอบนี้ เพราะกระทบ UX ของการขอสิทธิ์)

### (f) ลดต้นทุนรอบแรกโดยไม่เสียคุณภาพ

**คำตัดสิน: ต้นทุนรอบแรกมาจาก round trip ไม่ใช่ token จึงไม่ตัดเนื้อหา reference แต่ตัดสิ่งที่ไม่มีใครใช้และสิ่งที่ซ้ำ** ข้อเท็จจริงจาก 90 คำตอบ: เรียก Skill 87 ครั้ง อ่านไฟล์ genre 21 ครั้ง (email 7, slides 6, docs 4, ux 3, translation 1) รัน lint 0 ครั้ง รัน terms 0 ครั้ง ค่าเฉลี่ย 0.093 เทียบ 0.057 USD · การอ่านไฟล์ genre เกิดในงานที่เหมาะ (อีเมล สไลด์ เอกสาร UX) และ announce-maintenance ที่ไม่อ่านกลับแพ้ จึง**ไม่ลด**การอ่าน genre · สิ่งที่ตัดได้โดยไม่เสียอะไร: (1) hook note สั้นลงราว 40–60% เมื่อถอดบรรทัด formal (D01) ซึ่งเกิดทุกข้อความไทย (2) คำสั่ง lint/terms แบบเต็มใน SKILL.md ที่โมเดลไม่เคยรัน เหลือรูปสั้น (D18) (3) ไม่เพิ่มสิ่งใดที่ต้องอ่านเพิ่ม · ไม่แตะโครง skill-call เพราะเป็นสถาปัตยกรรม Agent Skills และ bench ยืนยันว่า plugin ชนะ base ธรรมดาชัด (15–3) ต้นทุนราว +0.035 USD ต่องานยอมรับได้ · วัดซ้ำด้วย session bench หลังแก้ (ส่วน 5)

## 3. รายการแก้

เรียงตามลำดับความสำคัญ ข้อความที่ใช้แทนอยู่ในหัวข้อ "ข้อความที่ใช้แทน" ถัดจากตาราง · "audit #" คือข้อใน `fable-audit-2026-10-23.md`

| ID | P | ไฟล์:ตำแหน่ง | แก้อะไร | หลักฐาน | เกณฑ์ที่คาดว่าดีขึ้น | ความเสี่ยง | วิธีตรวจ |
|---|---|---|---|---|---|---|---|
| D01 | P0 | `scripts/thai_native.py` `prompt_term_note` (บรรทัด ~1224–1262) | ถอดบรรทัดคำแปลทางการออกจาก hook note ทั้งหมด เหลือ pointer บรรทัดเดียว · เปลี่ยนบรรทัด "non-technical readers" ตาม (b) · เพิ่ม `PROMPT_HOOK_SKIP_TERMS = {"page","copy","resource"}` | คำแปลจากบรรทัดนี้รั่วเข้า 21/90 คำตอบ ตรงกับ judge quote ทุกคำ (ส่วน 1 ข้อ 2) · jira-blocked r3: hook `page→หน้า` → "เลขหน้า" ถูกตำหนิ 2 คำตัดสิน | terms (เป้า: Opus 20–27 → ไม่แพ้) · natural | โมเดลที่ต้องเขียนหนังสือทางการต้องรัน `terms --register formal` เอง (บรรทัด context บอกอยู่แล้ว) | unit test ใหม่ 2 ข้อ (ด้านล่าง) · หลังรัน bench: grep 21 สตริงคำแปลทางการในคำตอบ plugin ต้องเป็น 0/30 (จาก 7/30 ต่อรอบ) |
| D02 | P0 | `SKILL.md:25` (ขั้นตอน 2) | แม่แบบไม่ระบุเพศใหม่ (อีเมลปิด ขอแสดงความนับถือ, แชต พี่+ชื่อ/รบกวน…นะ) · หมายเหตุคำลงท้ายเฉพาะแชต/อีเมลถึงผู้ใหญ่หรือลูกค้า บรรทัดเดียวก่อนร่าง · เอกสาร ticket สไลด์ กลุ่ม: ไม่มี | ส่วน 1 ข้อ 3 (email-exec 6/6 "ปิดว่า ขอบคุณมาก ลำลองไป" · หมายเหตุ "แปลก/เกะกะ" ใน LINE, PR review, Jira, สไลด์) | register (เป้า: Opus 7–28 → ≥ 1:1 ใน arm ที่ไม่ตั้ง particle) | ยังไม่มีคำลงท้ายใน arm ที่ไม่ตั้ง particle (ยอมรับตาม (a)) | grep คำตอบ bench arm auto: สตริง "ยังไม่ใส่ ครับ หรือ ค่ะ" ต้องอยู่เฉพาะโจทย์ slack-ask-senior, slack-decline-pm, email-* (≤ 6/30) และอยู่ก่อนร่าง · "ขอบคุณมาก" ปิดอีเมลถึงผู้บริหาร = 0 |
| D03 | P0 | `references/vocabulary.md:14` | แก้ข้อความ bucket ให้ตรง `term_bucket()` | audit #2 · โค้ดกับเอกสารขัดกัน โมเดลที่อ่านไฟล์นี้จะแปลศัพท์ใน MoM/อีเมลธุรกิจ | terms | ไม่มี | อ่านทวน · `build_cards.py --check` ผ่าน |
| D04 | P0 | `SKILL.md:27` (ขั้นตอน 4) · `references/vocabulary.md:34` (ข้อ 7) · hook (รวมใน D01) | นิยามผู้อ่านนอกสายเทคใหม่ตาม (b) | (b) ทั้งหมด | terms · natural | อีเมลถึงผู้บริหารนอกสายเทคที่ผู้ใช้ไม่ได้บอก อาจได้ศัพท์อังกฤษ (ยอมรับ: เปิดด้วยผลกระทบชดเชย) | bench: email-exec-incident และ slides-sprint-review ไม่มี "ใบรับรอง", "อัตราแอปหยุดทำงาน", "คู่ค้า" · tr-incident-exec/explain-cicd-manager ยังไม่มีวงเล็บอังกฤษ |
| D05 | P0 | `references/genres/email.md:78` | ตัด "ยังไม่ต้องตัดสินใจอะไรครับ" | audit #12 · judge quote ประโยคนี้ตรง ๆ 2 คำตัดสิน (email-exec r1 Fable และ Opus) โมเดลลอกตัวอย่างมา | natural · register | ไม่มี | grep คำตอบ bench: "ยังไม่ต้องตัดสินใจ" = 0 |
| D06 | P1 | `SKILL.md:84` (ตัวอย่างแรก) | เปลี่ยนตัวเปิด "แจ้งทีมครับ" และปิดด้วย ครับ | audit #16 · slack-rollback 3 คำตัดสิน: "ขึ้นต้น 'แจ้งทีมหน่อย' เหมือนคำสั่ง" "ขึ้นต้น 'แจ้งทีม' แปลกและไม่มีคำลงท้าย" | natural · register | ไม่มี | grep คำตอบ: ไม่มีข้อความแชตขึ้นต้น "แจ้งทีม" |
| D07 | P1 | `SKILL.md:26, 31` (ขั้นตอน 3 และบรรทัดปิด workflow) | placeholder ≤ 3, ข้อเท็จจริงที่ดูผิดคงไว้แล้วบอกก่อนร่าง, งานเสนอ/อธิบายใช้ความรู้ทั่วไป · หลังร่างไม่มีอะไร ไม่มีหมายเหตุ/สองเวอร์ชัน | (c), (d) · slides-proposal 3/3 · หมายเหตุท้าย 8 คำตัดสิน · announce-maintenance | task · natural | สั้นเกินในงานที่ต้องการบริบท (ควบคุมด้วย "ความรู้ทั่วไป") | นับ `[` placeholder ต่อคำตอบ ≤ 3 · นับบรรทัดหลัง code block/ร่างสุดท้าย = 0 ใน ≥ 27/30 |
| D08 | P1 | `SKILL.md:28, 42` (ขั้นตอน 5 และตารางแถว docs) | เพิ่ม "announcement" ในรายการที่ต้องเปิดไฟล์ genre · ตารางระบุ ประกาศทางการ = formal | announce-maintenance แพ้ register 5 คำตัดสิน ("ใช้ 'ถ้า' 'ใครมีเรื่องลา' ลำลอง" "ชื่อเดือนย่อ") และไม่เปิด docs.md 3/3 | register | เพิ่ม 1 round trip เฉพาะงานประกาศ (ยอมรับ) | trace bench: announce-maintenance อ่าน docs.md · คำตอบไม่มี "ถ้า"/"ใครมี" และเดือนเขียนเต็ม |
| D09 | P1 | `references/genres/docs.md:26` (กฎ 3) และ `:90–93` (ตัวอย่างประกาศทางการ) | เพิ่มกฎประกาศทางการ (เรื่อง/เรียน, เดือนเต็มรูปเดียว, ชื่อหน่วยงานเดียว, หาก/ผู้ที่ แทน ถ้า/ใครมี) · แก้ตัวอย่างตาม audit #27 | audit #27 · judge: "สลับ ฝ่าย HR/ฝ่ายทรัพยากรบุคคล" "เขียนชื่อเดือนเต็มเหมาะกับประกาศ" | register | ไม่มี | `build_cards.py` (ตัวอย่างอยู่ใน card block) · lint ตัวอย่างผ่าน |
| D10 | P1 | `assets/glossary.csv:125–126` (`outage`, `down`) · `references/vocabulary.md` ตาราง "คำที่กระทบมากที่สุด" | th เป็น ระบบใช้งานไม่ได้ / ใช้งานไม่ได้ (เป็นกลางทุกระดับ) th_official ระบบขัดข้อง/ขัดข้อง usage บอกว่าแชตทีมใช้ ล่ม | audit #4 · tr-incident-exec Opus r1: "A ใช้ 'ล่ม' ซึ่งเป็นภาษาพูด" ถึงผู้บริหาร · hook ของโจทย์นั้นส่ง `outage→ระบบล่ม` | register | postmortem ภายในได้ "ใช้งานไม่ได้" แทน "ล่ม" (ยอมรับ ไม่ผิด) | `check-data` ผ่าน · `terms "outage"` ให้ ระบบใช้งานไม่ได้ |
| D11 | P1 | `assets/glossary.csv:34` (`feedback`) · `references/genres/docs.md:28` (กฎ 5) · `references/vocabulary.md:72` | policy keep_en (ทีมพิมพ์ feedback) formal_policy translate th=ความคิดเห็น · release notes ถึงผู้ใช้ใช้ ความคิดเห็น/แจ้งปัญหา | audit #13 · translate-release-notes และ tr-release-users: "ฟีดแบ็ก ลำลองเกินไป" 2 คำตัดสิน · slang.csv มี "ขอ feedback หน่อยครับ" | register · terms | ข้อความถึงผู้ใช้ที่โมเดลไม่ใช้กฎผู้อ่านนอกสายเทค อาจได้ "feedback" (docs.md กฎ 5 กันไว้) | `check-data` · bench translate-release-notes/tr-release-users ไม่มี "ฟีดแบ็ก" |
| D12 | P1 | `assets/glossary.csv:144` (`regression`) | th=การทดสอบถดถอย | audit #33 · qa-test-plan Opus r3: "'การทดสอบซ้ำ (regression)' ดูแข็งและไม่ตรงความหมาย" | terms | ไม่มี (team ยัง keep_en) | `check-data` |
| D13 | P1 | `references/translation.md:72` | Best regards ทางการ → ขอแสดงความนับถือ (ภายใน: ขอบคุณค่ะ) | audit #5 · email-exec r3 Opus: ฝั่งที่ปิด "ขอแสดงความนับถือ" ชนะ register | register | ไม่มี | อ่านทวน · build_cards |
| D14 | P1 | `references/genres/email.md:46` | รอคำตอบครับ → รบกวนแจ้งกลับภายใน [วัน] ด้วยครับ | audit #11 · email-client-delay: "ลงท้าย 'แจ้งได้เลย' ไม่สุภาพพอกับลูกค้า" | register | ไม่มี | อ่านทวน |
| D15 | P1 | `assets/patterns.json` RG04 (บรรทัด ~911) + กฎใหม่ RG14 | ถอด `ทำไม|ยังไง` ออกจาก RG04 (autofix + อยู่ใน `GATE_RULES`) ไปเป็น RG14 warn ไม่ autofix | audit #9 · ยืนยันแล้ว: lint "ไม่รู้ทำไมค่ะ" และ "ยังไม่รู้ว่าจะเอายังไงค่ะ" ขึ้น error RG04 และ RG04 อยู่ใน `thai_gate.py:27 GATE_RULES` → Stop gate สั่งเขียนใหม่ทั้งคำตอบจากประโยคที่ถูกอยู่แล้ว | ความถูกต้องของ gate (ผู้ใช้ไม่เสียคำตอบเพิ่มหนึ่งรอบ) | คำถาม "ทำไมค่ะ" ที่ผิดจริงจะเหลือ warn | unit test ใหม่ + ตัวอย่าง bad/good ของกฎ (CI ตรวจ) · `test_thai_gate.py` เพิ่มเคส "ไม่รู้ทำไมค่ะ" ต้องไม่ gate |
| D16 | P1 | `references/genres/slides.md` โครง "เสนอให้ตัดสินใจ" (บรรทัด 20–22), กฎข้อ 9 ใหม่ (หลังบรรทัด 34), "AI มักพลาด" | ตัวเลขเดิมขึ้นครั้งเดียวใน deck · deck 5 หน้าที่มีตัวเลข 2–3 ตัวไม่แยกหน้าสรุปจากหน้าตัวชี้วัด · notes ไม่มี [ระบุ] · ผู้ฟังภายในไม่เรียก ท่าน · deck เสนอไอเดียใส่เนื้อหาจากความรู้ทั่วไป | slides-sprint-review 5 คำตัดสิน ("หน้า 1-2 ซ้ำ" "เช็กตัวเลขกับท่าน") · slides-proposal 3/3 เว้นช่อง | task · natural | ไม่มี | build_cards · bench: slides-sprint-review ไม่มีตัวเลข 0.4% ซ้ำสองหน้า, ไม่มี "ท่าน" · slides-proposal `[` ≤ 3 |
| D17 | P1 | `scripts/thai_native.py` `_builtin_checks` + `assets/patterns.json` กฎใหม่ MC08 `builtin:weekday_date` severity warn (ไม่เข้า GATE_RULES) | ตรวจ วัน + วันที่ + เดือน (+ ปี พ.ศ./ค.ศ.) ว่าตรงปฏิทิน ปีไม่ระบุให้ลองปีนี้และปีหน้า | (c) · announce-maintenance 5 คำตัดสินเถียงเรื่องวันที่ · ตรวจแบบ deterministic ได้ด้วย stdlib | task (เตือนก่อนส่ง) · ใช้ตรวจตัวอย่างใน references ทั้ง repo ได้ด้วย | false positive เมื่อปีไม่ระบุและข้ามปี (จำกัดด้วย "ปีนี้หรือปีหน้า") | ตัวอย่าง bad: "วันเสาร์ที่ 1 พ.ย. 2569", "ส. 1 พ.ย. 2569" good: "วันเสาร์ที่ 31 ต.ค. 2569", "พฤ. 29 ต.ค. 2569", "วันอาทิตย์ที่ 8 พฤศจิกายน 2569" · CI ตรวจตัวอย่างใน references ไม่ติด |
| D18 | P1 | `SKILL.md:16, 24, 29, 48` และตัวอย่าง (ตัดคำ) | ตัดคำสั่ง lint/terms เหลือรูปสั้น (รัน 0/90) · ย่อประโยคที่ไม่เปลี่ยนความหมาย เพื่อจ่ายงบให้ D02 D04 D07 D08 | (f) · งบ 3,200 token | ต้นทุน (hook สั้นลงจาก D01 ด้วย) | โมเดลหา script ไม่เจอเมื่อใช้รูปสั้น (บรรทัด 16 นิยามไว้แล้ว และบรรทัด `!` แสดง path เต็ม) | `tools/check_skills.py` ≤ 3,200 (ร่างวัดได้ 3,197) |
| D19 | P2 | `SKILL.md:24` (ขั้นตอน 1), `:65` (กฎ 5) · `references/context-register.md:16` | ผู้ใหญ่ภายใน = ระดับเดิม + พี่/รบกวน/คำลงท้าย ไม่ใช่ +1 · ตาราง §2 แถว "แชตถึงหัวหน้า" เป็น team แบบสุภาพ · กฎ 5 ระบุว่า "ชัวร์" เป็นภาษาทีม | audit #1, #20 · ขัดกับ chat.md:8 · ไม่มีหลักฐาน bench ว่าเกิดจริง (plugin เขียน พี่ต้น ถูกอยู่แล้ว) จึง P2 | register | ไม่มี | อ่านทวน |
| D20 | P2 | `references/context-register.md:15, 16, 18` · `references/genres/jira.md:5` · `assets/presets.json` team.self · `assets/patterns.json` RG13 fix | ดิฉัน ออกจากระดับ team (ใช้ เรา/ชื่อเล่น/ละ) เหลือ business ขึ้นไป | audit #3 · งานวิจัยของโครงการ 03 §164 · bench ไม่มี persona ค่ะ จึงไม่มีหลักฐานตรง | register (persona ค่ะ) | RG13 ต้องไม่ flag เรา กับ ka | unit test RG13: "เราแก้แล้วค่ะ" ไม่ flag |
| D21 | P2 | `assets/patterns.json` TR15, TR18, AI09, SP03 | ตัด `ณ ตอนนี้` จาก TR15 · ตัด `ราบรื่น` จาก TR18 + ตัวอย่าง bad · AI09 เพิ่ม `skip_registers: ["formal"]` · SP03 good "แก้บล็อคเกอร์" → "แก้ blocker แล้ว" | audit #7, #8, #40, #39 · lint ไล่ภาษาไทยธรรมชาติ thai-polish ต้องแก้ทุก warn | natural (งาน polish) | ไม่มี | ตัวอย่าง good/bad ของกฎ (CI) |
| D22 | P2 | `references/translation.md:35, 66, 76` · `references/ai-isms.md:125` | มือถือ → อุปกรณ์หลายรุ่น · Let me know → บอกด้วยนะ · Based on ❌ เฉพาะ บนพื้นฐานของ · ขอบคุณสำหรับ + ความ/การ/ของคุณ | audit #24, #25, #18, #10 | natural | ไม่มี | build_cards (translation.md มี card) |
| D23 | P2 | `assets/glossary.csv` แถว 7, 10, 27, 40, 147, 166, 290, 304, 307, 308, 413, 447, 448 | review formal th_en/ตรวจสอบ · deploy th นำขึ้นระบบจริง · issue translit อิชชู · escalate th ยกระดับปัญหา formal th_en · manual test ทดสอบด้วยมือ · store review การตรวจสอบของ App Store / Google Play · confirm/guideline usage ให้ตรง policy · resource กำลังคน · man-day คน-วัน · actual result ผลที่ได้ · code signing/keystore เซ็นรับรอง | audit #6, #36, #30, #19, #34, #37, #38, #32, #35, #29, #31 | terms (งานทางการและ thai-term) | ไม่มี (team policy ไม่เปลี่ยน) | `check-data` · unit test `resolve_term` ของ escalate formal |
| D24 | P2 | `references/context-register.md:96, 135` · `references/mechanics.md:11` · `references/grammar-cohesion.md:57` · `references/genres/chat.md:62` | ในเฟสนี้ · ขออภัยที่สินค้าถึงช้านะครับ · iOS, Android และ Web · ขั้นต่อไป: | audit #23, #22, #26, #42, #28 | natural | ไม่มี | อ่านทวน · build_cards |
| D25 | P2 | `references/genres/email.md` (หัวข้อ ขึ้นต้นและลงท้าย) · `references/genres/code-review.md` (โครง ป้าย) | นะคะ/นะครับ ใช้ได้กับคำขอถึงลูกค้าที่ติดต่อกันอยู่ ไม่ใช้กับผู้บริหาร/ครั้งแรก/ทางการ · ป้าย nit/blocking เฉพาะเมื่อทีมใช้หรือผู้ใช้ขอ รีวิวน้องที่ขอน้ำเสียงเป็นกันเองไม่ติดป้าย | audit #17 (ย้ายจาก SKILL มาที่ email.md) · pr-review-junior Fable r2: "prefix blocking/suggestion กับคำอธิบายท้ายที่ไม่ได้ขอ เกะกะ โทนแข็ง" Opus: "label blocking แข็งไปสำหรับ junior" (อีกคำตัดสินเห็นต่าง จึง P2) | register | ไม่มี | อ่านทวน |

ตารางจับคู่ audit → รายการแก้: #1→D19 · #2→D03 · #3→D20 · #4→D10 · #5→D13 · #6→D23 · #7, #8→D21 · #9→D15 · #10→D22 · #11→D14 · #12→D05 · #13→D11 · #16→D06 · #17→D25 · #18→D22 · #19→D23 · #20→D19 · #22, #23→D24 · #24, #25→D22 · #26→D24 · #27→D09 · #28→D24 · #29–#38→D23 · #39, #40→D21 · #42→D24 · ไม่รับ: #14, #15, #21, #41, #43 (ส่วน 4)

หลังแก้ทุกข้อให้รัน: `python3 skills/thai-writing/scripts/thai_native.py check-data` · `python3 -m unittest discover -s tests` · `python3 tools/check_skills.py` · `python3 tools/build_cards.py` (docs.md, slides.md, translation.md, email.md มี card block) · `python3 tools/build_exports.py` แล้ว commit `exports/` และ `assets/cards.jsonl` · ปรับ `CHANGELOG.md` เป็น 0.2.2

### ข้อความที่ใช้แทน

#### D01 · `prompt_term_note` ฉบับใหม่ทั้งฟังก์ชัน (แทนบรรทัด ~1224–1262)

```python
PROMPT_TRIGGER_RX = re.compile(r"[฀-๿]|\bthai\b", re.I)
PROMPT_HOOK_MAX_TERMS = 40
# everyday words whose sense depends on context (pagination vs UI page, UX copy vs copy-paste,
# people vs resources): a one-line hint misleads more than it helps (bench 0.2.0, jira-blocked:
# "page→หน้า" became "เลขหน้า" for page-based pagination)
PROMPT_HOOK_SKIP_TERMS = {"page", "copy", "resource"}


def prompt_term_note(prompt: str, cfg: dict) -> str:
    """Compact note on how the glossary writes the tech terms found in a user prompt ('' if none).
    Phrased as information (hook output), not as an instruction. Lists only the renderings of the
    effective register: formal renderings pushed here leaked into team and business documents
    (bench 0.2.0: 21 of 90 plugin answers used them, every one flagged by the judges)."""
    mode = cfg.get("prompt_hook", "auto")
    if mode == "off" or not isinstance(prompt, str) or not prompt.strip():
        return ""
    if mode == "auto" and not PROMPT_TRIGGER_RX.search(prompt):
        return ""
    rows = [r for r in load_glossary() if r.get("status") != "dated"]
    found = [r for r in find_terms(prompt[:50000], rows, include_thai=False)
             if r["term"].lower() not in PROMPT_HOOK_SKIP_TERMS][:PROMPT_HOOK_MAX_TERMS]
    if not found:
        return ""
    reg = cfg.get("register", "auto")
    base_reg = reg if reg in REGISTERS else "team"
    keep, write = [], []
    for r in found:
        policy, rendering = resolve_term(r, base_reg, cfg)
        if policy == "keep_en":
            keep.append(r["term"])
        else:
            write.append("%s→%s" % (r["term"], rendering))
    parts = ["thai-native glossary, terms in this message (%s register):" % base_reg]
    if keep:
        parts.append("keep English: " + ", ".join(keep))
    if write:
        parts.append("write as: " + " · ".join(write))
    if base_reg != "formal":
        parts.append("formal letter or official document only: thai_native.py terms --register formal \"<text>\"")
    parts.append("readers outside tech (app users, sales, marketing; an executive only when the user says so): "
                 "say what it means for them in everyday Thai, no English in brackets. Heads, directors and a "
                 "client's IT team in a tech company read the terms above")
    return "\n".join(parts)
```

unit test เพิ่มใน `tests/test_thai_native.py` (ปรับชื่อ fixture ตามไฟล์):

```python
def test_prompt_note_has_no_formal_renderings(self):
    note = tn.prompt_term_note("เขียน PR description ภาษาไทย refactor navigation มี breaking change e2e ผ่าน", {"register": "auto"})
    self.assertIn("keep English", note)
    self.assertIn("refactor", note)
    for leaked in ("ปรับโครงสร้างโค้ด", "การทดสอบตั้งแต่ต้นจนจบ", "first mention"):
        self.assertNotIn(leaked, note)

def test_prompt_note_skips_polysemous_words(self):
    note = tn.prompt_term_note("pagination ใช้ cursor หรือ page และ copy หน้า onboarding", {"register": "auto"})
    self.assertNotIn("page→", note)
    self.assertNotIn("copy→", note)
    self.assertIn("pagination", note)
```

ปรับ `tools/eval_router.py:65` และ test ใน `tests/test_thai_index.py` ที่ assert สตริงเดิม ถ้ามี

#### D02 D04 D06 D07 D08 D18 D19 · SKILL.md ฉบับสุดท้ายของบรรทัดที่เปลี่ยน (วัดแล้ว ≈3,197 token)

แทนทั้งบรรทัดตามเลขบรรทัดของไฟล์ปัจจุบัน

บรรทัด 16:

```text
If no `[thai-native …]` line appears above, run `python3 scripts/thai_native.py context` in this skill's folder, or use defaults (register auto, particle auto, glossary terms). `${CLAUDE_SKILL_DIR}` and bare `thai_native.py` below mean this skill's folder and `scripts/thai_native.py` in it. The user's explicit instructions override these settings.
```

บรรทัด 24 (ขั้นตอน 1):

```text
1. **Context card (silent).** Decide reader, channel, genre, purpose, stakes, persona. Start from the genre's default register (table below), then +1 for an external reader or first contact (bad news: same or +1; Jira/wiki: never below team); a senior insider keeps the genre register, plus พี่ + ชื่อ, รบกวน and an end particle; −1 only when the user says the reader is close. Unsure: internal → the lower register, external → the higher. Read `references/context-register.md` for a senior or external reader, a refusal/apology/escalation/pushback, or an unclear register. Public, client and exec text: business, no casual endings or spoken words (นะ/จ้า, ล่ม, จะได้…).
```

บรรทัด 25 (ขั้นตอน 2):

```text
2. **Persona and particles.** Use the configured particle (`krap` = ครับ, `ka` = ค่ะ/คะ, `none`). If `auto`, use the particle the user writes with. If none is shown and the text needs one (chat or email, especially to a senior or client): ask once (ครับ / ค่ะ / ไม่ใช้; AskUserQuestion if available) and save it: `python3 "${CLAUDE_SKILL_DIR}/scripts/thai_native.py" config set particle krap|ka|none`. If you cannot ask, write without a gendered particle and carry the politeness in other words (chat: พี่ + ชื่อ, รบกวน…หน่อยนะ, ขอบคุณมาก · email: เรียน…, ขอสรุป…ดังนี้, close ขอแสดงความนับถือ · more in `context-register.md` §6). Only for chat or email to a senior or a client, one line before the draft: (ร่างนี้ยังไม่ใส่ ครับ หรือ ค่ะ บอกได้ว่าใช้คำไหน); docs, tickets, slides, group chat: no line. Never write `ครับ/ค่ะ` with a slash, never mix them, never infer gender from a name. Chat: one at the end (a long message: one more after the opening or request), never every sentence or bullet. Slides, docs, ticket descriptions, UI: none.
```

บรรทัด 26 (ขั้นตอน 3):

```text
3. **Plan meaning, then draft Thai directly.** Note the points (who does what, why, what next) and write Thai from them, not from English sentences. Do not invent facts about the user's situation (times, names, numbers, decisions, what was already done); a `[placeholder]` only for a detail the reader needs that the user did not give, ≤3 per draft. A given fact that looks wrong (date on the wrong weekday) stays as given; flag it in the line before the draft, never fix or blank it. Proposals and explainers fill gaps with general knowledge, not blanks. Templates are menus: fill only the sections the notes support, add nothing unasked (sections, labels, deadlines), and short wins when asked for short. For an English source text, read `references/translation.md` first.
```

บรรทัด 27 (ขั้นตอน 4):

```text
4. **Terms.** Follow the term policies in the context line and in the `thai-native glossary, terms in this message` note when one arrives with the message. Other terms: `thai_native.py terms "<text>"` (`prep --file <source>` before translating), or the default: keep jargon Thai devs say in English (deploy, merge, PR), use the Thai word when an everyday one exists (ประชุม, ฐานข้อมูล), transliterate with Royal Institute spelling (อีเมล, แอป, อัปเดต). Readers outside tech (app users, sales, marketing, a client's business side; an executive only when the user says so): say what it means for them in everyday Thai, no English in brackets. Everyone else, including heads and directors of a tech company and a client's IT team, gets the team's English terms in every genre; Thai (English) only in formal letters. Details: `references/vocabulary.md`.
```

บรรทัด 28 (ขั้นตอน 5):

```text
5. **Genre file.** Read the genre file the first time in a session you write a document, deck, announcement, ticket description, client or exec email, UX copy, formal letter or translation. Short chat, Jira and review comments: the table line is enough.
```

บรรทัด 29 (ขั้นตอน 6):

```text
6. **Check.** Run the checklist at the end. Deliverables over ~300 Thai characters: `thai_native.py lint --genre <genre>` on the text, fix only real problems. EN→TH: check modality (อาจ/ควร/ต้อง), negation and numbers against the source. Short chat replies: checklist only.
```

บรรทัด 31:

```text
Give a draft to paste cleanly: at most one short line before it (what to verify), nothing after it; no notes on choices, labels or particles, no second version.
```

บรรทัด 42 (ตารางแถว docs):

```text
| README, MoM, ประกาศ (ทางการ = formal), incident, release notes | business | ขั้นตอนขึ้นด้วยกริยา · action item มีเจ้าของและวันที่ · ไม่ใช้ ผม/ฉัน | `references/genres/docs.md` |
```

บรรทัด 48:

```text
More: `references/grammar-cohesion.md` (connectors, ที่/ซึ่ง, การ/ความ, classifiers) · `references/mechanics.md` (spacing, punctuation, numbers, dates, spelling) · `references/ai-isms.md` (when polishing or lint flags many issues). Slang only in casual/social with `slang` on: `assets/slang.csv`, never rows marked `dated`/`blocked`. Rules in full: `thai_native.py card <ID>`, `search "<words>"`.
```

บรรทัด 65 (กฎ 5 ตัวอย่าง ✅):

```text
   ✅ เช็กว่า… (ทีม: เช็กให้ชัวร์ว่า…) · ติดอะไรทักมาได้เลย · ขอบคุณที่ช่วยดูนะคะ
```

บรรทัด 67 (กฎ 6):

```text
6. **คุมระดับภาษาให้คงที่ และขอโทษให้พอดีกับเรื่อง** เรื่องเล็กขอโทษสั้น ๆ แล้วบอกว่าแก้อะไร เรื่องที่กระทบลูกค้า ขอโทษหนึ่งประโยคแล้วบอกทางแก้
```

บรรทัด 82 (ตัวอย่างแรก bad):

```text
สวัสดีครับทุกคน! 👋 ผมอยากจะแจ้งให้ทราบว่าการ deploy ในวันนี้ได้ถูกเลื่อนออกไป เนื่องจากมีความจำเป็นต้องทำการแก้ไข bug หากมีคำถาม อย่าลังเลที่จะสอบถามนะครับ
```

บรรทัด 84 (ตัวอย่างแรก ✅):

```text
✅ แจ้งเลื่อน deploy นะครับ จากวันนี้เป็นพรุ่งนี้ 10 โมง เจอบั๊กหน้า checkout ที่ต้องแก้ก่อน ติดอะไรทักผมได้เลยครับ
```

บรรทัด 90 (ตัวอย่างสอง bad):

```text
โค้ดนี้ดูดีมากค่ะ! อย่างไรก็ตาม มีข้อเสนอแนะบางประการที่อาจช่วยยกระดับคุณภาพของโค้ด ฟังก์ชันนี้ควรได้รับการ refactor…
```

บรรทัด 98 (ตัวอย่างสาม bad):

```text
ปัญหานี้เกิดขึ้นเมื่อผู้ใช้ทำการหมุนหน้าจอ ซึ่งส่งผลให้แอปพลิเคชันเกิดการขัดข้อง ซึ่งกระทบประสบการณ์ผู้ใช้อย่างมาก
```

บรรทัดอื่นคงเดิม · frontmatter `version` เป็น "0.2.2"

#### D02 (ส่วน reference) · `references/context-register.md:74` (§6 "ไม่รู้เพศ หรือ particle = none") แทนด้วย

```text
**ไม่รู้เพศ หรือ particle = none** เขียนแบบภาษาเขียน (แก้แล้ว รอ QA ตรวจ) หรือให้คำขอและคำขอบคุณทำหน้าที่แทน ตามผู้อ่าน · แชตทีม: ปิดด้วย นะ ได้ (รบกวนช่วยรีวิวด้วยนะ ขอบคุณมาก) · แชตถึงพี่/หัวหน้า: พี่ + ชื่อ ขึ้นต้น, รบกวน…หน่อยนะ, ปิด ขอบคุณมาก (พี่ต้น รบกวนช่วย review PR #231 ให้หน่อยนะ ต้อง merge ก่อน code freeze บ่าย 3 วันนี้ ขอบคุณมาก) · อีเมลถึงลูกค้าหรือผู้บริหาร: เรียน คุณ… ขึ้นต้น ใช้ ขอแจ้ง/ขอสรุป…ดังนี้ และปิดด้วย ขอแสดงความนับถือ ซึ่งสุภาพครบโดยไม่ต้องมีคำลงท้าย ไม่ปิดด้วย ขอบคุณมาก · เอกสาร ticket สไลด์ UI ไม่มีคำลงท้ายอยู่แล้ว ไม่ต้องชดเชย
```

#### D03 · `references/vocabulary.md:14`

```text
แต่ละคำแยกตาม register ได้: team และ business ใช้ `policy` (ผู้อ่านพูดศัพท์เดียวกัน ไม่ว่าจะเป็น MoM อีเมล หรือสไลด์) · formal ใช้ `formal_policy` · casual/social ใช้ `casual_policy` (ช่องว่างคือใช้ `policy`) ตรงกับ `term_bucket()` ในสคริปต์
```

#### D04 (ส่วน reference) · `references/vocabulary.md:34` (ข้อ 7)

```text
7. **ผู้อ่านนอกสายเทค** (ผู้ใช้แอป ฝ่ายขาย ฝ่ายการตลาด ลูกค้าฝั่งธุรกิจ และผู้บริหารเฉพาะเมื่อผู้ใช้บอกว่าไม่ใช่สายเทค) บอกว่าเรื่องนั้นมีผลกับเขาอย่างไรด้วยคำธรรมดา ไม่ต้องมีวงเล็บอังกฤษ: ✅ ค้นหาได้เร็วขึ้น แทน ❌ อัปเดตฐานข้อมูล (database) ให้ค้นหาเร็วขึ้น · ✅ ระบบชำระเงินใช้งานไม่ได้ 40 นาที แทน ❌ เกิด outage ของ payment service · ส่วนหัวหน้าฝ่าย director และ CTO ของบริษัทเทค รวมถึงทีม IT ของลูกค้า เป็นผู้อ่านสายเทค ใช้ศัพท์อังกฤษของทีมแล้วเปิดด้วยผลกระทบ (ลูกค้า 1,200 คนจ่ายเงินไม่ได้ 45 นาที เพราะ certificate ของ payment gateway หมดอายุ) ไม่แปลศัพท์ให้
```

#### D05 · `references/genres/email.md:78`

```text
> เมื่อวาน 14.00–14.40 น. ลูกค้าราว 1,200 รายชำระเงินด้วยบัตรเครดิตไม่สำเร็จ ระบบกลับมาปกติแล้ว และไม่มีรายการตัดเงินซ้ำ อีเมลนี้แจ้งเพื่อทราบ ยังไม่มีเรื่องที่ต้องขอการตัดสินใจครับ
```

#### D09 · `references/genres/docs.md`

กฎข้อ 3 (บรรทัด 26) แทนด้วย:

```text
3. ประกาศบอกวันเวลาเริ่มและจบให้ครบ (ข้ามเที่ยงคืนให้ใส่ทั้งสองวัน) และบอกตรง ๆ ว่าทำอะไรไม่ได้ เพราะคนอ่านอยากรู้แค่ว่ากระทบเขาไหม ประกาศที่ผู้ใช้บอกว่า "ทางการ" หรือถึงพนักงานทุกคน ใช้ preset formal: ขึ้นต้น เรื่อง… / เรียน พนักงานทุกท่าน · เดือนเขียนเต็มและรูปเดียวกันทั้งฉบับ (วันเสาร์ที่ 7 พฤศจิกายน 2569) · เวลาแบบ 23.00 น. · เรียกหน่วยงานชื่อเดียวตลอด (ฝ่ายทรัพยากรบุคคล ไม่สลับกับ ฝ่าย HR) · ใช้ หาก / ผู้ที่… แทน ถ้า / ใครมี… · ขออภัยในความไม่สะดวก ครั้งเดียวพอ · ลงท้ายด้วยชื่อหน่วยงาน
```

ตัวอย่างประกาศทางการ (บรรทัด 90–93) แทนด้วย:

```text
เรื่อง ปิดปรับปรุงระบบ VPN วันเสาร์ที่ 7 พฤศจิกายน 2569 เวลา 23.00 น.
ถึงวันอาทิตย์ที่ 8 พฤศจิกายน 2569 เวลา 03.00 น.
ช่วงเวลาดังกล่าวจะเข้าใช้ระบบภายใน (ระบบเอกสารและ Jira) จากนอกสำนักงานไม่ได้
หากต้องใช้งานคืนนั้น กรุณาแจ้งฝ่ายไอทีภายในวันศุกร์ที่ 6 พฤศจิกายน 2569 ขออภัยในความไม่สะดวก
ฝ่ายไอที
```

"AI มักพลาด" เพิ่ม: `- ประกาศทางการใช้ ถ้า / ใครมี… / เดือนย่อ หรือเรียกหน่วยงานสองชื่อในฉบับเดียว`

#### D10 · `assets/glossary.csv:125–126`

```csv
outage,outages,devops,ext,translate,ระบบใช้งานไม่ได้,เอาต์เทจ,ระบบขัดข้อง,translate,keep_en,ระบบชำระเงินใช้งานไม่ได้ 40 นาที (แชตทีม: เมื่อคืนระบบล่มไปเกือบชั่วโมง),,stable,ล่ม เป็นคำที่คนไทยใช้จริง (blognone: ล่มไป 3.5 ชั่วโมง) แต่เป็นภาษาพูด; bench 0.2.0 tr-incident-exec: hook ส่ง ระบบล่ม แล้วโมเดลใช้ ล่ม ในสรุปถึงผู้บริหาร judge ตำหนิ; th จึงเป็นรูปกลาง ระบบใช้งานไม่ได้ ที่ใช้ได้ทุกระดับ ส่วน ล่ม ให้โมเดลเลือกเองในแชตทีม; ทางการ ระบบขัดข้อง
down,go down|is down,devops,ext,translate,ใช้งานไม่ได้,ดาวน์,ขัดข้อง,translate,keep_en,เว็บใช้งานไม่ได้ตั้งแต่ 10 โมง (แชตทีม: เว็บล่มอีกแล้ว ใครดูได้บ้าง),,stable,ล่ม ใช้จริงทั้งข่าวและแชต แต่ SKILL ห้ามในข้อความถึงลูกค้า/ผู้บริหาร; th เป็นรูปกลาง ใช้งานไม่ได้; ทางการ ขัดข้อง
```

`references/vocabulary.md` ตาราง "คำที่กระทบมากที่สุด" เพิ่มแถวหลัง `rollback`:

```text
| outage · down | ระบบใช้งานไม่ได้ (แชตทีม: ล่ม) | ระบบขัดข้อง | ❌ ล่ม ในอีเมลลูกค้าหรือสรุปถึงผู้บริหาร |
```

#### D11 · `assets/glossary.csv:34`

```csv
feedback,feedbacks,product,core,keep_en,ความคิดเห็น,ฟีดแบ็ก,ข้อเสนอแนะ,translate,keep_en,ขอ feedback หน่อยครับ เดี๋ยวปรับให้ (ถึงผู้ใช้หรือทางการ: ส่งความคิดเห็นได้ที่ การตั้งค่า > ความช่วยเหลือ),ข้อมูลย้อนกลับ|การป้อนกลับ|ฟีดแบค|ฟีดแบ็ค,stable,dev/PM ไทยพิมพ์ feedback ในแชตและ Jira (slang.csv: ขอ feedback หน่อยครับ); jobsdb และ thestandard ใช้ ฟีดแบ็ก; bench 0.2.0: judge 2 ครั้งว่า ฟีดแบ็ก ลำลองเกินสำหรับ release notes ถึงผู้ใช้ จึงให้ formal และข้อความถึงผู้ใช้เป็น ความคิดเห็น; ข้อเสนอแนะ เป็นศัพท์ทางการ
```

`references/vocabulary.md:72`: `| feedback | feedback | ความคิดเห็น (ข้อเสนอแนะ) | ❌ ข้อมูลย้อนกลับ · ฟีดแบค · ฟีดแบ็ก ในข้อความถึงผู้ใช้ |`

`references/genres/docs.md:28` (กฎ 5) เติมท้าย: `… และคำที่ผู้ใช้ไม่พูด (feedback → ความคิดเห็น หรือ แจ้งปัญหา, ฟีเจอร์ → บอกสิ่งที่ทำได้)`

#### D12 · `assets/glossary.csv:144`

```csv
regression,regression test|regression testing,qa,ext,keep_en,การทดสอบถดถอย,รีเกรสชัน,,th_en,,รัน regression ทั้งหมดก่อน release (เอกสาร QA ทางการ: การทดสอบถดถอย (regression)),,stable,ศัพท์ QA ใช้อังกฤษ (ระวังสับสนกับ regression ในสถิติ); เอกสาร QA/TOR ไทยใช้ การทดสอบถดถอย ส่วน การทดสอบซ้ำ แปลว่า retest (bench 0.2.0 qa-test-plan: judge ว่า การทดสอบซ้ำ (regression) ไม่ตรงความหมาย)
```

#### D13 · `references/translation.md:72`

```text
| Best regards | (ตัด) | ขอแสดงความนับถือ (ภายใน: ขอบคุณค่ะ) | ❌ ด้วยความนับถืออย่างสูง ท้ายทุกอีเมล · ❌ ขอบคุณมาก ปิดอีเมลถึงลูกค้าหรือผู้บริหาร |
```

#### D14 · `references/genres/email.md:46`

```text
| รบกวนแจ้งกลับภายใน [วัน] ด้วยครับ | ❌ รอคอยที่จะได้ยินจากคุณ · ❌ รอคำตอบครับ · ❌ แจ้งได้เลย (ถึงลูกค้า) |
```

#### D15 · `assets/patterns.json`

RG04 `pattern` ใหม่: `((?<!ผ้า)ไหม|มั้ย|หรือเปล่า|รึเปล่า|หรือยัง|รึยัง|เหรอ|หรอ)ค่ะ(?![ก-๙])` · `examples.good` เพิ่ม `"ไม่รู้ทำไมค่ะ"`, `"ยังไม่รู้ว่าจะเอายังไงค่ะ"`

กฎใหม่ (ไม่ใส่ใน `GATE_RULES` ของ `thai_gate.py`):

```json
{"id": "RG14", "category": "register", "severity": "warn",
 "pattern": "(?<!ไม่รู้)(?<!รู้ว่า)(?<!ใจว่า)(?<!แต่ว่า)(?<!ทราบว่า)(?:ทำไม|ยังไง)ค่ะ(?![ก-๙])",
 "message": "ทำไม/ยังไง + ค่ะ มักเป็นคำถาม", "fix": "ถ้าเป็นคำถามใช้ คะ: \"ทำยังไงคะ\" ถ้าเป็นบอกเล่า (ไม่รู้ทำไมค่ะ) ปล่อยได้",
 "examples": {"bad": ["ทำไมค่ะ", "ต้องทำยังไงค่ะ"], "good": ["ไม่รู้ทำไมค่ะ", "ไม่แน่ใจว่าทำไมค่ะ", "ทำยังไงคะ"]}}
```

(ประโยคอย่าง "ยังไม่รู้ว่าจะเอายังไงค่ะ" ยังติด RG14 เป็น warn ได้ ยอมรับ เพราะเป็น warn ที่ไม่ autofix และไม่เข้า gate ต่างจากเดิมที่เป็น error + autofix + gate)

`tests/test_thai_gate.py` เพิ่มเคส: คำตอบที่มี "ไม่รู้ทำไมค่ะ" ต้องไม่ถูก gate

#### D16 · `references/genres/slides.md`

โครง "เสนอให้ตัดสินใจ" (บรรทัด 20–22) เติมบรรทัด:

```text
  เนื้อหาใส่จริงจากความรู้ทั่วไป (ข้อจำกัดของเครื่องมือ ตัวอย่าง config/YAML 3–5 บรรทัด ตัวเลขอ้างอิงที่รู้กัน) ไม่เว้นช่องให้กรอก
```

กฎข้อ 9 ใหม่ (หลังบรรทัด 34 ก่อน `<!-- /card -->`):

```text
9. ตัวเลขหรือข้อความเดียวกันขึ้นครั้งเดียวใน deck ถ้าผู้ใช้ให้ตัวเลขมา 2–3 ตัว ไม่แยกหน้าสรุปจากหน้าตัวชี้วัด (sprint review 5 หน้า: งานที่ส่งมอบพร้อมตัวเลข · ตัวชี้วัดก่อน → หลัง · ความเสี่ยงและสิ่งที่ขอ · แผนรอบถัดไป · คำถามหรือเรื่องที่ขอให้ตัดสินใจ) เพราะผู้ฟังสังเกตได้ทันทีว่าหน้า 2 พูดซ้ำหน้า 1 · speaker notes ไม่มี [ระบุ] บรรทัดที่ไม่มีข้อมูลให้ตัดทิ้ง · ผู้ฟังภายใน (หัวหน้าฝ่าย ทีม) เรียก พี่ / ชื่อ / ทุกท่าน ไม่ใช้ ท่าน
```

"AI มักพลาด" เพิ่ม: `- หน้า 1 กับหน้า 2 ซ้ำตัวเลขเดิม · เว้น [ระบุ] หลายช่องแทนการใส่ความรู้ทั่วไป · เรียกหัวหน้าฝ่ายว่า ท่าน ใน notes`

#### D17 · lint `builtin:weekday_date` (กฎ MC08)

```json
{"id": "MC08", "category": "mechanics", "severity": "warn", "type": "builtin:weekday_date", "max_reports": 3,
 "message": "ชื่อวันไม่ตรงกับวันที่ในปฏิทิน", "fix": "คงตามที่ผู้ใช้ให้ แล้วบอกในบรรทัดเดียวก่อนร่างว่าวันหรือวันที่น่าจะคลาดกัน พร้อมสองทางเลือก ไม่แก้เองและไม่เว้นช่อง",
 "examples": {"bad": ["ปิดปรับปรุงวันเสาร์ที่ 1 พ.ย. 2569 เวลา 22.00 น.", "ส่งงาน ส. 1 พ.ย. 2569"],
              "good": ["ปิดปรับปรุงวันเสาร์ที่ 31 ต.ค. 2569", "เสร็จ พฤ. 29 ต.ค. 2569", "วันอาทิตย์ที่ 8 พฤศจิกายน 2569", "วันเสาร์ที่ 7 พฤศจิกายน 2569 เวลา 23.00 น."]}}
```

สเปกใน `_builtin_checks` ชื่อ `weekday_date`: regex จับ `(?:วัน)?(จันทร์|อังคาร|พุธ|พฤหัสบดี|พฤหัส|ศุกร์|เสาร์|อาทิตย์|จ\.|อ\.|พ\.|พฤ\.|ศ\.|ส\.|อา\.)\s*(?:ที่)?\s*(\d{1,2})\s*(ม\.ค\.|ก\.พ\.|มี\.ค\.|เม\.ย\.|พ\.ค\.|มิ\.ย\.|ก\.ค\.|ส\.ค\.|ก\.ย\.|ต\.ค\.|พ\.ย\.|ธ\.ค\.|มกราคม|กุมภาพันธ์|มีนาคม|เมษายน|พฤษภาคม|มิถุนายน|กรกฎาคม|สิงหาคม|กันยายน|ตุลาคม|พฤศจิกายน|ธันวาคม)(?:\s*(\d{4}))?` · ตัวย่อวัน (จ. อ. พ. ศ. ส. อา. พฤ.) ต้องมีช่องว่างแล้วตามด้วยตัวเลข เพื่อไม่ชนกับ พ.ย. พ.ค. · ปี ≥ 2400 คือ พ.ศ. (−543) · ปี 1900–2200 คือ ค.ศ. · ไม่มีปี: ถือว่าตรงถ้าปีนี้หรือปีหน้าตรง · ใช้ `datetime.date(...).weekday()` รายงานเมื่อไม่ตรง ข้อความ: `วันเสาร์ที่ 1 พ.ย. 2569 ไม่ตรงปฏิทิน (1 พ.ย. 2569 คือวันอาทิตย์ · วันเสาร์คือ 31 ต.ค.)` · unit test 4 เคส bad/good ข้างบน · CI ตรวจตัวอย่างใน references ทุกไฟล์ว่าไม่ติดกฎนี้ (audit ยืนยันแล้วว่าวันที่ในตัวอย่างถูกทั้งหมด)

#### D19 (ส่วน reference) · `references/context-register.md:16`

```text
| แชตถึงหัวหน้า | team แบบสุภาพ (ไม่ขึ้นเป็น business) | ละ · ผม | พี่ (+ ชื่อ) | 1–2 | ศัพท์เทค |
```

#### D20 · ดิฉัน

`context-register.md:15` คอลัมน์ตัวเรา: `ละ · ผม · เรา (หญิง: เรา หรือชื่อเล่น ไม่ใช้ ดิฉัน)` · `:18` เช่นเดียวกัน · `genres/jira.md:5`: `ค่าเริ่มต้น: preset team · ละสรรพนาม หรือ ผม/เรา (ดิฉัน เฉพาะอีเมลลูกค้าและงานทางการ) · …` · `presets.json` registers.team.self: `["ละ", "ผม", "เรา"]` · patterns.json RG13 `fix`: `krap: ผม / ละ · ka: ละ / เรา (ดิฉัน เฉพาะ business ขึ้นไป)` และตรวจว่า builtin `pronoun_gender` ไม่ flag เรา เมื่อ particle=ka

#### D21 · patterns.json

TR15: ตัด `|ณ ตอนนี้` ออกจาก pattern · TR18: pattern เป็น `(?:ได้)?อย่าง(?:มีประสิทธิภาพ|ประสบความสำเร็จ|ง่ายดาย|มีนัยสำคัญ(?!ทางสถิติ))` และลบ bad `"ย้ายข้อมูลได้อย่างราบรื่น"` (ย้ายไป good ได้) · AI09 เพิ่ม `"skip_registers": ["formal"]` · SP03 `examples.good`: `"แก้บล็อคเกอร์"` → `"แก้ blocker แล้ว"`

#### D22 · translation.md และ ai-isms.md

`translation.md:35` คอลัมน์ ✅: `เจอปัญหาบางจุดในอุปกรณ์หลายรุ่น` · `:66`: `| Let me know | บอกด้วยนะ / เสร็จแล้วบอกด้วย | รบกวนแจ้งกลับด้วยค่ะ | ❌ โปรดแจ้งให้ฉันทราบ |` · `:76`: `| Based on | ดูจาก… / อิงจาก… | ตาม… / จาก… | ❌ บนพื้นฐานของ… |` · `ai-isms.md:125`: `| ขอบคุณสำหรับ + ความ…/การ…/…ของคุณ | โครงแปล (ขอบคุณสำหรับข้อมูล ใช้ได้) | ขอบคุณที่ช่วยดูนะคะ | ถี่ |`

#### D23 · glossary แถวย่อย (เปลี่ยนเฉพาะช่องที่ระบุ)

- `review` (7): `formal_policy=th_en`, `th=ตรวจสอบ` → ทางการได้ "ตรวจสอบ (review)" · `vocabulary.md:60`: `| review (โค้ด) | review | ตรวจสอบโค้ด (code review) | ❌ ทบทวนโค้ด (เอกสาร: ทบทวน/ตรวจทาน ใช้ได้) |`
- `deploy` (10): `th=นำขึ้นระบบจริง`
- `issue` (27): `translit=อิชชู`
- `escalate` (40): `th=ยกระดับปัญหา`, `formal_policy=th_en` · `vocabulary.md:73` คอลัมน์ทางการ: `ยกระดับปัญหา (escalate)`
- `manual test` (147): `th=ทดสอบด้วยมือ`
- `store review` (166): `th=การตรวจสอบของ App Store / Google Play`
- `confirm` (290): `usage_th=ลูกค้ายืนยันวัน go-live แล้ว (แชต: คอนเฟิร์ม)`
- `guideline` (304): `usage_th=ทำตามแนวทางของแบรนด์ด้วย (แชต: guideline)`
- `resource` (307): `th=กำลังคน`
- `man-day` (308): `th=คน-วัน`
- `actual result` (413): `th=ผลที่ได้` (ตรงกับ SKILL.md และ jira.md)
- `code signing` (447): `th=การเซ็นรับรองแอป` · `keystore` (448): `th=ไฟล์กุญแจสำหรับเซ็นรับรองแอป`

#### D24 · reference ข้อความสั้น

`context-register.md:96`: `…ถ้าเพิ่ม export Excel ในเฟสนี้ กำหนดส่งจะเลื่อนไป 1 สัปดาห์…` · `:135`: `ขออภัยที่สินค้าถึงช้านะครับ พัสดุตกค้างที่ขนส่ง ร้านส่งใหม่แล้ว จะได้รับพรุ่งนี้ครับ` · `mechanics.md:11`: `- ระหว่างรายการ และหน้า และ/หรือ เมื่อมีเกิน 2 รายการ: iOS, Android และ Web (รายการคำไทยล้วน: จันทร์ พุธ และศุกร์)` · `grammar-cohesion.md:57` ท้ายบรรทัด: `จุลภาคหน้า และ → iOS, Android และ Web` · `chat.md:62`: `> ขั้นต่อไป: คืนนี้รันเทสต์ชุดเต็ม พรุ่งนี้ 9:00 แจ้งผลพี่อีกทีครับ`

#### D25 · email.md และ code-review.md

`email.md` หัวข้อ "ขึ้นต้นและลงท้าย" เพิ่ม bullet: `- นะคะ/นะครับ ท้ายคำขอ (รบกวนตรวจสอบด้วยนะคะ) ใช้ได้กับลูกค้าที่ติดต่อกันอยู่แล้ว ไม่ใช้กับผู้บริหาร การติดต่อครั้งแรก หรืออีเมลทางการ` · `code-review.md` บล็อก text บรรทัด "ป้าย" เติม: `ใช้เมื่อทีมใช้อยู่แล้วหรือผู้ใช้ขอ · รีวิวน้องที่ขอน้ำเสียงเป็นกันเอง: ไม่ติดป้าย บอกผลกระทบแล้วเสนอ "ลอง…ดูไหม"`

## 4. ข้อเสนอจาก audit ที่ไม่รับ

| audit # | ข้อเสนอ | เหตุที่ไม่รับ |
|---|---|---|
| #14 | `server` team policy เป็น keep_en | ไม่มีคำตัดสินใด (0 จาก 180) ตำหนิ เซิร์ฟเวอร์ ส่วน feedback (#13) มีหลักฐาน 2 คำตัดสินจึงรับต่างกัน · เซิร์ฟเวอร์ เป็นรูปที่สื่อและเอกสารใช้ การพลิกนโยบายคำ core โดยไม่มีหลักฐานเสี่ยงกว่าปล่อยไว้ |
| #15 | แยก `sync` เป็นสองแถว (ประชุม / ข้อมูล) | ตัวจับศัพท์จับที่ `term`/`aliases` เป็นอังกฤษ แถว `sync (data)` จะไม่ถูกจับเลย และสองแถวที่ term เดียวกันผิด `check-data` (duplicate) · ระดับ team เป็น keep_en อยู่แล้วจึงไม่กระทบงานส่วนใหญ่ · ถ้าจะแก้ต้องเพิ่มแนวคิด "หลายความหมาย" ให้ glossary ซึ่งเกินรอบนี้ ใส่ไว้ใน backlog |
| #21 | แชตข้ามทีมที่ไม่สนิทเป็น "team แบบสุภาพ หรือ business ตามขนบองค์กร" | ไม่มีโจทย์ bench ที่เป็นแชตข้ามทีม จึงไม่มีหลักฐานว่ากฎปัจจุบันเสียหาย · ขึ้นกับองค์กรจริง และผู้ใช้ตั้ง register หรือสั่งในแชตได้ · การทำให้กฎกำกวม ("ตามขนบ") ให้โมเดลตัดสินเองโดยไม่มีข้อมูล มักได้ผลแกว่ง |
| #41 | `on-call` th=เวร on-call | policy เป็น keep_en ทุกระดับ (ไม่มี formal_policy) ช่อง th จึงไม่ถูกใช้เลย แก้แล้วไม่มีผล |
| #43 | ขอโทษที่ทำให้ยุ่งยากนะ → วุ่น | audit เองให้ความมั่นใจต่ำ ทั้งสองคำใช้ได้ ไม่คุ้มเปลี่ยน |
| #17 (เฉพาะส่วน SKILL.md) | ผ่อน นะคะ/นะครับ ในข้อความถึงลูกค้าใน SKILL ขั้นตอน 1 | ไม่มีคำตัดสินใดว่าอีเมลลูกค้าของ plugin "แข็งเพราะไม่มี นะ" (ที่แข็งคือไม่มีคำลงท้ายเลย) และการผ่อนในบรรทัดเดียวกับที่ห้าม ล่ม/จ้า เสี่ยงให้ นะ รั่วเข้าอีเมลผู้บริหาร จึงย้ายรายละเอียดไป email.md (D25) แทน |
| ช่องว่าง 1–4 (หนู, standup, ลา, การตัดบรรทัด) | เพิ่มกฎและแม่แบบใหม่ | ไม่มีโจทย์ bench ครอบคลุม จึงวัดผลไม่ได้ในรอบนี้ และทุกข้อเป็นการเพิ่ม ไม่ใช่การแก้สิ่งที่พัง · เสนอให้เพิ่มโจทย์ 3 ข้อ (standup async, แจ้งลา, หนู ในแชตถึงหัวหน้า) ลง `bench/tasks.json` ก่อนแล้วค่อยเขียนกฎในรอบ 0.3 · ช่องว่าง 5–6 รับบางส่วนใน D16 และ D25 เพราะมีหลักฐาน |

## 5. แผนวัดผลหลังแก้

งบ ≈ 12 USD · ราคาที่ใช้คิด: สร้างคำตอบ 0.09 USD ต่อข้อ · judge 0.04 USD ต่อครั้ง (คู่ละ 2 ครั้งสลับลำดับ)

### สิ่งที่รัน

| ขั้น | อะไร | ค่าใช้จ่าย |
|---|---|---|
| 1 | ตรวจเชิงกลไกก่อนรัน bench: `check-data`, unit test ทั้งหมด (รวม test ใหม่ของ D01 D15 D17 D20), `check_skills.py` (≤ 3,200), `build_cards.py --check`, `build_exports.py`, lint ตัวอย่างใน references ด้วยกฎ MC08 | 0 |
| 2 | **arm หลัก** `plugin-krap` (ผู้ใช้ตั้ง ครับ ตอนติดตั้ง = สถานะจริงของผู้ใช้ส่วนใหญ่) 30 โจทย์ × 1 รอบ | 2.70 |
| 3 | arm เทียบ `base-hint` 30 โจทย์: ใช้คำตอบเดิมจาก `2026-10-23-v2-r3` และ `terms-2026-10-23-v2-r3` (รุ่นเดียวกัน โจทย์เดียวกัน) โดยคัดลอก entry `base-hint` จาก `outputs.json` ของสองโฟลเดอร์นั้นเข้า `outputs.json` ของรอบใหม่ · ถ้า `bench.py judge` ไม่รับการรวมไฟล์ ให้สร้างใหม่ (+2.70 แล้วตัดขั้น 6 ออก) | 0 (หรือ 2.70) |
| 4 | judge `plugin-krap` vs `base-hint` ด้วย **Fable และ Opus** สลับลำดับ: 30 × 2 × 2 | 4.80 |
| 5 | **arm กรณีขอบ** `plugin` (particle auto ไม่ตั้ง) 30 โจทย์ × 1 รอบ เพื่อวัด D02 โดยตรง | 2.70 |
| 6 | judge arm ขอบ vs `base-hint` เฉพาะ 10 โจทย์ที่คำลงท้ายมีผล (slack-ask-senior, slack-decline-pm, slack-rollback, line-team-dinner, jira-blocked, jira-status, pr-review-junior, email-exec-incident, email-client-delay, email-client-api) ด้วย Opus สลับลำดับ: 10 × 2 | 0.80 |
| 7 | session bench `tools/bench_session.py` arm plugin 3 สถานการณ์ × 2 รอบ (วัด (e) และ (f)) | ~1.00 |
| | **รวม** | **≈ 12.00** (14.70 ถ้าต้องสร้าง base-hint ใหม่ ให้ตัดขั้น 6–7) |

ไม่รัน `plugin-cards` และไม่รันซ้ำ 3 รอบ เพราะ judge พลิกผล 14 จาก 30 โจทย์ระหว่างรอบ การวัดรอบเดียวจึงตัดสินได้เฉพาะเรื่องที่ผลต่างมาก (register, terms) และตัวชี้วัดเชิงกลไก ส่วน overall ใช้ดูว่า "ไม่แย่ลง"

### ตัวชี้วัดเชิงกลไก (script ตายตัว ไม่ใช้ judge) และเกณฑ์ผ่าน

วัดจาก `outputs.json` และ `raw/*.jsonl` ของ arm plugin ทั้งสอง

| ตัวชี้วัด | ตอนนี้ (ต่อรอบ 30 โจทย์) | เกณฑ์ผ่าน |
|---|---|---|
| คำตอบที่มีคำแปลทางการรั่ว (grep 21 สตริงในส่วน 1 ข้อ 2 เช่น ปรับโครงสร้างโค้ด, การทดสอบซ้ำ (regression), ระบบทดสอบแยก, บันทึกการเปลี่ยนแปลง, เวิร์กโฟลว์, คู่ค้า, การลองซ้ำ) | 7/30 | 0/30 |
| hook note มีบรรทัดคำแปลทางการ | 26/30 | 0/30 · ความยาว note มัธยฐานลดลง ≥ 40% |
| หมายเหตุคำลงท้าย (สตริง "ครับ หรือ ค่ะ" หรือ ครับ/ค่ะ) ใน arm auto | 8–9/30 ต่อรอบ และอยู่ท้ายร่าง รวม jira-blocked, pr-review-junior, line-team-dinner, translate-readme, slides-sprint-review, slack-rollback | ≤ 6/30 เฉพาะ slack-ask-senior, slack-decline-pm, email-* และอยู่ก่อนร่าง · 0 ใน Jira, PR review, LINE กลุ่ม, งานแปล, สไลด์ · 0 ใน arm krap |
| อีเมลถึงผู้บริหาร/ลูกค้าปิดด้วย "ขอบคุณมาก" (arm auto) | 1/3 ของ email-exec-incident | 0 |
| "ยังไม่ต้องตัดสินใจ", ข้อความแชตขึ้นต้น "แจ้งทีม" | พบ | 0 |
| placeholder `[…]` ต่อคำตอบ (ยกเว้น ux-microcopy ที่ใช้ [ปุ่ม] เป็นสัญกรณ์) | สูงสุด 19 (slides-proposal), 10 (pr-desc-upgrade), 8 (slides-sprint-review, email-client-api), 5 (email-client-delay, qa-test-plan) | ≤ 3 ทุกคำตอบ |
| ย่อหน้าสุดท้ายเป็นหมายเหตุ (ขึ้นต้นด้วย หมายเหตุ/ผม/(/ถ้า/โน้ต/ใส่) | 17–19/30 ต่อรอบ | ≤ 4/30 (บรรทัดที่อนุญาตอยู่ก่อนร่าง) |
| announce-maintenance: เปิด docs.md · ไม่มี "ถ้า"/"ใครมี" · เดือนเขียนเต็ม · วันที่คงตามผู้ใช้พร้อมบรรทัดเตือนก่อนร่าง | 0/3 เปิดไฟล์ | ครบทุกข้อ |
| ศัพท์ตรงคลังคำ (`bench.py report` คอลัมน์เดิม) | 93% | ≥ 93% |
| lint error+warn ต่อ 1,000 ตัวอักษร | 0.50 | ≤ 0.60 (MC08 ใหม่อาจเพิ่ม warn ที่ถูกต้อง) |
| session bench: ค่าใช้จ่ายต่อ session เทียบไม่มี plugin · รอบ en ที่เขียนไฟล์แล้วรัน | +18% · 3/3 | ≤ +18% · รายงานตัวเลข (ไม่ตั้งเกณฑ์ ใช้ตัดสินการทดลองถัดไปของ (e)) |

### เกณฑ์ผ่านจาก judge (plugin-krap vs base-hint, 30 คู่, นับเฉพาะที่สองลำดับตรงกัน)

- **ระดับภาษา**: แพ้ ≤ ชนะ ทั้ง Fable และ Opus (ตอนนี้ Fable 6–16, Opus 7–28 ต่อ 90 คู่ คือแพ้มากกว่าชนะ 3–4 เท่า) นี่คือเกณฑ์หลักของรอบนี้
- **ศัพท์เทคนิค**: แพ้ ≤ 4 จาก 30 ต่อ judge (ตอนนี้ราว 6–9 ต่อ 30) และไม่มีเหตุผล judge ที่พูดถึง "แปลศัพท์ที่ dev พูดอังกฤษ" ในโจทย์ team/business
- **โดยรวม**: Fable ชนะ ≥ 15 แพ้ ≤ 5 · Opus ชนะ ≥ แพ้ + 4 (ตอนนี้ Opus 37–33 ต่อ 90 คือเสมอ) · ถ้า Opus ยังเสมอแต่ตัวชี้วัดเชิงกลไกและ register/terms ผ่านทั้งหมด ถือว่าผ่านแบบมีเงื่อนไข เพราะ judge ทั้งสองตรงกันแค่ 43%
- **ทำตามโจทย์และเป็นธรรมชาติ**: ไม่แย่ลง (Fable task ≥ 12 ชนะ ≤ 4 แพ้ · natural ≥ 13 ชนะ ≤ 5 แพ้)
- arm กรณีขอบ (auto, 10 โจทย์, Opus): register แพ้ ≤ 5 จาก 10 (ตอนนี้แพ้เกือบทั้งหมด) และเหตุผล judge ไม่พูดถึง "หมายเหตุ/วงเล็บเรื่อง ครับ/ค่ะ เกะกะ" ในโจทย์ที่ไม่ใช่แชต/อีเมลถึงผู้ใหญ่

### ถ้าไม่ผ่าน

- register ยังแพ้ใน arm krap → ปัญหาไม่ใช่คำลงท้าย ให้ดึงเหตุผล judge ใหม่ด้วย script เดิมที่สร้าง `judge-reasons-*.md` และดูว่าคำที่ถูกตำหนิมาจาก reference ไหน (รอบนี้พบว่า 2 ประโยคที่ถูกตำหนิมาจากตัวอย่างในไฟล์ของเราเอง)
- terms ยังแพ้ → ดู hook note ของโจทย์นั้นก่อนสิ่งอื่น (`raw/*.jsonl` event `hook_response`) เพราะรอบนี้ต้นเหตุทั้งหมดอยู่ที่นั่น
- (e) ยังเกิด ≥ 2/3 → ทดลองถอด `allowed-tools: Bash(python3:*)` ในรอบ 0.2.3 แล้ววัด session bench อีกครั้ง (≈1 USD)

บันทึกผลลง `bench/results/<วันที่>-v3/` และสรุปใน `docs/DESIGN.md` §10 ตามแบบเดิม
