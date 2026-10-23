# Changelog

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
