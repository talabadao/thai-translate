---
type: regex
pattern: '(ครับ|ค่ะ|นะคะ)(?![ก-๙])'
match: not_contains
target: last_message
---

Fails if the final answer contains AI-sounding or translated Thai patterns.
