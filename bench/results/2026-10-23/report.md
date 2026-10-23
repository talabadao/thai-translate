# ผล bench: thai-native เทียบกับ Claude ปกติ

- โจทย์: 18 ข้อ จาก `bench/tasks.json` · model: `claude-sonnet-5-5`
- วิธี: `claude -p` ในโฟลเดอร์ว่าง แบบไม่มี plugin (base) และมี `--plugin-dir` (plugin)
- judge: `claude -p` แบบ blind ตัดสินสองรอบสลับตำแหน่ง A/B นับชนะเมื่อสองรอบตรงกันเท่านั้น

## สรุป

| ตัวชี้วัด | base | plugin |
|---|---|---|
| judge เลือก (overall, สองลำดับตรงกัน) | 0 | 10 (เสมอ 8) |
| lint error+warn ต่อ 1,000 ตัวอักษรไทย | 0.8 | 0.8 |
| token รวมเฉลี่ยต่อโจทย์ (รวม system prompt/cache) | 43,685 | 107,895 |
| output token เฉลี่ย | 892 | 902 |
| ค่าใช้จ่ายรวม (USD, ตามที่ CLI รายงาน) | 0.99 | 1.57 |
| skill `thai-writing` ทำงานเอง | – | 18/18 |

### แยกตามเกณฑ์ (จำนวนโจทย์ที่ชนะ)

| เกณฑ์ | base | plugin | เสมอ |
|---|---|---|---|
| เป็นธรรมชาติ | 0 | 11 | 7 |
| ระดับภาษา | 2 | 3 | 13 |
| ศัพท์เทคนิค | 2 | 1 | 15 |
| ทำตามโจทย์ | 0 | 6 | 12 |

## รายโจทย์

| โจทย์ | lint base | lint plugin | judge |
|---|---|---|---|
| jira-status | 1 | 1 | plugin |
| jira-blocked | 1 | 0 | plugin |
| jira-bug-ticket | 0 | 0 | plugin |
| slides-sprint-review | 0 | 2 | plugin |
| slides-proposal | 0 | 1 | plugin |
| email-client-delay | 0 | 0 | plugin |
| email-exec-incident | 0 | 0 | plugin |
| pr-review-junior | 0 | 0 | tie |
| slack-ask-senior | 0 | 0 | tie |
| slack-decline-pm | 1 | 0 | plugin |
| line-team-dinner | 0 | 0 | plugin |
| translate-release-notes | 1 | 0 | plugin |
| translate-readme | 0 | 0 | tie |
| meeting-notes | 0 | 0 | tie |
| postmortem | 1 | 3 | tie |
| explain-flaky | 2 | 0 | tie |
| ux-microcopy | 0 | 0 | tie |
| announce-maintenance | 3 | 0 | tie |

> judge เป็น Claude เหมือนกัน มีอคติชอบงานตัวเองและข้อความยาวได้ ใช้ผลนี้เป็นสัญญาณเบื้องต้น
> มาตรฐานจริงคือคนไทยตัดสินแบบ blind ดู `bench/README.md`
