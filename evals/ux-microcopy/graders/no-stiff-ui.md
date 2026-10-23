---
type: regex
pattern: 'ได้รับการชำระเงินของคุณ|ไม่สามารถ[^\n]{0,20}ได้ในขณะนี้|(?<!วัน)(?<!เวลา)ทำการ'
match: not_contains
target: last_message
---

Fails if the final answer contains AI-sounding or translated Thai patterns.
