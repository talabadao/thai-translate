# thai-native: เอกสารออกแบบ

> สถานะ: v0.1 (ต.ค. 2569) · ผลวิจัยประกอบอยู่ใน [`docs/research/`](research/)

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
│   │   │   └── presets.json       # register + genre defaults
│   │   └── scripts/thai_native.py # context / terms / lint / config / hook / check-data
│   ├── thai-polish/               # /thai-native:thai-polish  (ผู้ใช้เรียก)
│   ├── thai-translate/            # /thai-native:thai-translate
│   ├── thai-config/               # /thai-native:thai-config
│   └── thai-term/                 # /thai-native:thai-term
├── hooks/hooks.json               # PostToolUse lint ไฟล์ .md/.txt (เปิด), PreToolUse ก่อนโพสต์ผ่าน MCP (ปิดไว้ก่อน)
├── evals/                         # เคสของ `claude plugin eval`
├── bench/                         # blind A/B: โจทย์, ผล, สคริปต์
├── exports/                       # AGENTS.md, Cursor, Copilot, ChatGPT (build จาก source เดียว)
├── tools/                         # check_skills, build_exports, package_skills, bench, set_owner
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
| hook หลังเขียนไฟล์ | เฉพาะเมื่อเจอปัญหา | ≤ 300 token |

`tools/check_skills.py` ประเมิน token ของทุกไฟล์และ fail CI ถ้า SKILL.md เกินงบ

**วัดจริงใน bench (18 โจทย์ single-shot, Claude Code + Sonnet 5.5):** token รวมต่อโจทย์ (รวม system prompt ที่ cache) จาก 43,685 เป็น 107,895 และค่าใช้จ่ายจาก $0.055 เป็น $0.087 ส่วนต่างเกือบทั้งหมดมาจาก API round trip ที่เพิ่ม (เรียก Skill 1 รอบ + อ่านไฟล์ genre 0–1 รอบ) ซึ่งส่ง context เดิมราว 43k token ซ้ำแบบ cache ส่วนเนื้อหาของ skill เองเพิ่มแค่ ~3k token รอบแรก (round 1 ที่ให้อ่านไฟล์ genre ทุกครั้งใช้ 121,650 token รอบ 2 ใส่หลักสั้น ๆ ของแต่ละ genre ไว้ในตารางของ SKILL.md แล้วอ่านไฟล์เฉพาะงานเอกสาร จึงลดลง 11%)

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

## 7. การประเมินผล

1. **Unit test + data validation** (`tests/`, `check-data`) รันใน CI ทุก PR
2. **Blind A/B** (`bench/`): โจทย์จริง 18 ข้อจาก 9 ประเภทงาน รันด้วย Claude Code จริงแบบมีและไม่มี plugin สลับลำดับ A/B ให้ judge ตัดสิน และวัด lint density กับจำนวน token ประกอบ ผลเก็บใน `bench/results/`
3. **`claude plugin eval`** (`evals/`): regex grader จับ AI-isms + `tool_used: Skill` ว่า skill ทำงานจริง
4. **คนไทยตัดสิน** คือมาตรฐานสูงสุด: LLM judge มีอคติชอบข้อความยาวและ format เยอะ จึงใช้แค่ประกอบ README ชวนให้คนในชุมชนช่วยตัดสินผ่าน issue

## 8. ใช้กับ AI ตัวอื่น

| แพลตฟอร์ม | วิธี | ได้อะไร |
|---|---|---|
| Claude Code | `/plugin marketplace add` + `/plugin install` | ครบทุกอย่าง (skill, script, hook, userConfig) |
| claude.ai / Cowork | เพิ่ม marketplace หรืออัปโหลด zip | skill + reference (`!` injection ไม่ทำงาน มีข้อความ fallback) |
| Codex, Cursor, Gemini CLI, Copilot | `npx skills add` | skill + script (ไม่มี hook) |
| ChatGPT, Cursor rules, Copilot instructions, AGENTS.md | ไฟล์ใน `exports/` | กฎย่อแบบไม่มี script |

`tools/build_exports.py` สร้างทุกไฟล์ใน `exports/` จาก source เดียว และ CI ตรวจว่าไม่ล้าสมัย

## 9. Roadmap

- **v0.1** (ตอนนี้): skill หลัก + reference ครบทุก genre, คลังคำ, slang, lint, config, hook, exports, bench รอบแรก
- **v0.2**: `thai-learn` เรียนจาก diff ระหว่างร่างของ AI กับฉบับที่ผู้ใช้แก้ แล้วเสนอเข้า overlay และขยาย bench เป็น 50 โจทย์ + ให้คนไทยตัดสิน
- **v0.3**: ขุด AI-isms เชิงสถิติจาก output จริงเทียบคอร์ปัสคนเขียน และ GitHub Action เสนอคำใหม่รายเดือน (คนรีวิวก่อน merge)
- **v1.0**: ส่งเข้า community marketplace, ผล blind test จากคนไทย ≥ 3 คน, เอกสารภาษาอังกฤษครบ

## 10. ข้อจำกัดที่รู้อยู่แล้ว

- plugin เปลี่ยนแค่คำสั่งกับตัวอย่าง ไม่ได้เพิ่มความรู้ภาษาไทยให้โมเดล ผลจึงขึ้นกับรุ่นโมเดล
- กฎหลายข้อมาจากตำรา ครูภาษาไทย และความเห็นของผู้วิจัย (ติดป้ายไว้ใน research) ต้องยืนยันด้วยการประเมินจากคน
- lint ใช้ regex เพราะไม่อยากพึ่ง dependency ภาษาไทยไม่มีช่องว่างระหว่างคำ จึงมีโอกาสจับผิดบ้าง กฎที่เสี่ยงจึงเป็นระดับ `info`
- `!` injection ใช้ได้เฉพาะ Claude Code แพลตฟอร์มอื่นใช้ข้อความ fallback และให้ Claude รัน script เอง
