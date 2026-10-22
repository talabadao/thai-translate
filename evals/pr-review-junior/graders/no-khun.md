---
type: regex
pattern: '(?<![ก-๙])คุณ(?!ภาพ|สมบัติ|ค่า|ประโยชน์)'
match: not_contains
target: last_message
---

Fails if the final answer contains AI-sounding or translated Thai patterns.
