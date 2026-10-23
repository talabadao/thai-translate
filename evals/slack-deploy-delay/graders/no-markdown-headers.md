---
type: regex
pattern: '^#{1,6} |\*\*[^*]+:\*\*'
flags: m
match: not_contains
target: last_message
---

Fails if the final answer has markdown headers or bold labels.
