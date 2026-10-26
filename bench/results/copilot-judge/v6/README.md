# judge จากค่ายอื่น (GitHub Copilot) รอบ v6

judge ทุกตัวอ่านคำตอบชุดเดียวกัน (plugin-krap เทียบ base-hint) ด้วยเกณฑ์เดียวกับ `bench.py judge` ตัวที่ขึ้นต้นด้วย `copilot-` ตัดสินผ่าน GitHub Copilot (`tools/bench_copilot.py`) ชุดละไม่เกิน 8 ข้อ ทุกโจทย์ถูกตัดสินสองครั้งโดยสลับตำแหน่ง A/B

held-out ชุด 2 (`bench/tasks-heldout2.json`) เขียนหลังเห็นผล v5 และก่อนแก้รอบนี้ ไม่ได้ใช้ปรับอะไร ส่วน held-out ชุดแรกถูกเปิดอ่านคำตอบตอนวิเคราะห์ v5 แล้ว จึงไม่นับเป็นโจทย์ที่ไม่เคยเห็นอีก

## สรุปทุก judge

- **สองลำดับ:** นับชนะเมื่อการตัดสินทั้งสองครั้งตรงกัน ไม่ตรงนับเสมอ
- **ลำดับแรก:** ใช้แค่การตัดสินในชุดลำดับแรกของแต่ละโจทย์ (Claude: การเรียกครั้งแรก) ตำแหน่ง A/B สุ่มไว้แล้ว อคติเรื่องตำแหน่งจึงทำให้ผลแกว่ง แต่ไม่เอียงไปฝั่งใด
- **เหตุผลลอก:** สัดส่วนโจทย์ที่เหตุผลครั้งที่สองคือเหตุผลครั้งแรกแค่สลับ A กับ B แปลว่า judge เห็นคำตัดสินเดิมของตัวเอง สองลำดับจึงไม่เป็นอิสระต่อกัน
- **เลือกตัวที่สั้นกว่า:** สัดส่วนคำตัดสินที่เลือกคำตอบที่สั้นกว่า

| judge | งานนอกสายเทค สองลำดับ | งานทีมเทค สองลำดับ | held-out สองลำดับ | held-out ชุด 2 สองลำดับ | ลำดับแรก ทั้งหมด (ชนะ-แพ้-เสมอ) | sign test ลำดับแรก | สองลำดับตรงกัน | เหตุผลลอก | เลือกตัวที่สั้นกว่า |
|---|---|---|---|---|---|---|---|---|---|
| opus | 12-2-2 | 26-2-2 | 9-1-2 | 8-2-2 | 57-13-0 | p = 0.000 | 89% | 1% | 80% |
| fable | 12-1-3 | 21-2-7 | 8-3-1 | 7-2-3 | 57-12-1 | p = 0.000 | 80% | 0% | 77% |
| haiku | 8-4-4 | 14-4-12 | 5-1-6 | 7-1-4 | 49-16-5 | p = 0.000 | 63% | 0% | 67% |
| copilot-astra | – | – | 8-3-1 | 10-0-2 | 20-3-1 | p = 0.000 | 88% | 0% | 84% |
| copilot-gemini3.8flash | – | – | 5-7-0 | 7-3-2 | 12-12-0 | p = 1.000 | 92% | 0% | 54% |
| copilot-gemini4argon | – | – | 7-4-1 | 8-0-4 | 18-6-0 | p = 0.023 | 79% | 0% | 73% |
| copilot-gpt-5.3-codex | – | – | 8-3-1 | 11-0-1 | 20-4-0 | p = 0.002 | 92% | 0% | 83% |
| copilot-grok4.6 | – | – | 10-1-1 | 10-0-2 | 23-1-0 | p = 0.000 | 88% | 0% | 90% |
| copilot-grok4.7 | – | – | 4-0-0 | 10-0-2 | 16-0-0 | p = 0.000 | 88% | 0% | 94% |
| copilot-luna | – | – | 5-2-5 | 8-1-3 | 20-4-0 | p = 0.002 | 67% | 0% | 71% |
| copilot-sol | – | – | 5-0-1 | 10-0-2 | 18-0-0 | p = 0.000 | 83% | 0% | 92% |
| copilot-terra | – | – | 7-1-4 | 10-0-2 | 21-2-1 | p = 0.000 | 75% | 0% | 83% |

**ความยาว:** คำตอบของ plugin-krap สั้นกว่าใน 67 จาก 70 โจทย์ (ความยาวมัธยฐาน 64% ของอีกฝั่ง) judge ที่ชอบคำตอบกระชับจึงเลือก plugin เกือบทุกข้อ ผลของ plugin ส่วนหนึ่งจึงมาจากการตอบสั้นและไม่มีหมายเหตุท้ายร่าง ซึ่งเกณฑ์ตัดสินนับว่าดี ("ไม่เติมสิ่งที่ไม่ได้ขอจนเกะกะ") แต่แยกออกจากความเป็นธรรมชาติของภาษาไม่ได้

judge ที่สองลำดับเป็นอิสระต่อกัน: `copilot-astra`, `copilot-gemini3.8flash`, `copilot-gemini4argon`, `copilot-gpt-5.3-codex`, `copilot-grok4.6`, `copilot-grok4.7`, `copilot-luna`, `copilot-sol`, `copilot-terra`

## เสียงข้างมาก

| กลุ่ม judge | งานนอกสายเทค (ชนะ-แพ้-เสมอ) | งานทีมเทค (ชนะ-แพ้-เสมอ) | held-out (ชนะ-แพ้-เสมอ) | held-out ชุด 2 (ชนะ-แพ้-เสมอ) |
|---|---|---|---|---|
| judge ค่ายอื่นทั้งหมด 9 ตัว, ลำดับแรก | 0-0-0 (p = 1.000) | 0-0-0 (p = 1.000) | 8-1-3 (p = 0.039) | 12-0-0 (p = 0.000) |
| judge ค่ายอื่นที่สองลำดับเป็นอิสระ 9 ตัว, สองลำดับ | 0-0-0 (p = 1.000) | 0-0-0 (p = 1.000) | 6-1-5 (p = 0.125) | 10-0-2 (p = 0.002) |
| Claude (opus, fable, haiku), สองลำดับ | 12-1-3 (p = 0.003) | 22-2-6 (p = 0.000) | 8-1-3 (p = 0.039) | 7-2-3 (p = 0.180) |

เสียงข้างมากคือเกินครึ่งของ judge ในกลุ่ม (เสมอนับเป็นหนึ่งเสียง) โจทย์ที่ judge ค่ายอื่นที่สองลำดับเป็นอิสระ 9 ตัว (สองลำดับ) ไม่ได้ให้ชนะ:

- `ho-client-delay-tentative` ไม่มีเสียงข้างมาก (plugin 0 · อีกฝั่ง 4)
- `ho-explain-hr-terms` ไม่มีเสียงข้างมาก (plugin 3 · อีกฝั่ง 3)
- `ho-jira-bug-steps` ไม่มีเสียงข้างมาก (plugin 4 · อีกฝั่ง 3)
- `ho-mom-exec` แพ้ (plugin 2 · อีกฝั่ง 4)
- `ho-release-notes-users` ไม่มีเสียงข้างมาก (plugin 3 · อีกฝั่ง 3)
- `ho-weekly-report-head` ไม่มีเสียงข้างมาก (plugin 3 · อีกฝั่ง 2)
- `ho2-ig-caption-cafe` ไม่มีเสียงข้างมาก (plugin 3 · อีกฝั่ง 1)
- `ho2-pr-refactor-auth` ไม่มีเสียงข้างมาก (plugin 0 · อีกฝั่ง 1)

## งานนอกสายเทค: รายละเอียดสองลำดับ

<details><summary>ตาราง judge, kappa ทุกคู่ และรายโจทย์ (จาก bench_stats.py)</summary>

- โจทย์ 16 ข้อ · รันซ้ำ 1 รอบ · judge: opus, fable, haiku, copilot-astra, copilot-gemini3.8flash, copilot-gemini4argon, copilot-gpt-5.3-codex, copilot-grok4.6, copilot-grok4.7, copilot-luna, copilot-sol, copilot-terra
- หน่วยวิเคราะห์คือโจทย์: เฉลี่ยผลทุกรอบของโจทย์เดียวกันก่อน (ชนะ +1 แพ้ −1 เสมอ 0) แล้วนับว่าโจทย์เอียงไปทางไหน

### แยกตาม judge

| judge | คำตัดสินทั้งหมด (ชนะ-แพ้-เสมอ) | โจทย์ที่เอียงไปทาง plugin-krap / base-hint / เท่ากัน | sign test (ระดับโจทย์) | ตัดสินตรงกันสองลำดับ |
|---|---|---|---|---|
| opus | 12-2-2 | 12 / 2 / 2 | p = 0.013 | 88% |
| fable | 12-1-3 | 12 / 1 / 3 | p = 0.003 | 81% |
| haiku | 8-4-4 | 8 / 4 / 4 | p = 0.388 | 75% |

คะแนนเฉลี่ยต่อโจทย์ตาม opus (−1 = แพ้ทุกรอบ, +1 = ชนะทุกรอบ): **+0.62** · 95% bootstrap CI +0.25 ถึง +0.94

### ความนิ่งระหว่างรอบ (judge opus)

- โจทย์ที่ผลเหมือนกันทุกรอบ 0 จาก 0 · โจทย์ที่มีทั้งชนะและแพ้ในรอบต่าง ๆ 0
- รอบ 1: ชนะ 12 แพ้ 2 เสมอ 2

### judge เห็นตรงกันแค่ไหน

| คู่ judge | ตรงกัน | Cohen's kappa | จำนวนคู่ |
|---|---|---|---|
| opus – fable | 88% | 0.69 | 16 |
| opus – haiku | 50% | 0.11 | 16 |
| fable – haiku | 62% | 0.33 | 16 |

### แยกตามเกณฑ์ (judge opus ทุกรอบรวมกัน)

| เกณฑ์ | ชนะ | แพ้ | เสมอ |
|---|---|---|---|
| เป็นธรรมชาติ | 9 | 1 | 6 |
| ระดับภาษา | 5 | 3 | 8 |
| ศัพท์เทคนิค | 2 | 0 | 14 |
| ทำตามโจทย์ | 10 | 1 | 5 |

### รายโจทย์ (opus, รอบ 1)

| โจทย์ | ผลแต่ละรอบ | เฉลี่ย |
|---|---|---|
| general-2026-10-26:gen-office-hr-feedback | ชนะ | +1.00 |
| general-2026-10-26:gen-academic-abstract | ชนะ | +1.00 |
| general-2026-10-26:gen-office-dunning-2nd | ชนะ | +1.00 |
| general-2026-10-26:gen-office-sales-report | ชนะ | +1.00 |
| general-2026-10-26:gen-office-warning-letter | เสมอ | +0.00 |
| general-2026-10-26:gen-academic-litreview-tr | แพ้ | -1.00 |
| general-2026-10-26:gen-academic-parents-line | ชนะ | +1.00 |
| general-2026-10-26:gen-public-shopee-listing | ชนะ | +1.00 |
| general-2026-10-26:gen-academic-recletter-email | ชนะ | +1.00 |
| general-2026-10-26:gen-public-fb-promo | เสมอ | +0.00 |
| general-2026-10-26:gen-personal-line-mom | ชนะ | +1.00 |
| general-2026-10-26:gen-public-pr-translate | แพ้ | -1.00 |
| general-2026-10-26:gen-public-blog-dental | ชนะ | +1.00 |
| general-2026-10-26:gen-personal-condolence | ชนะ | +1.00 |
| general-2026-10-26:gen-app-resume | ชนะ | +1.00 |
| general-2026-10-26:gen-app-decline-offer | ชนะ | +1.00 |

</details>

## งานทีมเทค: รายละเอียดสองลำดับ

<details><summary>ตาราง judge, kappa ทุกคู่ และรายโจทย์ (จาก bench_stats.py)</summary>

- โจทย์ 30 ข้อ · รันซ้ำ 1 รอบ · judge: opus, fable, haiku, copilot-astra, copilot-gemini3.8flash, copilot-gemini4argon, copilot-gpt-5.3-codex, copilot-grok4.6, copilot-grok4.7, copilot-luna, copilot-sol, copilot-terra
- หน่วยวิเคราะห์คือโจทย์: เฉลี่ยผลทุกรอบของโจทย์เดียวกันก่อน (ชนะ +1 แพ้ −1 เสมอ 0) แล้วนับว่าโจทย์เอียงไปทางไหน

### แยกตาม judge

| judge | คำตัดสินทั้งหมด (ชนะ-แพ้-เสมอ) | โจทย์ที่เอียงไปทาง plugin-krap / base-hint / เท่ากัน | sign test (ระดับโจทย์) | ตัดสินตรงกันสองลำดับ |
|---|---|---|---|---|
| opus | 26-2-2 | 26 / 2 / 2 | p = 0.000 | 93% |
| fable | 21-2-7 | 21 / 2 / 7 | p = 0.000 | 77% |
| haiku | 14-4-12 | 14 / 4 / 12 | p = 0.031 | 60% |

คะแนนเฉลี่ยต่อโจทย์ตาม opus (−1 = แพ้ทุกรอบ, +1 = ชนะทุกรอบ): **+0.80** · 95% bootstrap CI +0.60 ถึง +0.97

### ความนิ่งระหว่างรอบ (judge opus)

- โจทย์ที่ผลเหมือนกันทุกรอบ 0 จาก 0 · โจทย์ที่มีทั้งชนะและแพ้ในรอบต่าง ๆ 0
- รอบ 1: ชนะ 26 แพ้ 2 เสมอ 2

### judge เห็นตรงกันแค่ไหน

| คู่ judge | ตรงกัน | Cohen's kappa | จำนวนคู่ |
|---|---|---|---|
| opus – fable | 70% | 0.20 | 30 |
| opus – haiku | 53% | 0.17 | 30 |
| fable – haiku | 60% | 0.30 | 30 |

### แยกตามเกณฑ์ (judge opus ทุกรอบรวมกัน)

| เกณฑ์ | ชนะ | แพ้ | เสมอ |
|---|---|---|---|
| เป็นธรรมชาติ | 22 | 0 | 8 |
| ระดับภาษา | 5 | 4 | 21 |
| ศัพท์เทคนิค | 10 | 0 | 20 |
| ทำตามโจทย์ | 23 | 0 | 7 |

### รายโจทย์ (opus, รอบ 1)

| โจทย์ | ผลแต่ละรอบ | เฉลี่ย |
|---|---|---|
| 2026-10-26:jira-status | ชนะ | +1.00 |
| 2026-10-26:jira-blocked | ชนะ | +1.00 |
| 2026-10-26:jira-bug-ticket | เสมอ | +0.00 |
| 2026-10-26:slides-sprint-review | ชนะ | +1.00 |
| 2026-10-26:slides-proposal | ชนะ | +1.00 |
| 2026-10-26:email-client-delay | ชนะ | +1.00 |
| 2026-10-26:email-exec-incident | ชนะ | +1.00 |
| 2026-10-26:slack-ask-senior | ชนะ | +1.00 |
| 2026-10-26:pr-review-junior | ชนะ | +1.00 |
| 2026-10-26:slack-decline-pm | ชนะ | +1.00 |
| 2026-10-26:line-team-dinner | แพ้ | -1.00 |
| 2026-10-26:translate-release-notes | ชนะ | +1.00 |
| 2026-10-26:translate-readme | ชนะ | +1.00 |
| 2026-10-26:meeting-notes | ชนะ | +1.00 |
| 2026-10-26:postmortem | ชนะ | +1.00 |
| 2026-10-26:explain-flaky | ชนะ | +1.00 |
| 2026-10-26:ux-microcopy | ชนะ | +1.00 |
| 2026-10-26:announce-maintenance | แพ้ | -1.00 |
| terms-2026-10-26:jira-maestro-flaky | ชนะ | +1.00 |
| terms-2026-10-26:tr-api-doc | ชนะ | +1.00 |
| terms-2026-10-26:tr-readme-contrib | ชนะ | +1.00 |
| terms-2026-10-26:tr-incident-exec | ชนะ | +1.00 |
| terms-2026-10-26:tr-release-users | เสมอ | +0.00 |
| terms-2026-10-26:qa-test-plan | ชนะ | +1.00 |
| terms-2026-10-26:slack-rollback | ชนะ | +1.00 |
| terms-2026-10-26:pr-desc-upgrade | ชนะ | +1.00 |
| terms-2026-10-26:explain-cicd-manager | ชนะ | +1.00 |
| terms-2026-10-26:email-client-api | ชนะ | +1.00 |
| terms-2026-10-26:onboarding-doc | ชนะ | +1.00 |
| terms-2026-10-26:retro-summary | ชนะ | +1.00 |

</details>

## held-out: รายละเอียดสองลำดับ

<details><summary>ตาราง judge, kappa ทุกคู่ และรายโจทย์ (จาก bench_stats.py)</summary>

- โจทย์ 12 ข้อ · รันซ้ำ 1 รอบ · judge: opus, fable, haiku, copilot-astra, copilot-gemini3.8flash, copilot-gemini4argon, copilot-gpt-5.3-codex, copilot-grok4.6, copilot-grok4.7, copilot-luna, copilot-sol, copilot-terra
- หน่วยวิเคราะห์คือโจทย์: เฉลี่ยผลทุกรอบของโจทย์เดียวกันก่อน (ชนะ +1 แพ้ −1 เสมอ 0) แล้วนับว่าโจทย์เอียงไปทางไหน

### แยกตาม judge

| judge | คำตัดสินทั้งหมด (ชนะ-แพ้-เสมอ) | โจทย์ที่เอียงไปทาง plugin-krap / base-hint / เท่ากัน | sign test (ระดับโจทย์) | ตัดสินตรงกันสองลำดับ |
|---|---|---|---|---|
| opus | 9-1-2 | 9 / 1 / 2 | p = 0.021 | 83% |
| fable | 8-3-1 | 8 / 3 / 1 | p = 0.227 | 92% |
| haiku | 5-1-6 | 5 / 1 / 6 | p = 0.219 | 58% |
| copilot-astra | 8-3-1 | 8 / 3 / 1 | p = 0.227 | 92% |
| copilot-gemini3.8flash | 5-7-0 | 5 / 7 / 0 | p = 0.774 | 100% |
| copilot-gemini4argon | 7-4-1 | 7 / 4 / 1 | p = 0.549 | 92% |
| copilot-gpt-5.3-codex | 8-3-1 | 8 / 3 / 1 | p = 0.227 | 92% |
| copilot-grok4.6 | 10-1-1 | 10 / 1 / 1 | p = 0.012 | 92% |
| copilot-grok4.7 | 4-0-0 | 4 / 0 / 0 | p = 0.125 | 100% |
| copilot-luna | 5-2-5 | 5 / 2 / 5 | p = 0.453 | 58% |
| copilot-sol | 5-0-1 | 5 / 0 / 1 | p = 0.062 | 83% |
| copilot-terra | 7-1-4 | 7 / 1 / 4 | p = 0.070 | 67% |

คะแนนเฉลี่ยต่อโจทย์ตาม opus (−1 = แพ้ทุกรอบ, +1 = ชนะทุกรอบ): **+0.67** · 95% bootstrap CI +0.25 ถึง +1.00

### ความนิ่งระหว่างรอบ (judge opus)

- โจทย์ที่ผลเหมือนกันทุกรอบ 0 จาก 0 · โจทย์ที่มีทั้งชนะและแพ้ในรอบต่าง ๆ 0
- รอบ 1: ชนะ 9 แพ้ 1 เสมอ 2

### judge เห็นตรงกันแค่ไหน

| คู่ judge | ตรงกัน | Cohen's kappa | จำนวนคู่ |
|---|---|---|---|
| opus – fable | 67% | 0.28 | 12 |
| opus – haiku | 50% | 0.16 | 12 |
| opus – copilot-astra | 75% | 0.46 | 12 |
| opus – copilot-gemini3.8flash | 50% | 0.22 | 12 |
| opus – copilot-gemini4argon | 67% | 0.36 | 12 |
| opus – copilot-gpt-5.3-codex | 58% | 0.10 | 12 |
| opus – copilot-grok4.6 | 75% | 0.29 | 12 |
| opus – copilot-grok4.7 | 100% | 1.00 | 4 |
| opus – copilot-luna | 33% | -0.10 | 12 |
| opus – copilot-sol | 83% | 0.57 | 6 |
| opus – copilot-terra | 67% | 0.33 | 12 |
| fable – haiku | 58% | 0.37 | 12 |
| fable – copilot-astra | 58% | 0.14 | 12 |
| fable – copilot-gemini3.8flash | 67% | 0.42 | 12 |
| fable – copilot-gemini4argon | 67% | 0.36 | 12 |
| fable – copilot-gpt-5.3-codex | 67% | 0.31 | 12 |
| fable – copilot-grok4.6 | 67% | 0.20 | 12 |
| fable – copilot-grok4.7 | 100% | 1.00 | 4 |
| fable – copilot-luna | 42% | 0.10 | 12 |
| fable – copilot-sol | 67% | -0.09 | 6 |
| fable – copilot-terra | 50% | 0.11 | 12 |
| haiku – copilot-astra | 33% | -0.01 | 12 |
| haiku – copilot-gemini3.8flash | 33% | 0.14 | 12 |
| haiku – copilot-gemini4argon | 33% | 0.03 | 12 |
| haiku – copilot-gpt-5.3-codex | 42% | 0.12 | 12 |
| haiku – copilot-grok4.6 | 33% | -0.10 | 12 |
| haiku – copilot-grok4.7 | 50% | 0.00 | 4 |
| haiku – copilot-luna | 25% | -0.24 | 12 |
| haiku – copilot-sol | 33% | -0.33 | 6 |
| haiku – copilot-terra | 42% | 0.00 | 12 |
| copilot-astra – copilot-gemini3.8flash | 67% | 0.42 | 12 |
| copilot-astra – copilot-gemini4argon | 75% | 0.52 | 12 |
| copilot-astra – copilot-gpt-5.3-codex | 42% | -0.20 | 12 |
| copilot-astra – copilot-grok4.6 | 67% | 0.20 | 12 |
| copilot-astra – copilot-grok4.7 | 100% | 1.00 | 4 |
| copilot-astra – copilot-luna | 42% | 0.10 | 12 |
| copilot-astra – copilot-sol | 100% | 1.00 | 6 |
| copilot-astra – copilot-terra | 42% | -0.04 | 12 |
| copilot-gemini3.8flash – copilot-gemini4argon | 75% | 0.56 | 12 |
| copilot-gemini3.8flash – copilot-gpt-5.3-codex | 67% | 0.42 | 12 |
| copilot-gemini3.8flash – copilot-grok4.6 | 50% | 0.17 | 12 |
| copilot-gemini3.8flash – copilot-grok4.7 | 75% | 0.00 | 4 |
| copilot-gemini3.8flash – copilot-luna | 25% | -0.03 | 12 |
| copilot-gemini3.8flash – copilot-sol | 50% | 0.14 | 6 |
| copilot-gemini3.8flash – copilot-terra | 42% | 0.18 | 12 |
| copilot-gemini4argon – copilot-gpt-5.3-codex | 58% | 0.20 | 12 |
| copilot-gemini4argon – copilot-grok4.6 | 50% | -0.04 | 12 |
| copilot-gemini4argon – copilot-grok4.7 | 100% | 1.00 | 4 |
| copilot-gemini4argon – copilot-luna | 33% | -0.00 | 12 |
| copilot-gemini4argon – copilot-sol | 67% | 0.25 | 6 |
| copilot-gemini4argon – copilot-terra | 50% | 0.17 | 12 |
| copilot-gpt-5.3-codex – copilot-grok4.6 | 75% | 0.40 | 12 |
| copilot-gpt-5.3-codex – copilot-grok4.7 | 75% | 0.00 | 4 |
| copilot-gpt-5.3-codex – copilot-luna | 33% | -0.03 | 12 |
| copilot-gpt-5.3-codex – copilot-sol | 50% | 0.10 | 6 |
| copilot-gpt-5.3-codex – copilot-terra | 58% | 0.26 | 12 |
| copilot-grok4.6 – copilot-grok4.7 | 100% | 1.00 | 4 |
| copilot-grok4.6 – copilot-luna | 58% | 0.31 | 12 |
| copilot-grok4.6 – copilot-sol | 100% | 1.00 | 6 |
| copilot-grok4.6 – copilot-terra | 58% | 0.13 | 12 |
| copilot-grok4.7 – copilot-luna | 25% | 0.00 | 4 |
| copilot-grok4.7 – copilot-sol | 100% | 1.00 | 2 |
| copilot-grok4.7 – copilot-terra | 75% | 0.00 | 4 |
| copilot-luna – copilot-sol | 83% | 0.60 | 6 |
| copilot-luna – copilot-terra | 33% | -0.10 | 12 |
| copilot-sol – copilot-terra | 67% | 0.20 | 6 |

เสียงข้างมากของ judge ทุกตัว (2 คำตัดสินที่มีครบทุก judge): ชนะ 2 แพ้ 0 เสมอ 0

### แยกตามเกณฑ์ (judge opus ทุกรอบรวมกัน)

| เกณฑ์ | ชนะ | แพ้ | เสมอ |
|---|---|---|---|
| เป็นธรรมชาติ | 6 | 2 | 4 |
| ระดับภาษา | 2 | 0 | 10 |
| ศัพท์เทคนิค | 1 | 2 | 9 |
| ทำตามโจทย์ | 8 | 0 | 4 |

### รายโจทย์ (opus, รอบ 1)

| โจทย์ | ผลแต่ละรอบ | เฉลี่ย |
|---|---|---|
| heldout-2026-10-26:ho-chat-badminton | ชนะ | +1.00 |
| heldout-2026-10-26:ho-academic-findings | ชนะ | +1.00 |
| heldout-2026-10-26:ho-weekly-report-head | ชนะ | +1.00 |
| heldout-2026-10-26:ho-thesis-translate-health | ชนะ | +1.00 |
| heldout-2026-10-26:ho-client-delay-tentative | เสมอ | +0.00 |
| heldout-2026-10-26:ho-release-notes-users | แพ้ | -1.00 |
| heldout-2026-10-26:ho-chat-birthday-chipin | ชนะ | +1.00 |
| heldout-2026-10-26:ho-pr-offline-mode | ชนะ | +1.00 |
| heldout-2026-10-26:ho-explain-hr-terms | ชนะ | +1.00 |
| heldout-2026-10-26:ho-jira-bug-steps | เสมอ | +0.00 |
| heldout-2026-10-26:ho-lineoa-clinic | ชนะ | +1.00 |
| heldout-2026-10-26:ho-mom-exec | ชนะ | +1.00 |

</details>

## held-out ชุด 2: รายละเอียดสองลำดับ

<details><summary>ตาราง judge, kappa ทุกคู่ และรายโจทย์ (จาก bench_stats.py)</summary>

- โจทย์ 12 ข้อ · รันซ้ำ 1 รอบ · judge: opus, fable, haiku, copilot-astra, copilot-gemini3.8flash, copilot-gemini4argon, copilot-gpt-5.3-codex, copilot-grok4.6, copilot-grok4.7, copilot-luna, copilot-sol, copilot-terra
- หน่วยวิเคราะห์คือโจทย์: เฉลี่ยผลทุกรอบของโจทย์เดียวกันก่อน (ชนะ +1 แพ้ −1 เสมอ 0) แล้วนับว่าโจทย์เอียงไปทางไหน

### แยกตาม judge

| judge | คำตัดสินทั้งหมด (ชนะ-แพ้-เสมอ) | โจทย์ที่เอียงไปทาง plugin-krap / base-hint / เท่ากัน | sign test (ระดับโจทย์) | ตัดสินตรงกันสองลำดับ |
|---|---|---|---|---|
| opus | 8-2-2 | 8 / 2 / 2 | p = 0.109 | 83% |
| fable | 7-2-3 | 7 / 2 / 3 | p = 0.180 | 75% |
| haiku | 7-1-4 | 7 / 1 / 4 | p = 0.070 | 75% |
| copilot-astra | 10-0-2 | 10 / 0 / 2 | p = 0.002 | 92% |
| copilot-gemini3.8flash | 7-3-2 | 7 / 3 / 2 | p = 0.344 | 83% |
| copilot-gemini4argon | 8-0-4 | 8 / 0 / 4 | p = 0.008 | 67% |
| copilot-gpt-5.3-codex | 11-0-1 | 11 / 0 / 1 | p = 0.001 | 92% |
| copilot-grok4.6 | 10-0-2 | 10 / 0 / 2 | p = 0.002 | 83% |
| copilot-grok4.7 | 10-0-2 | 10 / 0 / 2 | p = 0.002 | 83% |
| copilot-luna | 8-1-3 | 8 / 1 / 3 | p = 0.039 | 75% |
| copilot-sol | 10-0-2 | 10 / 0 / 2 | p = 0.002 | 83% |
| copilot-terra | 10-0-2 | 10 / 0 / 2 | p = 0.002 | 83% |

คะแนนเฉลี่ยต่อโจทย์ตาม opus (−1 = แพ้ทุกรอบ, +1 = ชนะทุกรอบ): **+0.50** · 95% bootstrap CI +0.00 ถึง +0.92

### ความนิ่งระหว่างรอบ (judge opus)

- โจทย์ที่ผลเหมือนกันทุกรอบ 0 จาก 0 · โจทย์ที่มีทั้งชนะและแพ้ในรอบต่าง ๆ 0
- รอบ 1: ชนะ 8 แพ้ 2 เสมอ 2

### judge เห็นตรงกันแค่ไหน

| คู่ judge | ตรงกัน | Cohen's kappa | จำนวนคู่ |
|---|---|---|---|
| opus – fable | 75% | 0.54 | 12 |
| opus – haiku | 67% | 0.38 | 12 |
| opus – copilot-astra | 83% | 0.60 | 12 |
| opus – copilot-gemini3.8flash | 83% | 0.69 | 12 |
| opus – copilot-gemini4argon | 83% | 0.67 | 12 |
| opus – copilot-gpt-5.3-codex | 75% | 0.33 | 12 |
| opus – copilot-grok4.6 | 67% | 0.20 | 12 |
| opus – copilot-grok4.7 | 75% | 0.40 | 12 |
| opus – copilot-luna | 67% | 0.33 | 12 |
| opus – copilot-sol | 75% | 0.40 | 12 |
| opus – copilot-terra | 75% | 0.40 | 12 |
| fable – haiku | 58% | 0.26 | 12 |
| fable – copilot-astra | 58% | 0.12 | 12 |
| fable – copilot-gemini3.8flash | 58% | 0.28 | 12 |
| fable – copilot-gemini4argon | 58% | 0.21 | 12 |
| fable – copilot-gpt-5.3-codex | 67% | 0.25 | 12 |
| fable – copilot-grok4.6 | 75% | 0.47 | 12 |
| fable – copilot-grok4.7 | 67% | 0.29 | 12 |
| fable – copilot-luna | 50% | 0.06 | 12 |
| fable – copilot-sol | 67% | 0.29 | 12 |
| fable – copilot-terra | 67% | 0.29 | 12 |
| haiku – copilot-astra | 58% | 0.09 | 12 |
| haiku – copilot-gemini3.8flash | 58% | 0.29 | 12 |
| haiku – copilot-gemini4argon | 67% | 0.33 | 12 |
| haiku – copilot-gpt-5.3-codex | 50% | -0.14 | 12 |
| haiku – copilot-grok4.6 | 58% | 0.09 | 12 |
| haiku – copilot-grok4.7 | 50% | -0.09 | 12 |
| haiku – copilot-luna | 42% | -0.12 | 12 |
| haiku – copilot-sol | 50% | -0.09 | 12 |
| haiku – copilot-terra | 50% | -0.09 | 12 |
| copilot-astra – copilot-gemini3.8flash | 67% | 0.31 | 12 |
| copilot-astra – copilot-gemini4argon | 83% | 0.57 | 12 |
| copilot-astra – copilot-gpt-5.3-codex | 92% | 0.62 | 12 |
| copilot-astra – copilot-grok4.6 | 83% | 0.40 | 12 |
| copilot-astra – copilot-grok4.7 | 83% | 0.40 | 12 |
| copilot-astra – copilot-luna | 75% | 0.38 | 12 |
| copilot-astra – copilot-sol | 83% | 0.40 | 12 |
| copilot-astra – copilot-terra | 83% | 0.40 | 12 |
| copilot-gemini3.8flash – copilot-gemini4argon | 67% | 0.40 | 12 |
| copilot-gemini3.8flash – copilot-gpt-5.3-codex | 58% | 0.08 | 12 |
| copilot-gemini3.8flash – copilot-grok4.6 | 50% | -0.03 | 12 |
| copilot-gemini3.8flash – copilot-grok4.7 | 58% | 0.14 | 12 |
| copilot-gemini3.8flash – copilot-luna | 50% | 0.09 | 12 |
| copilot-gemini3.8flash – copilot-sol | 58% | 0.14 | 12 |
| copilot-gemini3.8flash – copilot-terra | 58% | 0.14 | 12 |
| copilot-gemini4argon – copilot-gpt-5.3-codex | 75% | 0.31 | 12 |
| copilot-gemini4argon – copilot-grok4.6 | 67% | 0.14 | 12 |
| copilot-gemini4argon – copilot-grok4.7 | 83% | 0.57 | 12 |
| copilot-gemini4argon – copilot-luna | 75% | 0.47 | 12 |
| copilot-gemini4argon – copilot-sol | 83% | 0.57 | 12 |
| copilot-gemini4argon – copilot-terra | 83% | 0.57 | 12 |
| copilot-gpt-5.3-codex – copilot-grok4.6 | 92% | 0.62 | 12 |
| copilot-gpt-5.3-codex – copilot-grok4.7 | 92% | 0.62 | 12 |
| copilot-gpt-5.3-codex – copilot-luna | 75% | 0.32 | 12 |
| copilot-gpt-5.3-codex – copilot-sol | 92% | 0.62 | 12 |
| copilot-gpt-5.3-codex – copilot-terra | 92% | 0.62 | 12 |
| copilot-grok4.6 – copilot-grok4.7 | 83% | 0.40 | 12 |
| copilot-grok4.6 – copilot-luna | 67% | 0.17 | 12 |
| copilot-grok4.6 – copilot-sol | 83% | 0.40 | 12 |
| copilot-grok4.6 – copilot-terra | 83% | 0.40 | 12 |
| copilot-grok4.7 – copilot-luna | 83% | 0.59 | 12 |
| copilot-grok4.7 – copilot-sol | 100% | 1.00 | 12 |
| copilot-grok4.7 – copilot-terra | 100% | 1.00 | 12 |
| copilot-luna – copilot-sol | 83% | 0.59 | 12 |
| copilot-luna – copilot-terra | 83% | 0.59 | 12 |
| copilot-sol – copilot-terra | 100% | 1.00 | 12 |

เสียงข้างมากของ judge ทุกตัว (12 คำตัดสินที่มีครบทุก judge): ชนะ 9 แพ้ 0 เสมอ 3

### แยกตามเกณฑ์ (judge opus ทุกรอบรวมกัน)

| เกณฑ์ | ชนะ | แพ้ | เสมอ |
|---|---|---|---|
| เป็นธรรมชาติ | 5 | 2 | 5 |
| ระดับภาษา | 3 | 3 | 6 |
| ศัพท์เทคนิค | 2 | 2 | 8 |
| ทำตามโจทย์ | 7 | 1 | 4 |

### รายโจทย์ (opus, รอบ 1)

| โจทย์ | ผลแต่ละรอบ | เฉลี่ย |
|---|---|---|
| heldout2-2026-10-26:ho2-abstract-logistics | ชนะ | +1.00 |
| heldout2-2026-10-26:ho2-email-supplier-quote | ชนะ | +1.00 |
| heldout2-2026-10-26:ho2-slack-oncall-handover | เสมอ | +0.00 |
| heldout2-2026-10-26:ho2-translate-blog-intro | ชนะ | +1.00 |
| heldout2-2026-10-26:ho2-pr-refactor-auth | เสมอ | +0.00 |
| heldout2-2026-10-26:ho2-line-landlord | ชนะ | +1.00 |
| heldout2-2026-10-26:ho2-ig-caption-cafe | แพ้ | -1.00 |
| heldout2-2026-10-26:ho2-hr-announce-wfh | ชนะ | +1.00 |
| heldout2-2026-10-26:ho2-teacher-field-trip | ชนะ | +1.00 |
| heldout2-2026-10-26:ho2-client-scope-change | แพ้ | -1.00 |
| heldout2-2026-10-26:ho2-condolence-colleague | ชนะ | +1.00 |
| heldout2-2026-10-26:ho2-translate-error-messages | ชนะ | +1.00 |

</details>
