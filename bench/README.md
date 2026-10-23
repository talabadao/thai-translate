# bench: วัดผล thai-native แบบ blind

โจทย์อยู่ใน [`tasks.json`](tasks.json) เป็นงานที่ dev ไทยใช้ AI เขียนจริง 18 ข้อ และ [`tasks-terms.json`](tasks-terms.json) งานที่มีศัพท์เทคนิคเยอะอีก 12 ข้อ (Jira, ticket, สไลด์, อีเมล, code review, Slack, LINE, แปล release notes/README, MoM, postmortem, อธิบายให้คนนอกสายเทค, UX microcopy, ประกาศทางการ)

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

| arm | คืออะไร |
|---|---|
| `base` | `claude -p` ปกติในโฟลเดอร์ว่าง ไม่มี plugin |
| `base-hint` | `base` + system prompt หนึ่งประโยคให้เขียนไทยธรรมชาติแบบทีมเทค แยกผลของ plugin ออกจากการแค่บอกให้ใส่ใจภาษาไทย |
| `plugin` | คำสั่งเดียวกัน + `--plugin-dir` ของ repo นี้ ค่าเริ่มต้นทุกอย่าง |
| `plugin-krap` | plugin ที่ผู้ใช้ตอบ "ครับ" ตอนติดตั้งแล้ว (การใช้งานจริงส่วนใหญ่เป็นแบบนี้) |
| `plugin-noglossary` | plugin ที่ชี้ไปที่คลังคำว่าง |
| `plugin-cards` / `plugin-nocards` / `plugin-randcards` | ดันการ์ดเข้าทุกข้อความ / ไม่ดัน / ดันการ์ดสุ่มงบเท่ากัน |

ทุก arm ใช้ model, tools และ max turns เดียวกัน judge ที่ล้มเหลวจะ retry และไม่นับเป็นเสมอ

## ให้คนไทยช่วยตัดสิน

ผลจาก LLM judge เป็นแค่สัญญาณเบื้องต้น เพราะ judge เป็น Claude เหมือนกัน และงานวิจัยพบว่า LLM judge ชอบข้อความยาวกับ format เยอะ ซึ่งตรงข้ามกับสิ่งที่เราพยายามแก้

ถ้าคุณเป็นคนไทยที่ทำงานสายเทค ช่วยได้แบบนี้:

1. เปิด `results/2026-10-23-v2/blind-sheet.md` (18 ข้อ) หรือ `results/terms-2026-10-23-v2/blind-sheet.md` (12 ข้อ) อย่าเปิด `blind-key.json` ก่อนให้คะแนนเสร็จ
2. แต่ละคำตอบ คัดลอกช่วงที่ "คนไทยในทีมเทคจะไม่เขียนแบบนี้" แล้ววงเล็บว่าเล็กหรือใหญ่ จากนั้นเลือกคำตอบที่คนไทยในทีมจะเขียนเองมากกว่า หรือใส่ `=` ถ้าพอ ๆ กัน ใช้เวลาราว 4 นาทีต่อข้อ
3. ส่งผลเป็น issue หรือ PR ใน `results/<วันที่>/human/<ชื่อเล่น>.md`

## ผลล่าสุด

- [`results/k3-plugin-vs-base-hint.md`](results/k3-plugin-vs-base-hint.md): ค่าเริ่มต้นเทียบคำสั่งหนึ่งประโยค 30 โจทย์ × 3 รอบ × judge 3 รุ่น พร้อมรายโจทย์
- [`results/session-2026-10-23/`](results/session-2026-10-23/): ใช้ต่อเนื่อง 3 สถานการณ์ × 3 รอบ (`session-2026-10-23-scopeline/` คือการทดลองเพิ่มบรรทัดจำกัดขอบเขตใน SKILL.md ที่ไม่ช่วย)
- [`results/2026-10-23-v2/`](results/2026-10-23-v2/) และ [`results/terms-2026-10-23-v2/`](results/terms-2026-10-23-v2/) คือรอบที่ 1 ของ 0.2.0 (`-r2`, `-r3` คือรอบที่ 2–3) ในโฟลเดอร์รอบ 1 arm `plugin` คือรุ่นที่ดันการ์ด ส่วน `plugin-nocards` คือค่าเริ่มต้นที่ออกจริง ไฟล์ `@sonnet` คือผลที่ Sonnet 5.5 ตัดสิน ไฟล์ไม่มีป้ายคือ Opus ใบให้คะแนนแบบ blind (`blind-sheet.md`) เทียบค่าเริ่มต้นกับ `base-hint`
- [`results/2026-10-23/`](results/2026-10-23/) คือ 0.1.0 หลัง judge ใหม่ (ชนะ 14 แพ้ 0 เสมอ 4) และ arm `base-hint` · `2026-10-23-r1/` คือรอบแรกก่อนปรับ SKILL.md · `terms-2026-10-23/` คือ bench ศัพท์รอบแรก
- แต่ละโฟลเดอร์มี `outputs.json` (คำตอบทั้งหมด) และ `judgments*.json` (คำตัดสินรายข้อพร้อมเหตุผล)
