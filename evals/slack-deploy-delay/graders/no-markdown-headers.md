---
type: regex
pattern: '(?m)^#{1,6} |\*\*[^*]+:\*\*'
match: not_contains
target: last_message
---

Fails if the final answer contains AI-sounding or translated Thai patterns.
