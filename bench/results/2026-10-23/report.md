# ผล bench: thai-native เทียบกับ Claude ปกติ

- โจทย์: 18 ข้อ จาก `bench/tasks.json` · model: `claude-sonnet-5-5`
- วิธี: `claude -p` ในโฟลเดอร์ว่าง แบบไม่มี plugin (base) และมี `--plugin-dir` (plugin)
- judge: `claude -p` แบบ blind ตัดสินสองรอบสลับตำแหน่ง A/B นับชนะเมื่อสองรอบตรงกันเท่านั้น

## สรุป

| ตัวชี้วัด | base | plugin |
|---|---|---|
| judge เลือก (overall, สองลำดับตรงกัน) | 2 | 11 (เสมอ 5) |
| lint error+warn ต่อ 1,000 ตัวอักษรไทย | 0.8 | 0.8 |
| token รวมเฉลี่ยต่อโจทย์ (รวม system prompt/cache) | 43,685 | 121,650 |
| output token เฉลี่ย | 892 | 1007 |
| ค่าใช้จ่ายรวม (USD, ตามที่ CLI รายงาน) | 0.99 | 1.68 |
| skill `thai-writing` ทำงานเอง | – | 18/18 |

### แยกตามเกณฑ์ (จำนวนโจทย์ที่ชนะ)

| เกณฑ์ | base | plugin | เสมอ |
|---|---|---|---|
| เป็นธรรมชาติ | 0 | 14 | 4 |
| ระดับภาษา | 6 | 6 | 6 |
| ศัพท์เทคนิค | 1 | 3 | 14 |
| ทำตามโจทย์ | 2 | 8 | 8 |

## รายโจทย์

| โจทย์ | lint base | lint plugin | judge |
|---|---|---|---|
| jira-status | 1 | 0 | plugin |
| jira-blocked | 1 | 0 | plugin |
| jira-bug-ticket | 0 | 0 | tie |
| slides-sprint-review | 0 | 4 | plugin |
| slides-proposal | 0 | 2 | base |
| email-client-delay | 0 | 0 | tie |
| email-exec-incident | 0 | 0 | plugin |
| pr-review-junior | 0 | 0 | plugin |
| slack-ask-senior | 0 | 0 | base |
| slack-decline-pm | 1 | 0 | plugin |
| line-team-dinner | 0 | 0 | plugin |
| translate-release-notes | 1 | 0 | plugin |
| translate-readme | 0 | 0 | plugin |
| meeting-notes | 0 | 0 | plugin |
| postmortem | 1 | 2 | tie |
| explain-flaky | 2 | 0 | tie |
| ux-microcopy | 0 | 0 | plugin |
| announce-maintenance | 3 | 0 | tie |

> judge เป็น Claude เหมือนกัน มีอคติชอบงานตัวเองและข้อความยาวได้ ใช้ผลนี้เป็นสัญญาณเบื้องต้น
> มาตรฐานจริงคือคนไทยตัดสินแบบ blind ดู `bench/README.md`
