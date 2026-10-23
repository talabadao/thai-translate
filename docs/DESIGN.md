# thai-native: เอกสารออกแบบ

> สถานะ: v0.2.0 (ต.ค. 2569) · ผลวิจัยประกอบอยู่ใน [`docs/research/`](research/)

## 1. ปัญหาที่แก้

ภาษาไทยที่ Claude เขียน "ถูก" แต่ไม่ค่อย "เป็นธรรมชาติ" อาการที่เจอบ่อย:

- โครงประโยคแบบอังกฤษ: `ถูก…โดย`, `การ…ของ…` ซ้อนกัน, `ซึ่ง` ต่อกันหลายชั้น, ขึ้นประโยคด้วย `อย่างไรก็ตาม` / `นอกจากนี้` ทุกย่อหน้า
- เลือกคำแปลตรงตัว เช่น `ตรวจสอบให้แน่ใจว่า`, `อย่าลังเลที่จะ`, `ขอบคุณสำหรับความช่วยเหลือของคุณ`
- ระดับภาษาไม่เข้ากับงาน: ใช้ `คุณ` กับเพื่อนร่วมทีม, ขอโทษเป็นอย่างสูงกับเรื่องเล็ก, ใส่ `ครับ` ในสไลด์
- แปลศัพท์ที่ทีม dev ไทยพูดเป็นอังกฤษอยู่แล้ว (`deploy` → การปรับใช้, `comment` → หมายเหตุ)
- ติดนิสัยการเขียนของ AI: เปิดด้วย `ในยุคปัจจุบัน`, ปิดด้วย `หวังว่าจะเป็นประโยชน์`, bullet และตัวหนาเต็มข้อความแชต

งานวิจัยยืนยันว่าต้นเหตุหลักอยู่ที่ **โครงสร้างประโยค** มากกว่าคำศัพท์ (ดู research 04 หัวข้อ 1) ปลั๊กอินจึงต้องแก้ทั้งโครงสร้าง คำศัพท์ และระดับภาษา ไม่ใช่แค่แบนคำ

## 2. หลักคิดจากงานวิจัย และกลไกที่ใช้

| หลักคิด | ที่มา | กลไกใน thai-native |
|---|---|---|
| จุดประสงค์ของงานเป็นตัวกำหนดวิธีเขียน (Skopos) | ทฤษฎีการแปล (research 02) | ขั้นแรกของ workflow คือสรุป "การ์ดบริบท": ใครอ่าน ช่องทาง ประเภทงาน อยากให้ผู้อ่านทำอะไร |
| SPEAKING model ของ Hymes | ภาษาศาสตร์สังคม (research 03) | การ์ดบริบท 7 คำถาม + ตารางปรับระดับ ±2 ขั้น |
| ทิ้งรูปคำต้นฉบับ แล้วเขียนใหม่จากความหมาย (Interpretive Theory) | ทฤษฎีการแปล (research 02) | สั่งให้คิดเป็นประเด็น แล้วร่างไทยจากประเด็นโดยตรง ไม่ร่างอังกฤษแล้วแปล |
| Interference / translationese universals | Toury, Baker (research 02) | lint จับ pattern เชิงกลไก + reference คู่ ❌/✅ ตอนแก้งาน |
| ระดับภาษา 5 ระดับตามหลักสูตรไทย | หลักสูตรภาษาไทย (research 03) | 5 preset: formal, business, team, casual, social |
| ตัวอย่างคุมสไตล์ได้แม่นกว่าคำอธิบาย, 3–5 ตัวอย่างก็พอ | Anthropic docs, งานวิจัย few-shot (research 04) | SKILL.md มีคู่ ❌/✅ 3 คู่ ต่าง genre; ไฟล์ genre มีอีกไฟล์ละ 1–4 คู่ |
| บอกสิ่งที่ให้ทำพร้อมเหตุผล ดีกว่าห้ามเฉย ๆ | Anthropic docs (research 04) | กฎทุกข้อเขียนเป็น "ทำแบบนี้ เพราะ…" ลิสต์คำห้ามยาว ๆ อยู่ใน lint ไม่อยู่ใน context |
| Progressive disclosure | Agent Skills spec (research 07) | description ~150 token → SKILL.md เมื่อใช้ → reference เฉพาะ genre ที่ทำ → script ทำงานนอก context |
| ภาษาไทยกิน token มากกว่า | วัดจริงกับ Claude: ไทย ≈ 2.1 เท่าของอังกฤษ (§4) | คำสั่งเชิงขั้นตอนเป็นอังกฤษ, เสียง ตัวอย่าง และ checklist เป็นไทย (hybrid) |
| งานที่ deterministic ให้ script ทำ | Agent Skills best practices | glossary lookup, lint, config อยู่ใน `thai_native.py` (stdlib ล้วน) |
| self-review ต้องสั้น ไม่สั่ง "ตรวจทุกอย่าง" | Anthropic เตือนเรื่อง over-verification | checklist 6 ข้อ + lint เฉพาะงานที่ส่งต่อ แก้เฉพาะจุดที่ flag |

## 3. สถาปัตยกรรม

```text
thai-native/                       # repo = marketplace = plugin root
├── .claude-plugin/
│   ├── plugin.json                # manifest + userConfig (register, particle, term_policy, file_hook)
│   └── marketplace.json           # source "./"
├── skills/
│   ├── thai-writing/              # skill หลัก (Claude เรียกเอง) · portable ตาม Agent Skills spec
│   │   ├── SKILL.md               # ≤ ~3k token: workflow, กฎหลัก, ตัวอย่าง, checklist
│   │   ├── references/            # โหลดเฉพาะเมื่อจำเป็น
│   │   │   ├── context-register.md
│   │   │   ├── grammar-cohesion.md
│   │   │   ├── translation.md
│   │   │   ├── ai-isms.md
│   │   │   ├── mechanics.md
│   │   │   ├── vocabulary.md
│   │   │   └── genres/{jira,code-review,chat,email,slides,docs,ux,official}.md
│   │   ├── assets/
│   │   │   ├── glossary.csv       # คลังนโยบายศัพท์
│   │   │   ├── slang.csv          # คำสมัยใหม่/สแลง + status + risk
│   │   │   ├── patterns.json      # กฎ lint
│   │   │   ├── presets.json       # register + genre defaults
│   │   │   └── cards.jsonl        # การ์ดความรู้ที่มี ID (สร้างจาก references/ + patterns.json)
│   │   └── scripts/
│   │       ├── thai_native.py     # context / terms / lint / config / hook / check-data + dispatch
│   │       ├── thai_index.py      # การ์ด: card / search / examples / prep, router ของ prompt hook
│   │       ├── thai_check.py      # check-source (เทียบต้นฉบับ) / compare (ด่านรับฉบับแก้)
│   │       ├── thai_gate.py       # Stop hook: ขอแก้หนึ่งรอบเมื่อคำตอบมีจุดผิดแน่
│   │       └── thai_learn.py      # thai-learn: เรียนจากที่ผู้ใช้แก้ (local, เปิดเอง)
│   ├── thai-polish/               # /thai-native:thai-polish  (ผู้ใช้เรียก)
│   ├── thai-translate/            # /thai-native:thai-translate
│   ├── thai-config/               # /thai-native:thai-config
│   ├── thai-term/                 # /thai-native:thai-term
│   └── thai-learn/                # /thai-native:thai-learn
├── hooks/hooks.json               # UserPromptSubmit (ศัพท์ + การ์ด), PostToolUse (lint ไฟล์), PreToolUse (ก่อนโพสต์ผ่าน MCP, ปิดไว้ก่อน), Stop (ด่านคำตอบสุดท้าย), SessionStart (หลัง compact)
├── evals/                         # เคสของ `claude plugin eval`
├── bench/                         # blind A/B: โจทย์, ผล, สคริปต์
├── exports/                       # AGENTS.md, Cursor, Copilot, ChatGPT (build จาก source เดียว)
├── tools/                         # check_skills, build_exports, build_cards, eval_router, package_skills, bench, set_owner
└── docs/ (DESIGN.md, CONTENT_GUIDE.md, lint-calibration.md, research/)
```

**ทำไมมี skill ที่ Claude เรียกเองแค่ตัวเดียว:** description ของทุก skill ที่ model เรียกได้อยู่ใน context ตลอดเวลา (~100 token ต่อ skill) และ Claude Code ตัด description ทิ้งเมื่อ skill listing เกินงบ การรวมทุก genre ไว้ใน `thai-writing` แล้วแยกรายละเอียดเป็น reference ทำให้ต้นทุนตอนไม่ได้ใช้ต่ำที่สุด ส่วน skill อื่นเป็นคำสั่งที่ผู้ใช้เรียกเอง (`disable-model-invocation: true`) จึงไม่กิน context

**ทำไม script และข้อมูลอยู่ใน skill หลัก:** ตอนติดตั้งผ่าน `npx skills add` หรืออัปโหลดเข้า claude.ai ระบบจะคัดลอกแต่ละ skill แยกโฟลเดอร์ ถ้า script อยู่นอก skill จะหายไป

## 4. งบ token

วัดจาก `claude -p --output-format json` (Claude Code v2.1.308, ต.ค. 2569) โดยส่งเนื้อหาเดียวกันเป็นไทยและอังกฤษ:

| ข้อความ | ตัวอักษร | token |
|---|---|---|
| กฎ 6 ข้อ ภาษาอังกฤษ | 382 | ~122 |
| กฎ 6 ข้อเดียวกัน ภาษาไทย | 785 | ~262 |

ภาษาไทยเฉลี่ยราว 3 ตัวอักษรต่อ token และแพงกว่าอังกฤษราว 2.1 เท่าเมื่อสื่อความเดียวกัน

| สถานะ | สิ่งที่อยู่ใน context | เป้าหมาย |
|---|---|---|
| ติดตั้งแล้ว ยังไม่ใช้ | description ของ `thai-writing` | ≤ 150 token |
| เขียนงานไทย 1 ชิ้น | SKILL.md + ผล `context` (config + ศัพท์หลัก) | ≤ 3,500 token ต่อ session (โหลดครั้งเดียว) |
| งานเฉพาะ genre | + ไฟล์ genre 1 ไฟล์ | + 1,000–1,600 token |
| lint | เฉพาะ output ของ script | ≤ 400 token ต่อครั้ง |
| hook หลังเขียนไฟล์ | เฉพาะเมื่อเจอปัญหา + การ์ด ❌/✅ ของกฎที่เจอ ≤ 3 กฎ | ≤ 300 + ~80 token |
| prompt hook | ศัพท์ในข้อความที่อยู่ในคลังคำ (+ การ์ดของงาน ถ้าเปิด `prompt_cards`) | ศัพท์ ≤ ~250 token · การ์ดมัธยฐาน ~590 token · ข้อความอังกฤษล้วน 0 |
| Stop hook | 0 เมื่อคำตอบไม่มีจุดผิดแน่ ถ้ามี ขอคำตอบใหม่หนึ่งรอบ | ≤ 3 ครั้งต่อ session |

`tools/check_skills.py` ประเมิน token ของทุกไฟล์และ fail CI ถ้า SKILL.md เกินงบ

**วัดจริงใน bench 0.1.0 (18 โจทย์ single-shot, Claude Code + Sonnet 5.5):** token รวมต่อโจทย์ (รวม system prompt ที่ cache) จาก 43,685 เป็น 107,895 และค่าใช้จ่ายจาก $0.055 เป็น $0.087 ส่วนต่างเกือบทั้งหมดมาจาก API round trip ที่เพิ่ม (เรียก Skill 1 รอบ + อ่านไฟล์ genre 0–1 รอบ) ซึ่งส่ง context เดิมราว 43k token ซ้ำแบบ cache ส่วนเนื้อหาของ skill เองเพิ่มแค่ ~3k token รอบแรก (round 1 ที่ให้อ่านไฟล์ genre ทุกครั้งใช้ 121,650 token รอบ 2 ใส่หลักสั้น ๆ ของแต่ละ genre ไว้ในตารางของ SKILL.md แล้วอ่านไฟล์เฉพาะงานเอกสาร จึงลดลง 11%) ใน 0.2.0 (30 โจทย์ ชุดโจทย์ต่างจากเดิม) ค่าใช้จ่ายเฉลี่ย $0.057 → $0.092 ต่อโจทย์

## 5. ฟีเจอร์หลัก 4 ข้อ

### 5.1 เลือกระดับภาษาได้

- 5 preset (`formal` · `business` · `team` · `casual` · `social`) นิยามใน `assets/presets.json` และ `references/context-register.md`
- ค่าเริ่มต้นมาจากประเภทงาน (เช่น Jira → team, สไลด์ → business, อีเมลลูกค้า → business/formal) แล้วปรับตามสัญญาณ: ผู้อ่านอาวุโส, คนนอก, บันทึกถาวร, ข่าวร้าย (สูงสุด ±2 ขั้น)
- ตั้งค่าถาวรได้ 3 ชั้น: `userConfig` ของ plugin (ส่งเข้า script ผ่าน `--plugin-option` ในบรรทัด `!`) → ไฟล์ผู้ใช้ `~/.config/thai-native/config.json` → ไฟล์ทีม `.thai-native/config.json` ใน repo (ชั้นหลังชนะ) และสั่งในแชตได้ทุกเมื่อ ("เขียนแบบทางการ")
- คำลงท้าย (`particle`: ครับ / ค่ะ / none) ห้ามเดาจากชื่อ ถ้าไม่ได้ตั้ง ให้ดูจากข้อความของผู้ใช้เอง หรือเลือกโครงที่ไม่ระบุเพศ

### 5.2 คุมศัพท์เฉพาะได้รายคำ

ทุกคำใน `assets/glossary.csv` มีนโยบาย 4 แบบ:

| policy | ผลลัพธ์ | ตัวอย่าง |
|---|---|---|
| `keep_en` | คงอังกฤษ | deploy ขึ้น staging แล้ว |
| `translit` | ทับศัพท์ (สะกดตามราชบัณฑิตฯ) | เจอบั๊กหน้า login |
| `th_en` | ไทยตามด้วยวงเล็บอังกฤษ | ระบบยืนยันตัวตน (authentication) |
| `translate` | ใช้คำไทย | ประชุม, ฐานข้อมูล |

แต่ละคำมี `formal_policy` และ `casual_policy` แยกได้ เช่น `comment` เป็น keep_en ในทีม แต่เป็น `ความคิดเห็น (comment)` ในเอกสารทางการ

ลำดับการตัดสิน (สูงไปต่ำ): คำสั่งในแชต → override รายคำในไฟล์ทีม → override ในไฟล์ผู้ใช้ → `term_policy` รวม (ถ้าตั้ง ใช้กับคลังคำหลักเท่านั้น ไม่ทับคำที่ทีมหรือผู้ใช้เพิ่มเองใน `glossary.csv`) → นโยบายตาม register ของคำ → นโยบาย default ของคำ ถ้าคำไม่อยู่ในคลัง ใช้หลักทั่วไปใน `references/vocabulary.md`

ทีมเพิ่มศัพท์ของตัวเองได้ด้วย `.thai-native/glossary.csv` (format เดียวกัน, ใส่เฉพาะ field ที่ต่าง) แล้ว commit ร่วมกันใน repo

### 5.3 ภาษาอัปเดตได้เสมอ

- `assets/slang.csv` มี `status` (trending / stable / dated), `year`, `risk` (none / caution / blocked) ใช้ได้เฉพาะ register casual/social และเมื่อ `slang` ไม่ได้ปิด
- ช่องทางหลักคือ community: issue form "เสนอคำศัพท์", PR ที่ CI ตรวจ schema, คำซ้ำ และค่า enum
- คำใหม่เข้าเป็น `trending` ก่อน ทบทวนทุก 6 เดือนว่าจะเลื่อนเป็น `stable` หรือเลิกใช้ (`dated`) คำที่ dated แล้วฟังเชย ปลั๊กอินจึงเลี่ยง
- ไม่ scrape เนื้อหาที่มีลิขสิทธิ์: เก็บแค่ตัวคำ ความหมายที่เขียนเอง และตัวอย่างที่แต่งเอง
- ทีมและผู้ใช้เพิ่มคำของตัวเองได้ทันทีผ่านไฟล์ overlay ไม่ต้องรอ release

### 5.4 ไม่กิน token เกินจำเป็น

ดู §4 กลไกหลัก: skill ที่ model เรียกได้ตัวเดียว, reference โหลดตาม genre, คลังคำไม่เข้า context ทั้งไฟล์ (script ดึงเฉพาะคำหลักหรือคำที่เจอในงาน), lint รันนอก context, hook เงียบเมื่อไม่มีปัญหา

## 6. Lint

`thai_native.py lint` ตรวจข้อความไทยด้วยกฎใน `assets/patterns.json`

- หมวด: `translationese`, `ai-ism`, `connector`, `register`, `terminology`, `mechanics`, `spelling`
- ระดับ: `error` (ผิดแน่ เช่น สะกดผิด, ครับปนค่ะ), `warn` (น่าจะเป็นภาษาแปล), `info` (ข้อสังเกตเชิงสไตล์)
- กฎแบบนับความถี่ (`max_per_1k`, `min_count`) สำหรับคำที่ถูกไวยากรณ์แต่ใช้ถี่เกิน เช่น `ซึ่ง`, `สามารถ`, คำเชื่อมหัวประโยค
- ข้าม code block, inline code, URL, front matter และบรรทัดตัวอย่างที่ขึ้นต้นด้วย ❌
- `--fix` แก้ให้อัตโนมัติเฉพาะกฎที่ปลอดภัย (คำสะกดผิด และ ค่ะ/คะ ผิดรูป เช่น `นะค่ะ`)
- ทุกกฎ regex ต้องมีตัวอย่าง `bad` และ `good` ซึ่ง CI ตรวจว่าจับถูกและไม่จับผิด

ใช้ได้ 3 ทาง: (1) Claude รันเองตามขั้นตอนใน SKILL.md สำหรับงานที่ส่งต่อ (2) hook `PostToolUse` หลังเขียนไฟล์ `.md` หรือไฟล์ข้อความอื่นที่มีภาษาไทย (3) hook `PreToolUse` ก่อนโพสต์ข้อความผ่าน MCP ของ Jira, Confluence, Slack, Linear หรือ Notion โหมด `block-once` ให้แก้ก่อนครั้งเดียว ปิดไว้เป็นค่าเริ่มต้น

## 7. การ์ดความรู้: ดันเข้า context แทนรอให้ Claude ไปค้น

งานวิจัย [08](research/08-retrieval-indexing.md) วัดจาก bench พบว่าปัญหาไม่ใช่ความเร็วในการค้น แต่ Claude แทบไม่ไปค้นเอง: สั่ง `terms` 0 จาก 30 โจทย์ ไม่เปิด `translation.md` ในงานแปลเลย และเปิดไฟล์ genre แค่ 4 จาก ~10 งานที่ควรเปิด แต่ละครั้งที่ต้องไปเปิดไฟล์เองยังเสีย round trip ที่แพงกว่าเนื้อหาในไฟล์หลายเท่า จึงเปลี่ยนจาก pull เป็น push

- **การ์ด** (`assets/cards.jsonl`) คือความรู้ชิ้นเล็กที่มี ID: `core` ของแต่ละ genre (≤ 500 token), `pattern` ของงานแปล 70 ใบ (มี `trigger_en` จับโครงอังกฤษในต้นฉบับ เช่น `, which`, passive, `make sure`), `register` 3 ใบ, `lint` หนึ่งใบต่อกฎ (ID เดียวกับกฎ), `example` 26 ใบ เนื้อหาอยู่ที่เดียวใน `references/` ในช่วง `<!-- card: … -->` และ `tools/build_cards.py` สร้างไฟล์การ์ด (CI ตรวจว่าไม่ล้าสมัย)
- **prompt hook** (เปิดด้วย `prompt_cards on` ดูผล A/B ด้านล่าง) เลือกการ์ดด้วยโครงสร้างก่อนความคล้าย: keyword router หา genre (งานแปล/เกลา > ช่องทางที่ระบุ > ประเภทเอกสาร ถ้าเจอเกิน 2 genre ไม่ส่ง core) ส่ง `core` ครั้งเดียวต่อ session (จำตาม `session_id` และลืมหลัง compact), ส่ง `register` เมื่อเจอสัญญาณผู้อ่าน (หัวหน้า ลูกค้า ขอโทษ ปฏิเสธ) และในงานแปลที่มีต้นฉบับอังกฤษ ≥ 200 ตัวอักษร ส่ง `translate.core` กับการ์ด pattern ที่ trigger จากต้นฉบับไม่เกิน 8 ใบ รวมทั้งหมดไม่เกิน 4,000 ตัวอักษร ข้อความอังกฤษล้วนไม่ได้อะไรเลย
- **lint hook** แนบ ❌/✅ และวิธีแก้ของกฎที่เจอไม่เกิน 3 กฎ (feedback ตรงจุดตาม "อาการ" แม่นกว่าการเดาจาก prompt)
- **pull ยังมี** สำหรับงานที่ hook ไม่เห็น: `card <ID>`, `search "<คำ>"` (BM25 บน character 3-gram ของไทย + คำอังกฤษ ไม่ต้องตัดคำ ไม่มีไฟล์ index สร้างในหน่วยความจำทุกครั้งราว 13 ms), `examples --genre`, `prep --file` (ศัพท์ + การ์ดแปลของต้นฉบับ), `terms --domain mobile` (ศัพท์ทั้งหมวด)
- บรรทัด `!` ใน SKILL.md คงที่ เพราะถ้าผลต่างกันทุกครั้ง SKILL.md ทั้งก้อนจะถูกแนบซ้ำทุกครั้งที่เรียก skill เนื้อหาที่เปลี่ยนตามงานจึงอยู่ใน hook
- ศัพท์อังกฤษรูปผัน (pushes, rolled back) สร้างจากฝั่งคลังคำตอนโหลด ไม่ stem ข้อความของผู้ใช้ และ prompt hook ไม่จับคำไทย (ลองแล้วได้คำซ้ำที่ไม่มีข้อมูลใหม่)
- bench มี arm `plugin-cards` (ดันการ์ด), `plugin-nocards` (ไม่ดัน) และ `plugin-randcards` (การ์ดสุ่มงบเท่ากัน ผ่าน env `THAI_NATIVE_CARDS_RANDOM=1`) ไว้เป็นกลุ่มควบคุม

**ผล A/B (0.2.0): ดันการ์ดทำให้แย่ลง จึงปิดไว้เป็นค่าเริ่มต้น** โจทย์ 30 ข้อ (18 ข้อหลัก + 12 ข้อศัพท์หนัก) judge แบบ blind สองลำดับ: ดันการ์ดชนะ 4 แพ้ 11 เสมอ 15 (sign test p ≈ 0.12 ยังไม่มีนัยสำคัญ แต่ทิศทางตรงกันทั้งสองชุดโจทย์) สิ่งที่เห็นในคำตอบและเหตุผลของ judge:

1. Claude ข้าม skill เมื่อ hook ส่งการ์ดมาให้แล้ว: skill ทำงานเอง 25/30 เทียบกับ 29/30 และโจทย์ที่ข้าม skill แพ้เกือบทั้งหมด
2. การ์ด core มีโครง template ทำให้ Claude เติมทุกช่อง (`build ?`, `env ?`, หัวข้อที่ไม่ได้ขอ) แม้ SKILL.md บอกว่า template เป็นเมนู
3. แปลศัพท์ที่ทีมพูดเป็นอังกฤษมากขึ้น (แปลเกิน 9 เทียบ 5) เช่น `ชุดการทดสอบ` แทน test suite

บทเรียน: งานวิจัยเรื่อง retrieval ส่วนใหญ่วัดกับงานที่โมเดลขาดข้อมูล แต่งานของเราคือการคุมสไตล์ การดันข้อความกฎเพิ่มเข้ามาแข่งกับ SKILL.md ทำให้น้ำหนักของ workflow หลักลดลง การ์ดจึงยังอยู่ในบทบาทที่วัดแล้วไม่ทำให้แย่ลง: แนบกับผล lint (feedback ตามอาการ) และให้ Claude หรือคนค้นเองด้วย `card` `search` `prep` ถ้าจะลองดันอีกครั้ง ควรดันแค่บรรทัดเดียวที่ชี้ไปที่ skill แทนเนื้อหาการ์ด แล้ววัดใหม่

วัด router กับโจทย์ใหม่ 22 ข้อที่เขียนก่อนมี router (`tools/eval_router.py`): genre ถูก 22/22, core card precision/recall 1.00/1.00, การ์ดที่ส่งจริงทั้งหมด precision 0.95 recall 0.90 ข้อความอังกฤษล้วน 5 ข้อไม่ได้การ์ด hook ทั้งตัวใช้เวลา p95 ราว 116 ms คนเขียนโจทย์กับ regex เป็นคนเดียวกัน ตัวเลขนี้จึงน่าจะดีเกินจริง

## 8. ด่านตรวจ

ปลั๊กอินมีด่านสามจุด แต่ละจุดเลือกเฉพาะสิ่งที่ script ตัดสินได้แน่นอน ส่วนที่ต้องใช้วิจารณญาณให้ Claude ตัดสิน

1. **เทียบกับต้นฉบับ** (`check-source`, ใช้ใน `thai-translate`): ตัวเลข (รวม 1,000/1000, %, พ.ศ./ค.ศ., 2 PM = 14.00 น.), URL, code, placeholder, @mention, เลข ticket, โครง Markdown, คำปฏิเสธ และ modality (might → อาจ, should → ควร, must → ต้อง) รายย่อหน้าเมื่อจำนวนย่อหน้าตรงกัน และนโยบายศัพท์ งานวิจัย [09](research/09-nlp-quality-techniques.md) พบว่าการเกลาซ้ำทำให้ลื่นขึ้นแต่ความหมายเพี้ยนบ่อย โดยเฉพาะเมื่อไม่เห็นต้นฉบับ ด่านนี้จึงมาก่อนการเกลา
2. **รับหรือไม่รับฉบับแก้** (`compare`, ใช้ใน `thai-polish` และรอบแก้ของ `thai-translate`): เทียบร่างแรกกับฉบับแก้ทีละย่อหน้า ดูสัดส่วนที่เปลี่ยน, lint ก่อน/หลัง, ตัวเลข code และคำปฏิเสธที่หายไป แล้วตัดสิน keep / revert / review และ `--merged` คืนย่อหน้าที่แย่ลงให้อัตโนมัติ ระบบที่รับฉบับแก้ทุกครั้งผลแกว่ง ส่วนระบบที่เลือกรับเฉพาะฉบับที่ดีขึ้นจริงดีขึ้นต่อเนื่อง
3. **คำตอบสุดท้ายในแชต** (Stop hook, `thai_gate.py`): ร่างที่ผู้ใช้จะเอาไปวางใน Slack หรือ LINE ส่วนใหญ่อยู่ในคำตอบ ไม่ได้เป็นไฟล์ lint hook จึงไม่เห็น ด่านนี้ตรวจเฉพาะจุดที่ผิดในทุกบริบท (ครับ/ค่ะ แบบมีทับ, `นะค่ะ`, คำถามลงท้าย `ค่ะ`, ไม้ตรีบนอักษรต่ำ) แล้วขอคำตอบใหม่หนึ่งรอบ ไม่เกินครั้งเดียวต่อคำตอบและ 3 ครั้งต่อ session ถ้าบันทึกสถานะไม่ได้จะไม่ขอเลย ข้ามบรรทัดที่พูดถึงคำลงท้ายหรือการสะกด ตาราง quote ข้อความในเครื่องหมายคำพูด และ code คำลงท้ายที่ไม่ตรงกับที่ตั้งไว้ไม่อยู่ในด่านนี้ เพราะร่างที่เขียนแทนคนอื่นใช้คำลงท้ายอีกแบบได้ ลองกับคำตอบเก่าใน bench 126 ชิ้น ด่านทำงาน 11 ครั้ง ทุกครั้งเป็นจุดผิดจริง (ไม่มี plugin 8, คำสั่งหนึ่งบรรทัด 1, มี plugin 2) คำเตือนเชิงสไตล์ไม่เคยผ่านด่านนี้ เพราะถ้าจับผิด ผู้ใช้เสียคำตอบเพิ่มหนึ่งรอบ

## 9. thai-learn: เรียนจากที่ผู้ใช้แก้

ปิดไว้เป็นค่าเริ่มต้น (`learn on` ต้องตั้งในไฟล์ผู้ใช้เอง ไฟล์ของ repo เปิดแทนไม่ได้) เมื่อเปิด hook เก็บสำเนาไฟล์ไทยที่ Claude เขียนไว้ในเครื่อง แล้ว `learn scan` เทียบกับฉบับที่ผู้ใช้แก้ แยกการแก้เป็นศัพท์ (→ override ในคลังคำ), วลีที่ลบหรือแทน (→ กฎ lint ส่วนตัวระดับ `info` ใน `patterns.local.json`), คำลงท้ายและสรรพนาม (→ แสดงเป็นข้อสังเกต) ข้อเสนอต้องเจอใน ≥ 3 เอกสาร ใน ≥ 2 วัน และ Wilson lower bound ของอัตราที่ผู้ใช้แก้ ≥ 0.5 ผู้ใช้อนุมัติทีละข้อด้วย `learn apply` ปลั๊กอินไม่ใช้ข้อเสนอเอง สำเนาเก็บ 30 วัน ไม่มีอะไรออกนอกเครื่อง แนวคิดมาจากงานวิจัย [10](research/10-evaluation-learning-loops.md) (CIPHER, PROSE, ExpeL)

## 10. การประเมินผล

1. **Unit test + data validation** (`tests/`, `check-data`) รันใน CI ทุก PR
2. **Blind A/B** (`bench/`): โจทย์จริง 18 ข้อจาก 9 ประเภทงาน + โจทย์ศัพท์หนัก 12 ข้อ รันด้วย Claude Code จริง สลับลำดับ A/B ให้ judge ตัดสิน นับชนะเมื่อสองลำดับตรงกัน judge ที่ล้มเหลวแยกจากเสมอและ retry ได้ รายงาน sign test, Wilson CI, ความสม่ำเสมอของ judge และความยาวคำตอบ ทุก arm วัด lint density และศัพท์ตรงคลังคำด้วย script ตายตัวประกอบ
   - arm ควบคุม: `base` (ไม่มี plugin), `base-hint` (system prompt หนึ่งประโยค "เขียนไทยให้ธรรมชาติ" เพื่อแยกผลของ plugin ออกจากการแค่บอกให้ใส่ใจ), `plugin-noglossary` (คลังคำว่าง), `plugin-cards` / `plugin-nocards` / `plugin-randcards` (ดันการ์ด ไม่ดัน การ์ดสุ่ม)
   - ผล 0.2.0 (30 โจทย์): ชนะ Claude ปกติ 21–2 (เสมอ 7), ชนะ base-hint 16–8 (เสมอ 6, p = 0.15) ศัพท์ตรงคลังคำ 93% เทียบ 87–88% lint 0.69 ต่อ 1,000 ตัวอักษรไทย เทียบ 1.14–1.40
   - งานวิจัย [10](research/10-evaluation-learning-loops.md) คำนวณว่าถ้าจะพิสูจน์การปรับรอบเล็กที่อัตราชนะ 65% ต้องมีคู่ที่ตัดสินได้ราว 90 คู่ การปรับรอบเล็กจึงดูตัวชี้วัดต่อเนื่อง (lint, ศัพท์) เป็นหลัก
3. **`claude plugin eval`** (`evals/`): regex grader จับ AI-isms + `tool_used: Skill` ว่า skill ทำงานจริง
4. **คนไทยตัดสิน** คือมาตรฐานสูงสุด: LLM judge มีอคติชอบข้อความยาวและ format เยอะ และงานวิจัยพบว่า judge ภาษาไทยตรงกับคนน้อยกว่าภาษาอังกฤษชัดเจน `bench.py sheet --pair` สร้างใบให้คะแนนแบบ ESA ย่อ (ขีดช่วงที่ "คนไทยในทีมไม่เขียนแบบนี้" เล็กหรือใหญ่ แล้วเลือก 1/2/=) คนไทย 3–5 คน บ่ายเดียวพอสำหรับ calibrate judge รอบแรก

## 11. ใช้กับ AI ตัวอื่น

| แพลตฟอร์ม | วิธี | ได้อะไร |
|---|---|---|
| Claude Code | `/plugin marketplace add` + `/plugin install` | ครบทุกอย่าง (skill, script, hook, userConfig) |
| claude.ai / Cowork | เพิ่ม marketplace หรืออัปโหลด zip | skill + reference (`!` injection ไม่ทำงาน มีข้อความ fallback) |
| Codex, Cursor, Gemini CLI, Copilot | `npx skills add` | skill + script (ไม่มี hook) |
| ChatGPT, Cursor rules, Copilot instructions, AGENTS.md | ไฟล์ใน `exports/` | กฎย่อแบบไม่มี script |

`tools/build_exports.py` สร้างทุกไฟล์ใน `exports/` จาก source เดียว และ CI ตรวจว่าไม่ล้าสมัย

## 12. Roadmap

- **v0.1**: skill หลัก + reference ครบทุก genre, คลังคำ, slang, lint, config, hook, exports, bench รอบแรก
- **v0.2** (ตอนนี้): การ์ดความรู้ที่มี ID + ค้นได้, prompt hook บอกศัพท์, ด่านตรวจต้นฉบับ ฉบับแก้ และคำตอบสุดท้าย, `thai-learn`, bench ที่มี arm ควบคุมและสถิติ
- **v0.3**: คนไทย 3–5 คนตัดสินด้วยใบ ESA แล้ว calibrate judge, judge ตัวที่สอง (Haiku) และรันซ้ำ 3 รอบต่อโจทย์, ขุด AI-isms ด้วย log-odds เทียบคำตอบคนไทยใน WangchanThaiInstruct, calibrate lint กับ MEET-MR, คลังตัวอย่างต่อ genre ให้ถึง ~10 ชิ้นแล้วค่อยเลือกตัวอย่างตามสถานการณ์, ลองดันแค่บรรทัดเดียวที่ชี้ไปที่ skill แทนเนื้อหาการ์ด
- **v1.0**: ส่งเข้า community marketplace, ผล blind test จากคนไทย ≥ 3 คน, เอกสารภาษาอังกฤษครบ

## 13. ข้อจำกัดที่รู้อยู่แล้ว

- plugin เปลี่ยนแค่คำสั่งกับตัวอย่าง ไม่ได้เพิ่มความรู้ภาษาไทยให้โมเดล ผลจึงขึ้นกับรุ่นโมเดล
- กฎหลายข้อมาจากตำรา ครูภาษาไทย และความเห็นของผู้วิจัย (ติดป้ายไว้ใน research) ต้องยืนยันด้วยการประเมินจากคน
- lint ใช้ regex เพราะไม่อยากพึ่ง dependency ภาษาไทยไม่มีช่องว่างระหว่างคำ จึงมีโอกาสจับผิดบ้าง กฎที่เสี่ยงจึงเป็นระดับ `info`
- `!` injection ใช้ได้เฉพาะ Claude Code แพลตฟอร์มอื่นใช้ข้อความ fallback และให้ Claude รัน script เอง
- bench ยังเล็ก (30 โจทย์, judge ตัวเดียว รันรอบเดียว) ผลที่ห่างไม่มากอย่างการเทียบกับคำสั่งหนึ่งประโยคยังสรุปทางสถิติไม่ได้
- ด่านคำตอบสุดท้ายทำให้ Claude ตอบใหม่ทั้งชิ้นเมื่อเจอจุดผิด ใน session ปกติผู้ใช้จึงเห็นคำตอบสองครั้ง (ใน bench 0.2.0 เกิด 2 ครั้งจาก 60 คำตอบของ plugin)
- `thai-learn` ยังไม่เก็บสำเนาก่อน Claude แก้ไฟล์ซ้ำ ถ้า Claude แก้ไฟล์เดิมก่อนรัน `learn scan` สิ่งที่ผู้ใช้แก้ระหว่างนั้นจะหาย
