# bench: วัดผล thai-native แบบ blind

โจทย์อยู่ใน [`tasks.json`](tasks.json) เป็นงานที่ dev ไทยใช้ AI เขียนจริง 18 ข้อ และ [`tasks-terms.json`](tasks-terms.json) งานที่มีศัพท์เทคนิคเยอะอีก 12 ข้อ (Jira, ticket, สไลด์, อีเมล, code review, Slack, LINE, แปล release notes/README, MoM, postmortem, อธิบายให้คนนอกสายเทค, UX microcopy, ประกาศทางการ) · [`tasks-general.json`](tasks-general.json) งานนอกทีมเทค 16 ข้อ (สรุปยอดขาย ทวงชำระ ฟีดแบ็กพนักงาน หนังสือเตือน บทคัดย่อ แปลทบทวนวรรณกรรม แจ้งผู้ปกครอง ขอจดหมายรับรอง โพสต์เพจ หน้าสินค้า Shopee แปลข่าวประชาสัมพันธ์ บทความคลินิก ไลน์ถึงแม่เรื่องทำบุญ แสดงความเสียใจ เรซูเม่ ปฏิเสธข้อเสนองาน) · [`tasks-long.json`](tasks-long.json) งานยาว 9 ข้อ

## รันเอง

ต้องมี Claude Code ที่ login แล้ว

```bash
python3 tools/bench.py run    --out bench/results/<วันที่> --arms base,base-hint,plugin --jobs 4
python3 tools/bench.py judge  --out bench/results/<วันที่> --pair plugin,base-hint      # blind สองลำดับ
python3 tools/bench.py terms-report --out bench/results/<วันที่>                      # ศัพท์ตรงคลังคำ lint ค่าใช้จ่าย + ผล judge ทุกคู่
python3 tools/bench.py sheet  --out bench/results/<วันที่> --pair plugin,base-hint     # ใบให้คะแนนสำหรับคน
```

ใส่ `--tasks bench/tasks-terms.json` เพื่อใช้โจทย์ศัพท์หนัก 12 ข้อ judge ค่าเริ่มต้นคือ Opus ใส่ `--judge-model haiku` เพื่อให้ judge ตัวที่สองตัดสินชุดเดิม (ผลเขียนแยกเป็น `judgments-A-vs-B@haiku.json`)

รันซ้ำหลายรอบ (สร้างคำตอบใหม่ลงโฟลเดอร์ `…-r2`, `…-r3`) แล้วรวมผลทุกรอบและทุก judge:

```bash
python3 tools/bench_stats.py --pair plugin,base-hint --judges opus,haiku \
    --runs bench/results/<วันที่>,bench/results/<วันที่>-r2,bench/results/<วันที่>-r3 --out bench/results/k3.md
```

ใช้ต่อเนื่องหลายรอบใน session เดียว (วัดค่าใช้จ่ายและเวลาจริง มีรอบภาษาอังกฤษปน):

```bash
python3 tools/bench_session.py run    --out bench/results/session-<วันที่> --arms base,base-hint,plugin --reps 3
python3 tools/bench_session.py report --out bench/results/session-<วันที่>
```

ตัวชี้วัดเชิงกลไก (คำแปลรั่ว, หมายเหตุท้ายร่าง, placeholder, hook note, lint) และงานยาว:

```bash
python3 tools/bench_checks.py --arms plugin-krap,base-hint --runs bench/results/<วันที่>,bench/results/terms-<วันที่> --out bench/results/checks.md
python3 tools/bench.py --tasks bench/tasks-long.json run --arms plugin-krap,base-hint --out bench/results/long-<วันที่>
python3 tools/bench_long.py --runs bench/results/long-<วันที่> --arms plugin-krap,base-hint --short bench/results/<วันที่> --out bench/results/long-<วันที่>/drift.md
```

`bench/tasks-long.json` มี 9 โจทย์ที่ให้ต้นฉบับยาวหรือขอเอกสารยาว (คำตอบราว 2,500 ตัวอักษรไทย) `bench_long.py` ตัดคำตอบเป็นต้น กลาง ท้าย แล้ววัดแต่ละช่วงแบบเดียวกัน เพื่อดูว่าภาษาเพี้ยนช่วงท้ายไหม

| arm | คืออะไร |
|---|---|
| `base` | `claude -p` ปกติในโฟลเดอร์ว่าง ไม่มี plugin |
| `base-hint` | `base` + system prompt หนึ่งประโยคให้เขียนไทยธรรมชาติแบบทีมเทค แยกผลของ plugin ออกจากการแค่บอกให้ใส่ใจภาษาไทย |
| `plugin` | คำสั่งเดียวกัน + `--plugin-dir` ของ repo นี้ ค่าเริ่มต้นทุกอย่าง |
| `plugin-krap` | plugin ที่ผู้ใช้ตอบ "ครับ" ตอนติดตั้งแล้ว (การใช้งานจริงส่วนใหญ่เป็นแบบนี้) |
| `plugin-noglossary` | plugin ที่ชี้ไปที่คลังคำว่าง |
| `plugin-cards` / `plugin-nocards` / `plugin-randcards` | ดันการ์ดเข้าทุกข้อความ / ไม่ดัน / ดันการ์ดสุ่มงบเท่ากัน |

ทุก arm ใช้ model, tools และ max turns เดียวกัน judge ที่ล้มเหลวจะ retry และไม่นับเป็นเสมอ arm ที่มี plugin ตั้ง `THAI_NATIVE_SETUP_PROMPT=off` ไว้ เพราะ `claude -p` ไม่มีคนตอบคำถามค่าตั้ง ถ้าทำ eval หรือ CI ของตัวเองที่โหลด plugin ให้ตั้งค่าเดียวกัน (หรือตั้งค่าทั้ง 4 ข้อไว้ก่อน)

**เครื่องมือของ bench:** `claude -p` ที่ bench เรียกใช้ได้เฉพาะเครื่องมือไฟล์และ shell ของ Claude Code (`--tools`, `--strict-mcp-config`, `--no-chrome`) ถ้าไม่จำกัด เวลารันใน cloud session มันจะได้เครื่องมือของ session แม่ไปด้วย (ส่งไฟล์เข้าแชต, อ่าน Project) ผลรุ่นก่อน 0.2.2 รันแบบไม่จำกัด คำตอบราว 16 ข้อจึงได้อ่านเอกสารสถานะโปรเจกต์ไปด้วย มีทั้งสองฝั่ง ข้อที่กระทบผล 0.2.2 สร้างใหม่แล้ว

**เอกสารที่เขียนลงไฟล์:** ถ้า Claude เขียนเอกสารลงไฟล์แล้วตอบในแชตแค่สรุป คำตอบที่ judge ตัดสินคือเนื้อหาไฟล์ (รวมที่แก้ทีหลัง) ตามด้วยข้อความสุดท้าย

**lint นับร่างใน code block:** ร่างที่อยู่ใน ```text นับใน lint ด้วย

## judge จากค่ายอื่นผ่าน GitHub Copilot

judge ใน bench เป็น Claude ทั้งหมด และ plugin ก็ถูกปรับตามความเห็นของ Claude ผลชนะจึงอาจเป็นรสนิยมของ Claude เอง `tools/bench_copilot.py` ให้ model ค่ายอื่นใน Copilot Chat (VS Code) ตัดสินคำตอบชุดเดียวกันด้วยเกณฑ์เดียวกันแบบ blind

```bash
python3 tools/bench_copilot.py export --out ../thai-native-judge   # โฟลเดอร์นอก repo
# เปิด ../thai-native-judge ใน VS Code → Copilot Chat โหมด Agent → เลือก model
# แชตที่ 1: /thai-judge packet=g1,g2,t1,t2,t3,t4 model=gpt-6 · New Chat · แชตที่ 2: packet=g3,g4,t5,t6,t7,t8
python3 tools/bench_copilot.py import --from ../thai-native-judge
python3 tools/bench_copilot.py report                              # → results/copilot-judge/README.md
```

**ทางลัดผ่าน terminal (Copilot CLI):** ไม่ต้องเปิดแชตเอง `cli` เรียก `copilot -p` หนึ่งครั้งต่อ model × ชุด ใน session ใหม่และโฟลเดอร์ว่างทุกครั้ง สองลำดับจึงเป็นอิสระต่อกันเสมอ ชุดที่มีผลแล้วจะข้าม

```bash
npm install -g @github/copilot        # หรือ brew install --cask copilot-cli แล้วรัน copilot หนึ่งครั้งเพื่อ /login
python3 tools/bench_copilot.py cli --from ../thai-native-judge --models gpt-6-astra=astra,gemini-4-argon
```

ชื่อ model ของ CLI ดูได้จาก `/model` ใน `copilot` ส่วนหลัง `=` คือชื่อโฟลเดอร์ผล (ใช้เมื่ออยากรวมกับผลเดิมที่ตั้งชื่อไว้แล้ว)

- **blind:** ชุดคำถามอยู่นอก repo agent จึงเปิด `outputs.json` หรือ key ไม่ได้ ในไฟล์ไม่มีชื่อ arm
- **สองลำดับ:** แต่ละโจทย์ถูกตัดสินสองครั้ง สลับ A/B และสองครั้งนั้นอยู่คนละชุด judge จึงไม่เห็นคู่เดิมซ้ำในแชตเดียว นับชนะเมื่อสองลำดับตรงกัน เหมือน `bench.py judge`
- **ขนาด:** 12 ชุด ชุดละไม่เกิน 8 ข้อ (นอกสายเทค g1–g4, ทีมเทค t1–t8) หนึ่งชุดใช้หนึ่ง request ของ Copilot `plan --models a,b` สร้าง checklist คำสั่งของทุก model
- **สองลำดับคนละแชต:** ชุดในลำดับเดียวกันไม่มีโจทย์ซ้ำ จึงทำต่อกันในแชตเดียวได้ แต่ลำดับแรก (g1 g2 t1–t4) กับลำดับสอง (g3 g4 t5–t8) ต้องคนละแชต ไม่อย่างนั้น judge จะเห็นโจทย์เดียวกันทั้งสองแบบแล้วลอกคำตัดสินเดิม `import` เตือนเมื่อเหตุผลลำดับสองลอกลำดับแรกเกิน 10% และ `report` แยกผลครั้งแรกให้
- **เปิดเฉพาะโฟลเดอร์ชุดคำถามใน VS Code:** agent ที่เข้าถึงโฟลเดอร์แม่หรือ repo จะเห็นผลเก่าหรือคำตอบดิบ
- **ผล:** เขียนเป็น `judgments-…@copilot-<model>.json` ข้างผลของ Claude judge แล้ว `report` เรียก `bench_stats.py` วางทุก judge เทียบกันพร้อม Cohen's kappa

**รอบ:** `--round` เลือกชุดคำตอบ (`v4` ค่าเริ่มต้น = 0.3.0, `v5` และ `v6` = หลังแก้แต่ละรอบ) แต่ละรอบมี key และรายงานของตัวเองใน `results/copilot-judge/<รอบ>/` รอบ v5 และ v6 มีกลุ่ม held-out (`h1`–`h4`, `n1`–`n4`) และรายงานเทียบเสียงข้างมากรายโจทย์กับรอบก่อน

```bash
python3 tools/bench_copilot.py --round v6 export --out ../thai-native-judge-v6
python3 tools/bench_copilot.py --round v6 cli --from ../thai-native-judge-v6 --packets h1,h2,h3,h4,n1,n2,n3,n4 --models gpt-6-astra=astra
python3 tools/bench_copilot.py --round v6 import --from ../thai-native-judge-v6
python3 tools/bench_copilot.py --round v6 report
```

## held-out และการเทียบรอบ

โจทย์ที่ใช้ตัดสินใจว่าจะแก้อะไรจะผูกกับการตัดสินใจนั้นไปแล้ว ก่อนแก้แต่ละรอบจึงเขียนโจทย์ held-out ไว้ (`tasks-heldout.json`, `tasks-heldout2.json` ชุดละ 12 ข้อ) ไม่อ่านคำตอบรายข้อระหว่างปรับ และเลิกใช้ชุดที่ถูกเปิดอ่านแล้ว

```bash
python3 tools/bench.py run   --tasks bench/tasks-heldout2.json --out bench/results/<โฟลเดอร์> --arms base-hint,plugin-krap
python3 tools/bench_rounds.py --rounds v4,v5,v6 --judges opus,haiku,fable --out bench/results/rounds-v4-v6.md
```

`bench_rounds.py` วางผลของแต่ละ judge และเสียงข้างมากทุกรอบ เทียบรายโจทย์ด้วย judge ชุดเดียวกัน (sign test) และนับบรรทัดนำกับหมายเหตุท้ายร่าง ทุกรอบใช้คำตอบ `base-hint` ชุดเดิมจาก v4 แต่คำตอบ plugin สุ่มใหม่ทุกรอบ ผลรายโจทย์จึงพลิกเองได้

## ให้คนไทยช่วยตัดสิน

ผลจาก LLM judge เป็นแค่สัญญาณเบื้องต้น เพราะ judge เป็น Claude เหมือนกัน และงานวิจัยพบว่า LLM judge ชอบข้อความยาวกับ format เยอะ ซึ่งตรงข้ามกับสิ่งที่เราพยายามแก้

ถ้าคุณเป็นคนไทยที่เขียนงานแบบนี้เป็นประจำ ช่วยได้แบบนี้:

1. เปิดใบให้คะแนนของ 0.3.0 อย่าเปิด `blind-key.json` ก่อนให้คะแนนเสร็จ
   - งานทีมเทค: `results/2026-10-24-v4/blind-sheet.md` (18 ข้อ) และ `results/terms-2026-10-24-v4/blind-sheet.md` (12 ข้อ ศัพท์หนัก)
   - งานนอกสายเทค: `results/general-2026-10-24/blind-sheet.md` (16 ข้อ ออฟฟิศ วิชาการ คอนเทนต์ ชีวิตประจำวัน)
2. แต่ละคำตอบ คัดลอกช่วงที่ "คนไทยที่เขียนงานแบบนี้เป็นประจำจะไม่เขียนแบบนี้" แล้ววงเล็บว่าเล็กหรือใหญ่ จากนั้นเลือกคำตอบที่คุณจะเขียนเองหรือส่งต่อได้เลยมากกว่า หรือใส่ `=` ถ้าพอ ๆ กัน ใช้เวลาราว 4 นาทีต่อข้อ
3. ส่งผลเป็น issue หรือ PR ใน `results/<วันที่>/human/<ชื่อเล่น>.md`

## ผลล่าสุด

- [`results/rounds-v4-v6.md`](results/rounds-v4-v6.md): หลังแก้ตามเหตุผลที่ judge ค่ายอื่นให้แพ้ (v5: `*-2026-10-26-v5`, `heldout-2026-10-26`) และแก้บรรทัดก่อนร่าง (v6: `*-2026-10-26-v6`, `heldout2-2026-10-26`) ตัดสินโดย Opus, Fable, Haiku · judge ค่ายอื่น 9 ตัวตัดสิน held-out ของ v6 ใน [`results/copilot-judge/v6/`](results/copilot-judge/v6/README.md) (key ของ v5 อยู่ใน `results/copilot-judge/v5/` ยังไม่ได้ตัดสิน)
- [`results/copilot-judge/`](results/copilot-judge/README.md): judge ค่ายอื่น 9 ตัวผ่าน GitHub Copilot ตัดสินคำตอบชุด 0.3.0 (`general-2026-10-24`, `2026-10-24-v4`, `terms-2026-10-24-v4`) พร้อมตรวจว่าสองลำดับเป็นอิสระจริงและอัตราที่เลือกคำตอบที่สั้นกว่า
- [`results/general-2026-10-24/`](results/general-2026-10-24/README.md): 0.3.0 งานนอกสายเทค 16 โจทย์ (`-fix`, `-fix2`, `-fix3` คือรอบรันซ้ำหลังแก้คำลงท้ายที่ตั้งไม่ตรงกับคนพิมพ์) และงานเทคหลังขยายขอบเขต (`2026-10-24-v4`, `terms-2026-10-24-v4`)
- [`results/v3-verification-2026-10-23.md`](results/v3-verification-2026-10-23.md): 0.2.2 ตามเกณฑ์ของ Fable (`2026-10-23-v3/`, `terms-2026-10-23-v3/`, `session-2026-10-23-v3/` · คำตอบ base-hint ใช้ชุดเดิมจาก `-v2-r3`)
- [`results/long-2026-10-23/`](results/long-2026-10-23/README.md): งานยาว 9 โจทย์ × 2 รอบ (`-r2`) และรอบวัดซ้ำหลังแก้ hook (`-fix`, `-fix-r2`)
- [`results/k3-plugin-vs-base-hint.md`](results/k3-plugin-vs-base-hint.md): ค่าเริ่มต้นเทียบคำสั่งหนึ่งประโยค 30 โจทย์ × 3 รอบ × judge 3 รุ่น พร้อมรายโจทย์
- [`results/session-2026-10-23/`](results/session-2026-10-23/): ใช้ต่อเนื่อง 3 สถานการณ์ × 3 รอบ (`session-2026-10-23-scopeline/` คือการทดลองเพิ่มบรรทัดจำกัดขอบเขตใน SKILL.md ที่ไม่ช่วย)
- [`results/2026-10-23-v2/`](results/2026-10-23-v2/) และ [`results/terms-2026-10-23-v2/`](results/terms-2026-10-23-v2/) คือรอบที่ 1 ของ 0.2.0 (`-r2`, `-r3` คือรอบที่ 2–3) ในโฟลเดอร์รอบ 1 arm `plugin` คือรุ่นที่ดันการ์ด ส่วน `plugin-nocards` คือค่าเริ่มต้นที่ออกจริง ไฟล์ `@sonnet` คือผลที่ Sonnet 5.5 ตัดสิน ไฟล์ไม่มีป้ายคือ Opus ใบให้คะแนนแบบ blind (`blind-sheet.md`) ของรุ่นนั้นเทียบค่าเริ่มต้นกับ `base-hint`
- [`results/2026-10-23/`](results/2026-10-23/) คือ 0.1.0 หลัง judge ใหม่ (ชนะ 14 แพ้ 0 เสมอ 4) และ arm `base-hint` · `2026-10-23-r1/` คือรอบแรกก่อนปรับ SKILL.md · `terms-2026-10-23/` คือ bench ศัพท์รอบแรก
- แต่ละโฟลเดอร์มี `outputs.json` (คำตอบทั้งหมด) และ `judgments*.json` (คำตัดสินรายข้อพร้อมเหตุผล)
