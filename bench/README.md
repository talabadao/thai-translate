# bench: วัดผล thai-native แบบ blind

โจทย์อยู่ใน [`tasks.json`](tasks.json) เป็นงานที่ dev ไทยใช้ AI เขียนจริง 18 ข้อ (Jira, ticket, สไลด์, อีเมล, code review, Slack, LINE, แปล release notes/README, MoM, postmortem, อธิบายให้คนนอกสายเทค, UX microcopy, ประกาศทางการ)

## รันเอง

ต้องมี Claude Code ที่ login แล้ว

```bash
python3 tools/bench.py run    --out bench/results/<วันที่> --jobs 4      # สร้างคำตอบ base vs plugin
python3 tools/bench.py judge  --out bench/results/<วันที่>               # LLM judge แบบ blind สลับลำดับ
python3 tools/bench.py report --out bench/results/<วันที่>               # สรุปเป็น report.md
python3 tools/bench.py sheet  --out bench/results/<วันที่>               # ใบให้คะแนนสำหรับคน
```

- `base` = `claude -p` ปกติในโฟลเดอร์ว่าง ไม่มี plugin
- `plugin` = คำสั่งเดียวกัน + `--plugin-dir` ของ repo นี้
- ทั้งสองแบบใช้ model, tools และ max turns เดียวกัน

## ให้คนไทยช่วยตัดสิน

ผลจาก LLM judge เป็นแค่สัญญาณเบื้องต้น เพราะ judge เป็น Claude เหมือนกัน และงานวิจัยพบว่า LLM judge ชอบข้อความยาวกับ format เยอะ ซึ่งตรงข้ามกับสิ่งที่เราพยายามแก้

ถ้าคุณเป็นคนไทยที่ทำงานสายเทค ช่วยได้แบบนี้:

1. เปิด `results/<วันที่>/blind-sheet.md` (รอบล่าสุดมีให้แล้ว รอบใหม่สร้างด้วย `python3 tools/bench.py sheet --out bench/results/<วันที่>`) อย่าเปิด `blind-key.json` ก่อนให้คะแนนเสร็จ
2. แต่ละข้อ เลือกคำตอบที่ "คนไทยในทีมเทคจะเขียนเอง" มากกว่า หรือใส่ `=` ถ้าพอ ๆ กัน
3. ส่งผลเป็น issue หรือ PR ใน `results/<วันที่>/human/<ชื่อเล่น>.md`

## ผลล่าสุด

ดู [`results/2026-10-23/`](results/2026-10-23/) (`2026-10-23-r1/` คือรอบแรกก่อนปรับ SKILL.md): `report.md` (สรุป), `outputs.json` (คำตอบทั้งหมด), `judgments.json` (คำตัดสินรายข้อพร้อมเหตุผล)
