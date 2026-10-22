---
description: thai-native — pr-review-junior
tags: [code-review, team]
runs: 1
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill, "Bash(python3:*)"]
---

ช่วยเขียน review comment ภาษาไทยให้น้องในทีม (junior) สำหรับ PR นี้ 3 จุด: 1) ตัวแปรชื่อ data2 ไม่สื่อความหมาย 2) ไม่ได้เช็ก null ก่อนเรียก user.profile 3) ยังไม่มี unit test ของ case ที่ API error อยากให้น้ำเสียงเป็นกันเองแต่ชัดเจน
