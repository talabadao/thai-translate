---
type: regex
pattern: '^#{1,6} |\*\*[^*]+:\*\*'
flags: m
match: not_contains
target: last_message
---

Fails if the final answer contains AI-sounding or translated Thai patterns.
