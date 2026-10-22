---
type: regex
pattern: 'ยกระดับ|ขับเคลื่อน|ตอบโจทย์|อย่างมีประสิทธิภาพ|ไร้รอยต่อ'
match: not_contains
target: last_message
---

Fails if the final answer contains AI-sounding or translated Thai patterns.
