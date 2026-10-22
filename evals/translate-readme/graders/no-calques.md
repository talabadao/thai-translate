---
type: regex
pattern: 'ตรวจสอบให้แน่ใจ|ถูก[^\n]{1,25}โดย|ขอแนะนำว่า|ขอแนะนำให้คุณ|ซึ่งจะ'
match: not_contains
target: last_message
---

Fails if the final answer contains AI-sounding or translated Thai patterns.
