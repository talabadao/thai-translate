# judge จากค่ายอื่น (GitHub Copilot)

judge ทุกตัวอ่านคำตอบชุดเดียวกัน (plugin-krap เทียบ base-hint) ด้วยเกณฑ์เดียวกับ `bench.py judge` สลับตำแหน่ง A/B สองรอบ นับชนะเมื่อสองรอบตรงกัน ตัวที่ขึ้นต้นด้วย `copilot-` ตัดสินผ่าน Copilot Chat ใน VS Code (`tools/bench_copilot.py`) ทีละชุด ชุดละไม่เกิน 8 ข้อ แชตใหม่ทุกชุด

## งานนอกสายเทค

- โจทย์ 16 ข้อ · รันซ้ำ 1 รอบ · judge: opus, fable, haiku, copilot-astra, copilot-gemini3.8flash, copilot-gemini4argon, copilot-gpt-5.3-codex, copilot-grok4.6, copilot-grok4.7, copilot-luna, copilot-sol, copilot-terra
- หน่วยวิเคราะห์คือโจทย์: เฉลี่ยผลทุกรอบของโจทย์เดียวกันก่อน (ชนะ +1 แพ้ −1 เสมอ 0) แล้วนับว่าโจทย์เอียงไปทางไหน

### แยกตาม judge

| judge | คำตัดสินทั้งหมด (ชนะ-แพ้-เสมอ) | โจทย์ที่เอียงไปทาง plugin-krap / base-hint / เท่ากัน | sign test (ระดับโจทย์) | ตัดสินตรงกันสองลำดับ |
|---|---|---|---|---|
| opus | 10-2-4 | 10 / 2 / 4 | p = 0.039 | 75% |
| fable | 10-4-2 | 10 / 4 / 2 | p = 0.180 | 88% |
| haiku | 9-3-4 | 9 / 3 / 4 | p = 0.146 | 75% |
| copilot-astra | 14-2-0 | 14 / 2 / 0 | p = 0.004 | 100% |
| copilot-gemini3.8flash | 7-9-0 | 7 / 9 / 0 | p = 0.804 | 100% |
| copilot-gemini4argon | 16-0-0 | 16 / 0 / 0 | p = 0.000 | 100% |
| copilot-gpt-5.3-codex | 10-6-0 | 10 / 6 / 0 | p = 0.454 | 100% |
| copilot-grok4.6 | 15-1-0 | 15 / 1 / 0 | p = 0.001 | 100% |
| copilot-grok4.7 | 12-4-0 | 12 / 4 / 0 | p = 0.077 | 100% |
| copilot-luna | 11-1-4 | 11 / 1 / 4 | p = 0.006 | 81% |
| copilot-sol | 11-4-1 | 11 / 4 / 1 | p = 0.118 | 100% |
| copilot-terra | 10-4-2 | 10 / 4 / 2 | p = 0.180 | 94% |

คะแนนเฉลี่ยต่อโจทย์ตาม opus (−1 = แพ้ทุกรอบ, +1 = ชนะทุกรอบ): **+0.50** · 95% bootstrap CI +0.12 ถึง +0.81

### ความนิ่งระหว่างรอบ (judge opus)

- โจทย์ที่ผลเหมือนกันทุกรอบ 0 จาก 0 · โจทย์ที่มีทั้งชนะและแพ้ในรอบต่าง ๆ 0
- รอบ 1: ชนะ 10 แพ้ 2 เสมอ 4

### judge เห็นตรงกันแค่ไหน

| คู่ judge | ตรงกัน | Cohen's kappa | จำนวนคู่ |
|---|---|---|---|
| opus – fable | 62% | 0.31 | 16 |
| opus – haiku | 62% | 0.33 | 16 |
| opus – copilot-astra | 62% | 0.14 | 16 |
| opus – copilot-gemini3.8flash | 38% | 0.05 | 16 |
| opus – copilot-gemini4argon | 62% | 0.00 | 16 |
| opus – copilot-gpt-5.3-codex | 50% | 0.11 | 16 |
| opus – copilot-grok4.6 | 62% | 0.08 | 16 |
| opus – copilot-grok4.7 | 56% | 0.12 | 16 |
| opus – copilot-luna | 56% | 0.12 | 16 |
| opus – copilot-sol | 56% | 0.16 | 16 |
| opus – copilot-terra | 50% | 0.09 | 16 |
| fable – haiku | 44% | 0.01 | 16 |
| fable – copilot-astra | 62% | 0.11 | 16 |
| fable – copilot-gemini3.8flash | 69% | 0.47 | 16 |
| fable – copilot-gemini4argon | 62% | 0.00 | 16 |
| fable – copilot-gpt-5.3-codex | 50% | 0.03 | 16 |
| fable – copilot-grok4.6 | 69% | 0.22 | 16 |
| fable – copilot-grok4.7 | 50% | -0.07 | 16 |
| fable – copilot-luna | 44% | -0.07 | 16 |
| fable – copilot-sol | 56% | 0.12 | 16 |
| fable – copilot-terra | 62% | 0.29 | 16 |
| haiku – copilot-astra | 62% | 0.23 | 16 |
| haiku – copilot-gemini3.8flash | 31% | -0.06 | 16 |
| haiku – copilot-gemini4argon | 56% | 0.00 | 16 |
| haiku – copilot-gpt-5.3-codex | 50% | 0.14 | 16 |
| haiku – copilot-grok4.6 | 56% | 0.05 | 16 |
| haiku – copilot-grok4.7 | 44% | -0.06 | 16 |
| haiku – copilot-luna | 56% | 0.19 | 16 |
| haiku – copilot-sol | 69% | 0.43 | 16 |
| haiku – copilot-terra | 62% | 0.34 | 16 |
| copilot-astra – copilot-gemini3.8flash | 44% | -0.03 | 16 |
| copilot-astra – copilot-gemini4argon | 88% | 0.00 | 16 |
| copilot-astra – copilot-gpt-5.3-codex | 75% | 0.38 | 16 |
| copilot-astra – copilot-grok4.6 | 94% | 0.64 | 16 |
| copilot-astra – copilot-grok4.7 | 75% | 0.20 | 16 |
| copilot-astra – copilot-luna | 69% | 0.20 | 16 |
| copilot-astra – copilot-sol | 81% | 0.49 | 16 |
| copilot-astra – copilot-terra | 75% | 0.41 | 16 |
| copilot-gemini3.8flash – copilot-gemini4argon | 44% | 0.00 | 16 |
| copilot-gemini3.8flash – copilot-gpt-5.3-codex | 56% | 0.15 | 16 |
| copilot-gemini3.8flash – copilot-grok4.6 | 50% | 0.10 | 16 |
| copilot-gemini3.8flash – copilot-grok4.7 | 44% | -0.06 | 16 |
| copilot-gemini3.8flash – copilot-luna | 38% | 0.06 | 16 |
| copilot-gemini3.8flash – copilot-sol | 50% | 0.10 | 16 |
| copilot-gemini3.8flash – copilot-terra | 50% | 0.15 | 16 |
| copilot-gemini4argon – copilot-gpt-5.3-codex | 62% | 0.00 | 16 |
| copilot-gemini4argon – copilot-grok4.6 | 94% | 0.00 | 16 |
| copilot-gemini4argon – copilot-grok4.7 | 75% | 0.00 | 16 |
| copilot-gemini4argon – copilot-luna | 69% | 0.00 | 16 |
| copilot-gemini4argon – copilot-sol | 69% | 0.00 | 16 |
| copilot-gemini4argon – copilot-terra | 62% | 0.00 | 16 |
| copilot-gpt-5.3-codex – copilot-grok4.6 | 69% | 0.20 | 16 |
| copilot-gpt-5.3-codex – copilot-grok4.7 | 62% | 0.14 | 16 |
| copilot-gpt-5.3-codex – copilot-luna | 50% | 0.09 | 16 |
| copilot-gpt-5.3-codex – copilot-sol | 81% | 0.61 | 16 |
| copilot-gpt-5.3-codex – copilot-terra | 75% | 0.52 | 16 |
| copilot-grok4.6 – copilot-grok4.7 | 81% | 0.33 | 16 |
| copilot-grok4.6 – copilot-luna | 69% | 0.11 | 16 |
| copilot-grok4.6 – copilot-sol | 75% | 0.26 | 16 |
| copilot-grok4.6 – copilot-terra | 69% | 0.22 | 16 |
| copilot-grok4.7 – copilot-luna | 56% | 0.07 | 16 |
| copilot-grok4.7 – copilot-sol | 69% | 0.26 | 16 |
| copilot-grok4.7 – copilot-terra | 62% | 0.20 | 16 |
| copilot-luna – copilot-sol | 69% | 0.37 | 16 |
| copilot-luna – copilot-terra | 69% | 0.40 | 16 |
| copilot-sol – copilot-terra | 94% | 0.88 | 16 |

เสียงข้างมากของ judge ทุกตัว (16 คำตัดสินที่มีครบทุก judge): ชนะ 12 แพ้ 2 เสมอ 2

### แยกตามเกณฑ์ (judge opus ทุกรอบรวมกัน)

| เกณฑ์ | ชนะ | แพ้ | เสมอ |
|---|---|---|---|
| เป็นธรรมชาติ | 9 | 1 | 6 |
| ระดับภาษา | 3 | 1 | 12 |
| ศัพท์เทคนิค | 1 | 0 | 15 |
| ทำตามโจทย์ | 10 | 1 | 5 |

### รายโจทย์ (opus, รอบ 1)

| โจทย์ | ผลแต่ละรอบ | เฉลี่ย |
|---|---|---|
| general-2026-10-24:gen-office-hr-feedback | แพ้ | -1.00 |
| general-2026-10-24:gen-office-sales-report | ชนะ | +1.00 |
| general-2026-10-24:gen-office-dunning-2nd | ชนะ | +1.00 |
| general-2026-10-24:gen-academic-abstract | ชนะ | +1.00 |
| general-2026-10-24:gen-office-warning-letter | ชนะ | +1.00 |
| general-2026-10-24:gen-academic-litreview-tr | เสมอ | +0.00 |
| general-2026-10-24:gen-academic-parents-line | ชนะ | +1.00 |
| general-2026-10-24:gen-academic-recletter-email | ชนะ | +1.00 |
| general-2026-10-24:gen-public-fb-promo | เสมอ | +0.00 |
| general-2026-10-24:gen-public-shopee-listing | เสมอ | +0.00 |
| general-2026-10-24:gen-public-pr-translate | แพ้ | -1.00 |
| general-2026-10-24:gen-personal-line-mom | ชนะ | +1.00 |
| general-2026-10-24:gen-public-blog-dental | ชนะ | +1.00 |
| general-2026-10-24:gen-personal-condolence | ชนะ | +1.00 |
| general-2026-10-24:gen-app-resume | ชนะ | +1.00 |
| general-2026-10-24:gen-app-decline-offer | เสมอ | +0.00 |

## งานทีมเทค

- โจทย์ 30 ข้อ · รันซ้ำ 1 รอบ · judge: opus, fable, haiku, copilot-astra, copilot-gemini3.8flash, copilot-gemini4argon, copilot-gpt-5.3-codex, copilot-grok4.6, copilot-grok4.7, copilot-luna, copilot-sol, copilot-terra
- หน่วยวิเคราะห์คือโจทย์: เฉลี่ยผลทุกรอบของโจทย์เดียวกันก่อน (ชนะ +1 แพ้ −1 เสมอ 0) แล้วนับว่าโจทย์เอียงไปทางไหน

### แยกตาม judge

| judge | คำตัดสินทั้งหมด (ชนะ-แพ้-เสมอ) | โจทย์ที่เอียงไปทาง plugin-krap / base-hint / เท่ากัน | sign test (ระดับโจทย์) | ตัดสินตรงกันสองลำดับ |
|---|---|---|---|---|
| opus | 23-2-5 | 23 / 2 / 5 | p = 0.000 | 83% |
| haiku | 17-4-9 | 17 / 4 / 9 | p = 0.007 | 73% |
| copilot-astra | 22-4-4 | 22 / 4 / 4 | p = 0.001 | 100% |
| copilot-gemini3.8flash | 12-18-0 | 12 / 18 / 0 | p = 0.362 | 100% |
| copilot-gemini4argon | 30-0-0 | 30 / 0 / 0 | p = 0.000 | 100% |
| copilot-gpt-5.3-codex | 16-9-5 | 16 / 9 / 5 | p = 0.230 | 90% |
| copilot-grok4.6 | 25-5-0 | 25 / 5 / 0 | p = 0.000 | 100% |
| copilot-grok4.7 | 21-6-3 | 21 / 6 / 3 | p = 0.006 | 100% |
| copilot-luna | 19-3-8 | 19 / 3 / 8 | p = 0.001 | 73% |
| copilot-sol | 26-4-0 | 26 / 4 / 0 | p = 0.000 | 100% |
| copilot-terra | 19-9-2 | 19 / 9 / 2 | p = 0.087 | 97% |

คะแนนเฉลี่ยต่อโจทย์ตาม opus (−1 = แพ้ทุกรอบ, +1 = ชนะทุกรอบ): **+0.70** · 95% bootstrap CI +0.47 ถึง +0.90

### ความนิ่งระหว่างรอบ (judge opus)

- โจทย์ที่ผลเหมือนกันทุกรอบ 0 จาก 0 · โจทย์ที่มีทั้งชนะและแพ้ในรอบต่าง ๆ 0
- รอบ 1: ชนะ 23 แพ้ 2 เสมอ 5

### judge เห็นตรงกันแค่ไหน

| คู่ judge | ตรงกัน | Cohen's kappa | จำนวนคู่ |
|---|---|---|---|
| opus – haiku | 57% | 0.14 | 30 |
| opus – copilot-astra | 70% | 0.26 | 30 |
| opus – copilot-gemini3.8flash | 27% | -0.12 | 30 |
| opus – copilot-gemini4argon | 77% | 0.00 | 30 |
| opus – copilot-gpt-5.3-codex | 50% | 0.08 | 30 |
| opus – copilot-grok4.6 | 77% | 0.33 | 30 |
| opus – copilot-grok4.7 | 60% | 0.08 | 30 |
| opus – copilot-luna | 63% | 0.21 | 30 |
| opus – copilot-sol | 77% | 0.29 | 30 |
| opus – copilot-terra | 57% | 0.10 | 30 |
| haiku – copilot-astra | 60% | 0.24 | 30 |
| haiku – copilot-gemini3.8flash | 17% | -0.20 | 30 |
| haiku – copilot-gemini4argon | 57% | 0.00 | 30 |
| haiku – copilot-gpt-5.3-codex | 50% | 0.18 | 30 |
| haiku – copilot-grok4.6 | 60% | 0.21 | 30 |
| haiku – copilot-grok4.7 | 57% | 0.21 | 30 |
| haiku – copilot-luna | 50% | 0.09 | 30 |
| haiku – copilot-sol | 53% | 0.05 | 30 |
| haiku – copilot-terra | 50% | 0.14 | 30 |
| copilot-astra – copilot-gemini3.8flash | 30% | -0.12 | 30 |
| copilot-astra – copilot-gemini4argon | 73% | 0.00 | 30 |
| copilot-astra – copilot-gpt-5.3-codex | 53% | 0.15 | 30 |
| copilot-astra – copilot-grok4.6 | 73% | 0.27 | 30 |
| copilot-astra – copilot-grok4.7 | 67% | 0.25 | 30 |
| copilot-astra – copilot-luna | 63% | 0.25 | 30 |
| copilot-astra – copilot-sol | 77% | 0.33 | 30 |
| copilot-astra – copilot-terra | 73% | 0.45 | 30 |
| copilot-gemini3.8flash – copilot-gemini4argon | 40% | 0.00 | 30 |
| copilot-gemini3.8flash – copilot-gpt-5.3-codex | 47% | 0.12 | 30 |
| copilot-gemini3.8flash – copilot-grok4.6 | 37% | -0.12 | 30 |
| copilot-gemini3.8flash – copilot-grok4.7 | 40% | 0.00 | 30 |
| copilot-gemini3.8flash – copilot-luna | 40% | 0.13 | 30 |
| copilot-gemini3.8flash – copilot-sol | 40% | -0.05 | 30 |
| copilot-gemini3.8flash – copilot-terra | 50% | 0.12 | 30 |
| copilot-gemini4argon – copilot-gpt-5.3-codex | 53% | 0.00 | 30 |
| copilot-gemini4argon – copilot-grok4.6 | 83% | 0.00 | 30 |
| copilot-gemini4argon – copilot-grok4.7 | 70% | 0.00 | 30 |
| copilot-gemini4argon – copilot-luna | 63% | 0.00 | 30 |
| copilot-gemini4argon – copilot-sol | 87% | 0.00 | 30 |
| copilot-gemini4argon – copilot-terra | 63% | 0.00 | 30 |
| copilot-gpt-5.3-codex – copilot-grok4.6 | 60% | 0.21 | 30 |
| copilot-gpt-5.3-codex – copilot-grok4.7 | 53% | 0.15 | 30 |
| copilot-gpt-5.3-codex – copilot-luna | 47% | 0.09 | 30 |
| copilot-gpt-5.3-codex – copilot-sol | 57% | 0.13 | 30 |
| copilot-gpt-5.3-codex – copilot-terra | 53% | 0.17 | 30 |
| copilot-grok4.6 – copilot-grok4.7 | 80% | 0.48 | 30 |
| copilot-grok4.6 – copilot-luna | 67% | 0.27 | 30 |
| copilot-grok4.6 – copilot-sol | 90% | 0.61 | 30 |
| copilot-grok4.6 – copilot-terra | 70% | 0.29 | 30 |
| copilot-grok4.7 – copilot-luna | 63% | 0.28 | 30 |
| copilot-grok4.7 – copilot-sol | 80% | 0.45 | 30 |
| copilot-grok4.7 – copilot-terra | 67% | 0.32 | 30 |
| copilot-luna – copilot-sol | 67% | 0.24 | 30 |
| copilot-luna – copilot-terra | 60% | 0.27 | 30 |
| copilot-sol – copilot-terra | 73% | 0.35 | 30 |

### แยกตามเกณฑ์ (judge opus ทุกรอบรวมกัน)

| เกณฑ์ | ชนะ | แพ้ | เสมอ |
|---|---|---|---|
| เป็นธรรมชาติ | 22 | 1 | 7 |
| ระดับภาษา | 4 | 3 | 23 |
| ศัพท์เทคนิค | 8 | 1 | 21 |
| ทำตามโจทย์ | 22 | 1 | 7 |

### รายโจทย์ (opus, รอบ 1)

| โจทย์ | ผลแต่ละรอบ | เฉลี่ย |
|---|---|---|
| 2026-10-24:jira-bug-ticket | ชนะ | +1.00 |
| 2026-10-24:jira-status | ชนะ | +1.00 |
| 2026-10-24:jira-blocked | ชนะ | +1.00 |
| 2026-10-24:slides-sprint-review | เสมอ | +0.00 |
| 2026-10-24:slides-proposal | ชนะ | +1.00 |
| 2026-10-24:email-client-delay | ชนะ | +1.00 |
| 2026-10-24:pr-review-junior | ชนะ | +1.00 |
| 2026-10-24:email-exec-incident | ชนะ | +1.00 |
| 2026-10-24:slack-ask-senior | ชนะ | +1.00 |
| 2026-10-24:slack-decline-pm | ชนะ | +1.00 |
| 2026-10-24:line-team-dinner | แพ้ | -1.00 |
| 2026-10-24:translate-release-notes | ชนะ | +1.00 |
| 2026-10-24:translate-readme | ชนะ | +1.00 |
| 2026-10-24:meeting-notes | ชนะ | +1.00 |
| 2026-10-24:postmortem | ชนะ | +1.00 |
| 2026-10-24:explain-flaky | เสมอ | +0.00 |
| 2026-10-24:ux-microcopy | ชนะ | +1.00 |
| 2026-10-24:announce-maintenance | เสมอ | +0.00 |
| terms-2026-10-24:tr-api-doc | ชนะ | +1.00 |
| terms-2026-10-24:tr-readme-contrib | ชนะ | +1.00 |
| terms-2026-10-24:tr-release-users | แพ้ | -1.00 |
| terms-2026-10-24:tr-incident-exec | ชนะ | +1.00 |
| terms-2026-10-24:jira-maestro-flaky | ชนะ | +1.00 |
| terms-2026-10-24:qa-test-plan | ชนะ | +1.00 |
| terms-2026-10-24:slack-rollback | ชนะ | +1.00 |
| terms-2026-10-24:pr-desc-upgrade | เสมอ | +0.00 |
| terms-2026-10-24:explain-cicd-manager | เสมอ | +0.00 |
| terms-2026-10-24:onboarding-doc | ชนะ | +1.00 |
| terms-2026-10-24:email-client-api | ชนะ | +1.00 |
| terms-2026-10-24:retro-summary | ชนะ | +1.00 |
