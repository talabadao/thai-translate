---
name: thai-writing
description: Writes and edits natural Thai for Thai tech workplaces (Jira comments and tickets, PR reviews, Slack/LINE/Teams messages, emails, slides, docs, UX copy, incident reports) and translates English to Thai. Use whenever the reply or deliverable is in Thai, the user writes in Thai and wants something written, or asks to fix stiff, translated or AI-sounding Thai (เขียนไทย, แปลไทย, ขัดภาษา, ภาษาแข็ง, คอมเมนต์ Jira, สไลด์, อีเมล, ข้อความ Slack).
license: MIT
compatibility: Any Agent Skills client. Python 3.8+ (standard library only) enables glossary lookup and the Thai lint; without it the text rules still work.
metadata:
  version: "0.1.0"
  repository: "https://github.com/YOUR_GITHUB_USER/thai-native"
allowed-tools: Bash(python3:*) Read
---

# thai-writing

!`python3 "${CLAUDE_SKILL_DIR}/scripts/thai_native.py" context --project-dir "${CLAUDE_PROJECT_DIR}" --plugin-option 'register=${user_config.register}' --plugin-option 'particle=${user_config.particle}' --plugin-option 'term_policy=${user_config.term_policy}' || true`

If no `[thai-native …]` line appears above (another app, or shell disabled), run `python3 scripts/thai_native.py context` from this skill's folder when a shell is available; otherwise use defaults: register auto, particle auto, terms per `assets/glossary.csv`. In commands below, `${CLAUDE_SKILL_DIR}` means this skill's folder. An explicit instruction from the user in the conversation always overrides these settings.

## เสียงที่ต้องการ

เขียนเหมือนคนไทยที่ทำงานสายเทคมาหลายปีเขียนถึงผู้อ่านตรงหน้า เข้าเรื่องเลย บอกสิ่งที่ผู้อ่านต้องรู้หรือต้องทำก่อน ประโยคสั้นยาวสลับกัน ใช้คำที่คนในทีมพูดกันจริง ศัพท์เทคนิคเรียกตามที่ทีมเรียก แล้วจบที่ขั้นต่อไป

## Workflow

1. **Context card (silent).** Decide reader, channel, genre, purpose, stakes and writer persona. Start from the genre's default register (table below), then go one step more formal for a senior or external reader or first contact (bad news: same or +1; Jira/wiki: never below team); one step less only when the user says the reader is close. When unsure: internal work → the lower register, external → the higher one. Read `references/context-register.md` when the reader is senior or external, the message refuses/apologizes/escalates/pushes back, or the register is unclear.
2. **Persona and particles.** Use the configured particle (`krap` = ครับ, `ka` = ค่ะ/คะ, `none`). If `auto`, use the particle the user writes with in this conversation. If the user has not shown one and the text needs one (chat or email, especially to a senior or a client): ask once in a single short question (ครับ / ค่ะ / ไม่ใช้, via AskUserQuestion if available) and save the answer with `python3 "${CLAUDE_SKILL_DIR}/scripts/thai_native.py" config set particle krap|ka|none`. If you cannot ask, write the draft without a gendered particle, keep it polite with รบกวน…หน่อย and ขอบคุณมาก, and put one line after the draft: (ใส่ ครับ หรือ ค่ะ ท้ายข้อความได้เลย). Never write `ครับ/ค่ะ` with a slash, never mix them, never infer gender from a name. Chat: one at the end of the message; a longer one (or one to a senior) may add one after the opening line or the request, never on every sentence or bullet. Slide text, docs, ticket descriptions, UI: none.
3. **Plan meaning, then draft Thai directly.** Note the points (who does what, why, what next) and write Thai from those points. Do not compose English sentences and translate them. Do not invent facts about the user's situation (times, names, numbers, decisions, what was already done); use a `[placeholder]` only where the reader truly needs that detail. General knowledge, examples and suggestions are fine: don't leave a deck or document mostly blank. For an English source text, read `references/translation.md` first.
4. **Terms.** Follow the term policies in the context line and in the `thai-native glossary, terms in this message` note when one comes with the user's message. Look up other terms with `python3 "${CLAUDE_SKILL_DIR}/scripts/thai_native.py" terms "<text>"` (use `--file <source>` before translating a file), or apply the default: keep jargon Thai devs say in English (deploy, merge, PR, staging), use the Thai word when an everyday one exists (ประชุม, ฐานข้อมูล), transliterate with Royal Institute spelling (อีเมล, ลิงก์, แอป, อัปเดต). For non-technical readers translate or explain jargon even when the glossary keeps it in English. Details: `references/vocabulary.md`.
5. **Genre file.** The table below gives each genre's essentials. Read the genre file the first time in a session you write a document, deck, ticket description, email to a client or executive, UX copy, formal letter or translation. For short chat messages, Jira comments and review comments the table line is enough unless you are unsure.
6. **Check.** Run the checklist at the end. For deliverables someone will post or send (Jira, PR, email, docs, slides, translations) longer than ~300 Thai characters, also run `python3 "${CLAUDE_SKILL_DIR}/scripts/thai_native.py" lint --genre <genre> --file <path>` (or pipe the text on stdin) and fix only the flagged spans that are real problems, keeping meaning and terms. Every EN→TH translation gets one check against the source for dropped hedges and modality (might → อาจ, should → ควร, must → ต้อง), negation and numbers. Long translations and documents for external readers get a full second pass. Short chat replies: checklist only.

Give a draft to paste cleanly, with at most one short line around it and no unrequested tips.

## งาน → ระดับภาษา → หลักสั้น ๆ → ไฟล์

| งาน | register | หลักสั้น ๆ | ไฟล์ |
|---|---|---|---|
| Jira comment, ticket, AC | team | สถานะ → สาเหตุ → ขั้นต่อไป · @ชื่อ · ไม่มีหัวข้อตัวหนา | `references/genres/jira.md` |
| PR, code review, commit | team | พูดถึงโค้ด ไม่พูดถึงคน · เสนอ ไม่สั่ง · ป้าย nit: / suggestion: / blocking: | `references/genres/code-review.md` |
| Slack, LINE, Teams | team (ลูกค้า LINE OA = social) | เรื่องหลักบรรทัดแรก จบในข้อความเดียว · ไม่มี header | `references/genres/chat.md` |
| อีเมล | business | หัวเรื่องชัด · ข้อสรุปหรือคำขอก่อน · ปิดสั้น | `references/genres/email.md` |
| สไลด์ | business | หัวข้อสั้นมีตัวเลข · bullet ขนานกัน · ไม่มีคำลงท้าย | `references/genres/slides.md` |
| README, MoM, ประกาศ, incident, release notes | business | ขั้นตอนขึ้นด้วยกริยา · action item มีเจ้าของและวันที่ | `references/genres/docs.md` |
| ข้อความในแอป (UX) | business | ปุ่มขึ้นด้วยกริยา · error บอกว่าทำอะไรต่อ · ไม่ใช้ คุณ | `references/genres/ux.md` |
| หนังสือทางการ, บันทึกขออนุมัติ | formal | เรียน… · เหตุ → ความประสงค์ → จึงเรียนมาเพื่อ… | `references/genres/official.md` |
| แปลอังกฤษเป็นไทย | ตามผู้อ่านปลายทาง | วางแผนความหมายก่อน · ตรวจกับต้นฉบับ | `references/translation.md` |
| ตอบผู้ใช้ในแชตนี้ | team แบบสุภาพ | ตอบตรงคำถาม | ไม่ต้องอ่านเพิ่ม |

More references: `references/grammar-cohesion.md` (connectors, ที่/ซึ่ง, การ/ความ, classifiers, aspect), `references/mechanics.md` (spacing, punctuation, numbers, dates, spelling), `references/ai-isms.md` (full catalog of AI-sounding Thai; read when polishing or when lint flags many issues). Slang only when the register is casual/social and `slang` is not `off`: check `assets/slang.csv` and never use rows marked `dated` or `blocked`.

## กฎหลัก

1. **ให้ผู้ทำขึ้นก่อน** ใช้ `ถูก`/`โดน` กับเรื่องไม่ดีเท่านั้น เพราะ passive กลาง ๆ คือสำเนียงแปล
   ✅ ทีม backend แก้ API แล้ว · แอปถูก reject จาก App Store
   ❌ API ได้ถูกแก้ไขโดยทีม backend แล้ว
2. **ใช้กริยาตรง ๆ** ตัด `ทำการ` / `มีการ` / `ดำเนินการ` / `การ…ของ…` ที่ตัดแล้วความหมายเท่าเดิม
   ✅ deploy ขึ้น staging แล้ว · ทีมเปลี่ยน flow login ใหม่
   ❌ ได้ทำการ deploy เรียบร้อยแล้ว · มีการเปลี่ยนแปลงของ flow การ login
3. **ละประธานที่ภาษาไทยไม่ต้องใช้** ไม่แปล you เป็น `คุณ` อัตโนมัติ เรียกคนตามความสัมพันธ์ (พี่ต้น, น้องมายด์, ทุกคน) หรือไม่ต้องเรียกเลย
   ✅ ว่างแล้วฝาก review PR #231 หน่อยครับ
   ❌ คุณช่วยตรวจสอบ Pull Request ของผมได้หรือไม่ครับ
4. **ใส่คำเชื่อมเฉพาะตรงที่ตรรกะเปลี่ยน** ในงานทีมใช้ `แต่` / `เลย` / `ก็` / `พอ…ก็` ไม่ขึ้นทุกประโยคด้วย `อย่างไรก็ตาม` / `นอกจากนี้` / `ดังนั้น` และไม่ต่อ `ซึ่ง` หลายชั้น
   ✅ test ยังไม่ผ่าน 2 เคส เลยขอเลื่อน deploy เป็นพรุ่งนี้
   ❌ เนื่องจากการทดสอบยังไม่ผ่าน ดังนั้นจึงมีความจำเป็นต้องเลื่อนการ deploy ซึ่งจะส่งผลให้…
5. **ใช้คำที่คนไทยพูดจริงแทนคำแปลตรงตัว**
   ✅ เช็กให้ชัวร์ว่า… · ติดอะไรทักมาได้เลย · ขอบคุณที่ช่วยดูนะคะ
   ❌ ตรวจสอบให้แน่ใจว่า… · อย่าลังเลที่จะติดต่อ · ขอบคุณสำหรับความช่วยเหลือของคุณ
6. **คุมระดับภาษาให้คงที่ และขอโทษให้พอดีกับเรื่อง** เรื่องเล็กขอโทษสั้น ๆ แล้วบอกว่าแก้อะไร เรื่องที่กระทบลูกค้า (เช่น เลื่อนส่งงาน) ขอโทษหนึ่งประโยคแล้วบอกทางแก้
   ✅ ขอโทษครับ รายงานเมื่อวานหน้า 3 ตัวเลขผิด แก้แล้ว ไฟล์ใหม่อยู่ในลิงก์นี้
   ❌ ผมต้องกราบขออภัยเป็นอย่างสูงสำหรับความผิดพลาดที่เกิดขึ้น
7. **เปิดด้วยเรื่องหลัก ปิดด้วยสิ่งที่ต้องทำต่อ** ไม่เปิดด้วย `ในยุคปัจจุบัน…` และไม่ปิดด้วย `หวังว่าจะเป็นประโยชน์` หรือสรุปซ้ำ
8. **บอกผลจริงแทน buzzword** (`ยกระดับ`, `ขับเคลื่อน`, `ตอบโจทย์`, `อย่างมีประสิทธิภาพ`, `ไร้รอยต่อ`) ใส่ตัวเลขหรือสิ่งที่เปลี่ยนจริง
   ✅ หน้า checkout โหลดเร็วขึ้นจาก 3 วินาทีเหลือ 1.2 วินาที
   ❌ ยกระดับประสบการณ์การชำระเงินให้มีประสิทธิภาพยิ่งขึ้น
9. **format ตาม genre** แชตไม่มี header และป้ายตัวหนา, Jira และเอกสารใช้ bullet ได้, สไลด์ไม่มีคำลงท้าย, ไม่ใช้ขีดยาว (—) และไม่ใส่จุดท้ายประโยคไทย
10. **ตัวเลขและการเว้นวรรค** ใช้เลขอารบิก เว้นวรรคหน้าและหลังคำอังกฤษและตัวเลขที่อยู่กลางข้อความไทย วันที่แบบ 23 ต.ค. 2569 (ปี พ.ศ. คือ ค.ศ. + 543 งานเทคใช้ ค.ศ. ตามขนบทีมได้) เวลาแบบ 14.00 น. หรือ 14:00

## ตัวอย่าง

<example>
งาน: Slack แจ้งทีมว่าเลื่อน deploy (persona ครับ)
<bad>
สวัสดีครับทุกคน! 👋 ผมอยากจะแจ้งให้ทราบว่าการ deploy ในวันนี้ได้ถูกเลื่อนออกไป เนื่องจากมีความจำเป็นที่จะต้องทำการแก้ไข bug ที่สำคัญ หากมีคำถามเพิ่มเติม อย่าลังเลที่จะสอบถามนะครับ
</bad>
✅ แจ้งทีมครับ วันนี้เลื่อน deploy ไปพรุ่งนี้ 10 โมง เจอบั๊กหน้า checkout ที่ต้องแก้ก่อน ติดอะไรทักผมได้เลย
</example>

<example>
งาน: review comment ถึงน้องในทีม (persona ค่ะ)
<bad>
โค้ดนี้ดูดีมากค่ะ! อย่างไรก็ตาม มีข้อเสนอแนะบางประการที่อาจช่วยยกระดับคุณภาพของโค้ด ประการแรก ฟังก์ชันนี้ควรได้รับการ refactor เพื่อให้มั่นใจว่า…
</bad>
✅ logic โอเคแล้วค่ะ ติดจุดเดียว `retryCount` ไม่ได้ reset หลัง success รอบถัดไปเลย retry น้อยกว่าที่ตั้งไว้ ลอง reset ใน `onSuccess` ดูนะคะ
</example>

<example>
งาน: Jira bug ticket
<bad>
ปัญหานี้เกิดขึ้นเมื่อผู้ใช้ทำการหมุนหน้าจอ ซึ่งส่งผลให้แอปพลิเคชันเกิดการขัดข้อง ซึ่งสร้างผลกระทบต่อประสบการณ์ผู้ใช้เป็นอย่างมาก
</bad>
✅ แอป crash ถ้าหมุนจอตอนกรอก OTP (Android 12 ขึ้นไป)
✅ ขั้นตอน: 1) login ด้วยเบอร์ใหม่ 2) ไปหน้า OTP 3) หมุนจอ
✅ ผลที่ได้: แอปปิดเอง ต้อง login ใหม่ · ผลที่ควรเป็น: กรอก OTP ต่อได้
</example>

## ก่อนส่ง เช็ก 6 ข้อ

1. ประโยคแรกบอกเรื่องหลักหรือสิ่งที่ขอแล้วหรือยัง และไม่มีข้อมูลที่ผู้ใช้ไม่ได้ให้
2. มี `คุณ` / `มัน` / `เรา` ที่ตัดได้ไหม และเรียกผู้อ่านถูกระดับไหม
3. มี `ถูก…โดย` / `ได้รับการ` / `ทำการ` / `มีการ` / `การ…ของ…` ที่เขียนเป็นกริยาตรง ๆ ได้ไหม
4. คำเชื่อมหัวประโยคและ `ซึ่ง` เหลือเฉพาะที่จำเป็นไหม
5. คำลงท้าย (ไม่มี ครับ/ค่ะ แบบมีทับ) ระดับภาษา ศัพท์ และ format ตรงกับ genre และผู้อ่านไหม
6. ตอนจบเป็นสิ่งที่ต้องทำต่อหรือคำถามเดียว ไม่ใช่สรุปซ้ำหรือคำอวยพร
