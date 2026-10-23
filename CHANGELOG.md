# Changelog

## ยังไม่ออกเวอร์ชัน

- การ์ดอ้างอิง `assets/cards.jsonl` สร้างจาก `references/` และ `patterns.json` ด้วย `tools/build_cards.py` (CI ตรวจความสด): core 9 · register 3 · pattern 70 · lint 1 ใบต่อกฎ · example 26
- prompt hook ส่งการ์ด core ของ genre ครั้งเดียวต่อ session, การ์ด register และการ์ด pattern ตามโครงอังกฤษในต้นฉบับที่จะแปล (`prompt_cards`, ค่าเริ่มต้น on)
- lint hook แนบ ❌/✅ ของกฎที่เจอไม่เกิน 3 กฎ
- คำสั่ง `card`, `search`, `examples`, `prep` · ศัพท์อังกฤษรูปผัน (plural, -ed, -ing) ตรงคลังคำ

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
