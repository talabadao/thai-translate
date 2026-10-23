# Changelog

## 0.2.1 (2026-10-23)

วัดผลให้เชื่อได้ขึ้น และแก้จุดที่ judge ชี้

- **ศัพท์ตามผู้อ่าน** ระดับ business (อีเมล สไลด์ เอกสาร MoM) ใช้นโยบายศัพท์ของทีม ใช้ ไทย (อังกฤษ) เฉพาะหนังสือทางการ (`term_bucket`) · ข้อความถึงผู้บริหาร ลูกค้า และสาธารณะเลี่ยงคำพูด (`ล่ม`, `จะได้…`)
- RG06 ไม่เตือนคำลงท้ายใน speaker notes ของสไลด์
- bench: ระบุรุ่น judge ชัดเจน (ค่าเริ่มต้น Opus, รุ่นอื่นเขียน `judgments-A-vs-B@MODEL.json`, ทุกคำตัดสินบันทึกรุ่น) · ผลชุดแรกของ 0.2.0 ติดป้าย `@sonnet` เพราะจริง ๆ Sonnet 5.5 ตัดสิน · arm `plugin-krap` จำลองคนที่ตั้งค่าคำลงท้ายแล้ว
- `tools/bench_session.py` วัดการใช้ต่อเนื่องหลายรอบใน session เดียว · `tools/bench_stats.py` รวมผลหลายรอบและหลาย judge
- ผล: ศัพท์ตรงคลังคำ 93% เทียบ 87–88% · lint 0.50 เทียบ 1.14–1.40 · ชนะ Claude ปกติทุก judge (เสียงข้างมาก 18–4) แต่ Opus ให้เสมอกับคำสั่งหนึ่งประโยค (37–33 จาก 3 รอบ) · ใช้ต่อเนื่องแพงขึ้น 18% ช้าลง 30% · judge ต่างรุ่นตรงกันแค่ 44–50%

## 0.2.0 (2026-10-23)

ดันความรู้เข้า context ให้ตรงงาน แทนรอให้ Claude ไปค้นเอง และเพิ่มด่านตรวจที่ script ตัดสินได้แน่นอน

- **การ์ดความรู้** `assets/cards.jsonl` สร้างจาก `references/` และ `patterns.json` ด้วย `tools/build_cards.py` (CI ตรวจความสด): core 9 · register 3 · pattern 70 · lint หนึ่งใบต่อกฎ · example 26
- **prompt hook** บอกว่าศัพท์ในข้อความเขียนแบบไหน (`prompt_hook`) และส่งการ์ด core ของ genre, register และ pattern ของงานแปลได้ถ้าเปิด `prompt_cards` (ค่าเริ่มต้น off เพราะ A/B 30 โจทย์ ดันการ์ดชนะ 4 แพ้ 11 เสมอ 15 ดู docs/DESIGN.md §7 ภายหลังพบว่าเป็นผลของ Sonnet judge ส่วน Opus ให้ 14–12) · SessionStart หลัง compact ให้การ์ดกลับมาได้
- **lint hook** แนบ ❌/✅ ของกฎที่เจอไม่เกิน 3 กฎ
- คำสั่ง `card`, `search`, `examples`, `prep`, `terms --domain` · ศัพท์อังกฤษรูปผัน (plural, -ed, -ing) ตรงคลังคำ
- **`check-source`** เทียบคำแปลกับต้นฉบับ: ตัวเลข, URL, code, placeholder, คำปฏิเสธ, modality, ศัพท์ · **`compare`** ตัดสิน keep / revert / review รายย่อหน้าระหว่างร่างแรกกับฉบับแก้ (`--merged` คืนย่อหน้าที่แย่ลง) · `thai-translate` แก้หนึ่งรอบแบบมีด่าน `thai-polish` ใช้ `compare`
- **Stop hook** (`stop_hook`, ค่าเริ่มต้น auto) ขอคำตอบใหม่หนึ่งรอบเมื่อคำตอบสุดท้ายมีจุดผิดแน่ เช่น ครับ/ค่ะ แบบมีทับ หรือ `นะค่ะ`
- **`thai-learn`** เรียนจากที่ผู้ใช้แก้ร่างของ AI แบบ local แล้วเสนอเป็นศัพท์หรือกฎ lint ส่วนตัว ผู้ใช้อนุมัติทีละข้อ (ปิดไว้เป็นค่าเริ่มต้น)
- กฎ lint ใหม่: RG16 ภาษาแชตของ dev ในงานทางการ, RG17 ครับ/ค่ะ แบบมีทับ, MC10 อักษรภาษาอื่นติดคำไทย, AI15 เสนอปรับร่างที่ไม่ได้ขอ, AI16 พูดถึงตัวเครื่องมือ, TR19 คำอังกฤษรูปผันในข้อความไทย (รวม 75 กฎ)
- คลังคำ 495 คำ (เพิ่มสาย mobile, QA, CI) · แยกผู้อ่านสายเทคที่ไม่ใช่ทีม (ไทย (อังกฤษ) ครั้งแรก) กับผู้อ่านนอกสายเทค (ภาษาไทยทั่วไป ไม่มีวงเล็บอังกฤษ)
- SKILL: ไม่รู้คำลงท้ายและถามไม่ได้ ให้สุภาพด้วยคำอื่นแทน · ข้อความถึงผู้ใช้แอปหรือสาธารณะใช้ business · template เป็นเมนู ไม่เติมหัวข้อที่ไม่ได้ขอ
- bench: arm ควบคุม `base-hint` (คำสั่งหนึ่งบรรทัด), `plugin-noglossary`, `plugin-nocards`, `plugin-randcards` · judge retry และแยก error ออกจากเสมอ · sign test, Wilson CI, ความยาวคำตอบ · bench ศัพท์ 12 โจทย์
- แก้ผล bench ของ 0.1.0: judge ล้มเหลว 13 ครั้งแล้วถูกนับเป็นเสมอ ผลจริงหลัง judge ใหม่คือชนะ 14 แพ้ 0 เสมอ 4
- งานวิจัยเพิ่ม 3 ชุด: retrieval และ index (08), เทคนิค NLP/MT (09), การวัดผลและการเรียนจากการใช้งาน (10)

## 0.1.0 (2026-10-23)

- skill หลัก `thai-writing`: workflow วิเคราะห์บริบท → วางแผนความหมาย → เขียนไทยโดยตรง → ตรวจ, กฎหลัก 10 ข้อ, ตัวอย่าง ❌/✅
- reference: ระดับภาษาและบริบท, ไวยากรณ์และคำเชื่อม, การแปล, AI-isms, mechanics, คลังคำ และ 8 genre (Jira, code review, chat, email, slides, docs, UX, หนังสือทางการ)
- คลังคำศัพท์เทค 375 คำ, คลังสแลง 344 คำพร้อมสถานะ, lint 69 กฎ, presets 5 ระดับภาษา
- `thai_native.py`: context, terms, lint (+autofix), config, hook, check-data
- skill ที่ผู้ใช้เรียกเอง: thai-polish, thai-translate, thai-config, thai-term
- hook PostToolUse (lint ไฟล์ .md และไฟล์ข้อความ) และ PreToolUse (lint ก่อนโพสต์ผ่าน MCP, ปิดไว้ก่อน)
- exports สำหรับ AGENTS.md, Cursor, Copilot, ChatGPT
- bench blind A/B และเคสของ `claude plugin eval`
- งานวิจัย 7 ชุดใน `docs/research/`
