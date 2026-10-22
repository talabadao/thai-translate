---
description: thai-native — jira-status
tags: [jira, team]
runs: 1
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill, "Bash(python3:*)"]
---

ช่วยเขียน comment ลง Jira ticket MOB-412 ให้หน่อย บอกว่าแก้ crash ตอนเปิดกล้องบน Android 14 แล้ว สาเหตุคือไม่ได้ขอ camera permission แบบ runtime ก่อนเรียก CameraX ตอนนี้ deploy ขึ้น staging แล้ว รอ QA test ต่อ
