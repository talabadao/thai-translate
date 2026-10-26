# judge จากค่ายอื่น (GitHub Copilot) รอบ v4

judge ทุกตัวอ่านคำตอบชุดเดียวกัน (plugin-krap เทียบ base-hint) ด้วยเกณฑ์เดียวกับ `bench.py judge` ตัวที่ขึ้นต้นด้วย `copilot-` ตัดสินผ่าน GitHub Copilot (`tools/bench_copilot.py`) ชุดละไม่เกิน 8 ข้อ ทุกโจทย์ถูกตัดสินสองครั้งโดยสลับตำแหน่ง A/B

## สรุปทุก judge

- **สองลำดับ:** นับชนะเมื่อการตัดสินทั้งสองครั้งตรงกัน ไม่ตรงนับเสมอ
- **ลำดับแรก:** ใช้แค่การตัดสินในชุดลำดับแรกของแต่ละโจทย์ (Claude: การเรียกครั้งแรก) ตำแหน่ง A/B สุ่มไว้แล้ว อคติเรื่องตำแหน่งจึงทำให้ผลแกว่ง แต่ไม่เอียงไปฝั่งใด
- **เหตุผลลอก:** สัดส่วนโจทย์ที่เหตุผลครั้งที่สองคือเหตุผลครั้งแรกแค่สลับ A กับ B แปลว่า judge เห็นคำตัดสินเดิมของตัวเอง สองลำดับจึงไม่เป็นอิสระต่อกัน
- **เลือกตัวที่สั้นกว่า:** สัดส่วนคำตัดสินที่เลือกคำตอบที่สั้นกว่า

| judge | งานนอกสายเทค สองลำดับ | งานทีมเทค สองลำดับ | ลำดับแรก ทั้งหมด (ชนะ-แพ้-เสมอ) | sign test ลำดับแรก | สองลำดับตรงกัน | เหตุผลลอก | เลือกตัวที่สั้นกว่า |
|---|---|---|---|---|---|---|---|
| opus | 10-2-4 | 23-2-5 | 36-10-0 | p = 0.000 | 80% | 2% | 79% |
| fable | 10-4-2 | – | 11-5-0 | p = 0.210 | 88% | 0% | 69% |
| haiku | 9-3-4 | 17-4-9 | 33-12-1 | p = 0.002 | 72% | 0% | 69% |
| copilot-astra | 14-2-0 | 22-4-4 | 36-6-4 | p = 0.000 | 91% | 2% | 83% |
| copilot-gemini3.8flash | 3-7-6 | 8-7-15 | 19-27-0 | p = 0.302 | 54% | 0% | 47% |
| copilot-gemini4argon | 15-0-1 | 30-0-0 | 46-0-0 | p = 0.000 | 98% | 0% | 97% |
| copilot-gpt-5.3-codex | 10-6-0 | 16-9-5 | 27-17-2 | p = 0.174 | 89% | 0% | 60% |
| copilot-grok4.6 | 15-0-1 | 23-2-5 | 40-6-0 | p = 0.000 | 87% | 0% | 90% |
| copilot-grok4.7 | 10-1-5 | 18-2-10 | 33-10-3 | p = 0.001 | 67% | 0% | 80% |
| copilot-luna | 11-1-4 | 19-3-8 | 34-11-1 | p = 0.001 | 74% | 0% | 79% |
| copilot-sol | 11-2-3 | 24-2-4 | 37-8-1 | p = 0.000 | 85% | 0% | 85% |
| copilot-terra | 7-3-6 | 16-1-13 | 29-15-2 | p = 0.049 | 59% | 0% | 70% |

**ความยาว:** คำตอบของ plugin-krap สั้นกว่าใน 45 จาก 46 โจทย์ (ความยาวมัธยฐาน 65% ของอีกฝั่ง) judge ที่ชอบคำตอบกระชับจึงเลือก plugin เกือบทุกข้อ ผลของ plugin ส่วนหนึ่งจึงมาจากการตอบสั้นและไม่มีหมายเหตุท้ายร่าง ซึ่งเกณฑ์ตัดสินนับว่าดี ("ไม่เติมสิ่งที่ไม่ได้ขอจนเกะกะ") แต่แยกออกจากความเป็นธรรมชาติของภาษาไม่ได้

judge ที่สองลำดับเป็นอิสระต่อกัน: `copilot-astra`, `copilot-gemini3.8flash`, `copilot-gemini4argon`, `copilot-gpt-5.3-codex`, `copilot-grok4.6`, `copilot-grok4.7`, `copilot-luna`, `copilot-sol`, `copilot-terra`

## เสียงข้างมาก

| กลุ่ม judge | งานนอกสายเทค (ชนะ-แพ้-เสมอ) | งานทีมเทค (ชนะ-แพ้-เสมอ) |
|---|---|---|
| judge ค่ายอื่นทั้งหมด 9 ตัว, ลำดับแรก | 13-3-0 (p = 0.021) | 26-2-2 (p = 0.000) |
| judge ค่ายอื่นที่สองลำดับเป็นอิสระ 9 ตัว, สองลำดับ | 13-1-2 (p = 0.002) | 23-1-6 (p = 0.000) |
| Claude (opus, fable, haiku), สองลำดับ | 10-1-5 (p = 0.012) | 15-1-14 (p = 0.001) |

เสียงข้างมากคือเกินครึ่งของ judge ในกลุ่ม (เสมอนับเป็นหนึ่งเสียง) โจทย์ที่ judge ค่ายอื่นที่สองลำดับเป็นอิสระ 9 ตัว (สองลำดับ) ไม่ได้ให้ชนะ:

- `gen-academic-litreview-tr` แพ้ (plugin 0 · อีกฝั่ง 6)
- `gen-office-sales-report` ไม่มีเสียงข้างมาก (plugin 3 · อีกฝั่ง 3)
- `gen-public-fb-promo` ไม่มีเสียงข้างมาก (plugin 3 · อีกฝั่ง 4)
- `announce-maintenance` ไม่มีเสียงข้างมาก (plugin 1 · อีกฝั่ง 3)
- `line-team-dinner` ไม่มีเสียงข้างมาก (plugin 2 · อีกฝั่ง 1)
- `slides-proposal` ไม่มีเสียงข้างมาก (plugin 3 · อีกฝั่ง 0)
- `explain-cicd-manager` ไม่มีเสียงข้างมาก (plugin 2 · อีกฝั่ง 2)
- `pr-desc-upgrade` แพ้ (plugin 1 · อีกฝั่ง 7)
- `tr-readme-contrib` ไม่มีเสียงข้างมาก (plugin 4 · อีกฝั่ง 2)
- `tr-release-users` ไม่มีเสียงข้างมาก (plugin 3 · อีกฝั่ง 0)

## งานนอกสายเทค: รายละเอียดสองลำดับ

<details><summary>ตาราง judge, kappa ทุกคู่ และรายโจทย์ (จาก bench_stats.py)</summary>

- โจทย์ 16 ข้อ · รันซ้ำ 1 รอบ · judge: opus, fable, haiku, copilot-astra, copilot-gemini3.8flash, copilot-gemini4argon, copilot-gpt-5.3-codex, copilot-grok4.6, copilot-grok4.7, copilot-luna, copilot-sol, copilot-terra
- หน่วยวิเคราะห์คือโจทย์: เฉลี่ยผลทุกรอบของโจทย์เดียวกันก่อน (ชนะ +1 แพ้ −1 เสมอ 0) แล้วนับว่าโจทย์เอียงไปทางไหน

### แยกตาม judge

| judge | คำตัดสินทั้งหมด (ชนะ-แพ้-เสมอ) | โจทย์ที่เอียงไปทาง plugin-krap / base-hint / เท่ากัน | sign test (ระดับโจทย์) | ตัดสินตรงกันสองลำดับ |
|---|---|---|---|---|
| opus | 10-2-4 | 10 / 2 / 4 | p = 0.039 | 75% |
| fable | 10-4-2 | 10 / 4 / 2 | p = 0.180 | 88% |
| haiku | 9-3-4 | 9 / 3 / 4 | p = 0.146 | 75% |
| copilot-astra | 14-2-0 | 14 / 2 / 0 | p = 0.004 | 100% |
| copilot-gemini3.8flash | 3-7-6 | 3 / 7 / 6 | p = 0.344 | 62% |
| copilot-gemini4argon | 15-0-1 | 15 / 0 / 1 | p = 0.000 | 94% |
| copilot-gpt-5.3-codex | 10-6-0 | 10 / 6 / 0 | p = 0.454 | 100% |
| copilot-grok4.6 | 15-0-1 | 15 / 0 / 1 | p = 0.000 | 94% |
| copilot-grok4.7 | 10-1-5 | 10 / 1 / 5 | p = 0.012 | 69% |
| copilot-luna | 11-1-4 | 11 / 1 / 4 | p = 0.006 | 81% |
| copilot-sol | 11-2-3 | 11 / 2 / 3 | p = 0.022 | 81% |
| copilot-terra | 7-3-6 | 7 / 3 / 6 | p = 0.344 | 62% |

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
| opus – copilot-gemini3.8flash | 25% | -0.02 | 16 |
| opus – copilot-gemini4argon | 69% | 0.22 | 16 |
| opus – copilot-gpt-5.3-codex | 50% | 0.11 | 16 |
| opus – copilot-grok4.6 | 69% | 0.22 | 16 |
| opus – copilot-grok4.7 | 38% | -0.19 | 16 |
| opus – copilot-luna | 56% | 0.12 | 16 |
| opus – copilot-sol | 50% | 0.02 | 16 |
| opus – copilot-terra | 44% | 0.08 | 16 |
| fable – haiku | 44% | 0.01 | 16 |
| fable – copilot-astra | 62% | 0.11 | 16 |
| fable – copilot-gemini3.8flash | 44% | 0.23 | 16 |
| fable – copilot-gemini4argon | 62% | 0.08 | 16 |
| fable – copilot-gpt-5.3-codex | 50% | 0.03 | 16 |
| fable – copilot-grok4.6 | 62% | 0.08 | 16 |
| fable – copilot-grok4.7 | 44% | -0.01 | 16 |
| fable – copilot-luna | 44% | -0.07 | 16 |
| fable – copilot-sol | 50% | 0.03 | 16 |
| fable – copilot-terra | 56% | 0.31 | 16 |
| haiku – copilot-astra | 62% | 0.23 | 16 |
| haiku – copilot-gemini3.8flash | 38% | 0.13 | 16 |
| haiku – copilot-gemini4argon | 62% | 0.18 | 16 |
| haiku – copilot-gpt-5.3-codex | 50% | 0.14 | 16 |
| haiku – copilot-grok4.6 | 62% | 0.18 | 16 |
| haiku – copilot-grok4.7 | 50% | 0.10 | 16 |
| haiku – copilot-luna | 56% | 0.19 | 16 |
| haiku – copilot-sol | 62% | 0.31 | 16 |
| haiku – copilot-terra | 56% | 0.30 | 16 |
| copilot-astra – copilot-gemini3.8flash | 25% | 0.04 | 16 |
| copilot-astra – copilot-gemini4argon | 88% | 0.30 | 16 |
| copilot-astra – copilot-gpt-5.3-codex | 75% | 0.38 | 16 |
| copilot-astra – copilot-grok4.6 | 88% | 0.30 | 16 |
| copilot-astra – copilot-grok4.7 | 62% | 0.16 | 16 |
| copilot-astra – copilot-luna | 69% | 0.20 | 16 |
| copilot-astra – copilot-sol | 81% | 0.51 | 16 |
| copilot-astra – copilot-terra | 56% | 0.26 | 16 |
| copilot-gemini3.8flash – copilot-gemini4argon | 19% | -0.01 | 16 |
| copilot-gemini3.8flash – copilot-gpt-5.3-codex | 38% | 0.13 | 16 |
| copilot-gemini3.8flash – copilot-grok4.6 | 19% | -0.01 | 16 |
| copilot-gemini3.8flash – copilot-grok4.7 | 19% | -0.10 | 16 |
| copilot-gemini3.8flash – copilot-luna | 38% | 0.17 | 16 |
| copilot-gemini3.8flash – copilot-sol | 31% | 0.08 | 16 |
| copilot-gemini3.8flash – copilot-terra | 31% | 0.01 | 16 |
| copilot-gemini4argon – copilot-gpt-5.3-codex | 62% | 0.09 | 16 |
| copilot-gemini4argon – copilot-grok4.6 | 100% | 1.00 | 16 |
| copilot-gemini4argon – copilot-grok4.7 | 62% | 0.05 | 16 |
| copilot-gemini4argon – copilot-luna | 75% | 0.26 | 16 |
| copilot-gemini4argon – copilot-sol | 69% | 0.09 | 16 |
| copilot-gemini4argon – copilot-terra | 44% | 0.01 | 16 |
| copilot-gpt-5.3-codex – copilot-grok4.6 | 62% | 0.09 | 16 |
| copilot-gpt-5.3-codex – copilot-grok4.7 | 44% | 0.04 | 16 |
| copilot-gpt-5.3-codex – copilot-luna | 50% | 0.09 | 16 |
| copilot-gpt-5.3-codex – copilot-sol | 69% | 0.40 | 16 |
| copilot-gpt-5.3-codex – copilot-terra | 50% | 0.24 | 16 |
| copilot-grok4.6 – copilot-grok4.7 | 62% | 0.05 | 16 |
| copilot-grok4.6 – copilot-luna | 75% | 0.26 | 16 |
| copilot-grok4.6 – copilot-sol | 69% | 0.09 | 16 |
| copilot-grok4.6 – copilot-terra | 44% | 0.01 | 16 |
| copilot-grok4.7 – copilot-luna | 50% | -0.02 | 16 |
| copilot-grok4.7 – copilot-sol | 56% | 0.13 | 16 |
| copilot-grok4.7 – copilot-terra | 50% | 0.16 | 16 |
| copilot-luna – copilot-sol | 75% | 0.47 | 16 |
| copilot-luna – copilot-terra | 50% | 0.16 | 16 |
| copilot-sol – copilot-terra | 69% | 0.48 | 16 |

เสียงข้างมากของ judge ทุกตัว (16 คำตัดสินที่มีครบทุก judge): ชนะ 12 แพ้ 1 เสมอ 3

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

</details>

## งานทีมเทค: รายละเอียดสองลำดับ

<details><summary>ตาราง judge, kappa ทุกคู่ และรายโจทย์ (จาก bench_stats.py)</summary>

- โจทย์ 30 ข้อ · รันซ้ำ 1 รอบ · judge: opus, fable, haiku, copilot-astra, copilot-gemini3.8flash, copilot-gemini4argon, copilot-gpt-5.3-codex, copilot-grok4.6, copilot-grok4.7, copilot-luna, copilot-sol, copilot-terra
- หน่วยวิเคราะห์คือโจทย์: เฉลี่ยผลทุกรอบของโจทย์เดียวกันก่อน (ชนะ +1 แพ้ −1 เสมอ 0) แล้วนับว่าโจทย์เอียงไปทางไหน

### แยกตาม judge

| judge | คำตัดสินทั้งหมด (ชนะ-แพ้-เสมอ) | โจทย์ที่เอียงไปทาง plugin-krap / base-hint / เท่ากัน | sign test (ระดับโจทย์) | ตัดสินตรงกันสองลำดับ |
|---|---|---|---|---|
| opus | 23-2-5 | 23 / 2 / 5 | p = 0.000 | 83% |
| haiku | 17-4-9 | 17 / 4 / 9 | p = 0.007 | 73% |
| copilot-astra | 22-4-4 | 22 / 4 / 4 | p = 0.001 | 100% |
| copilot-gemini3.8flash | 8-7-15 | 8 / 7 / 15 | p = 1.000 | 50% |
| copilot-gemini4argon | 30-0-0 | 30 / 0 / 0 | p = 0.000 | 100% |
| copilot-gpt-5.3-codex | 16-9-5 | 16 / 9 / 5 | p = 0.230 | 90% |
| copilot-grok4.6 | 23-2-5 | 23 / 2 / 5 | p = 0.000 | 83% |
| copilot-grok4.7 | 18-2-10 | 18 / 2 / 10 | p = 0.000 | 67% |
| copilot-luna | 19-3-8 | 19 / 3 / 8 | p = 0.001 | 73% |
| copilot-sol | 24-2-4 | 24 / 2 / 4 | p = 0.000 | 87% |
| copilot-terra | 16-1-13 | 16 / 1 / 13 | p = 0.000 | 57% |

คะแนนเฉลี่ยต่อโจทย์ตาม opus (−1 = แพ้ทุกรอบ, +1 = ชนะทุกรอบ): **+0.70** · 95% bootstrap CI +0.47 ถึง +0.90

### ความนิ่งระหว่างรอบ (judge opus)

- โจทย์ที่ผลเหมือนกันทุกรอบ 0 จาก 0 · โจทย์ที่มีทั้งชนะและแพ้ในรอบต่าง ๆ 0
- รอบ 1: ชนะ 23 แพ้ 2 เสมอ 5

### judge เห็นตรงกันแค่ไหน

| คู่ judge | ตรงกัน | Cohen's kappa | จำนวนคู่ |
|---|---|---|---|
| opus – haiku | 57% | 0.14 | 30 |
| opus – copilot-astra | 70% | 0.26 | 30 |
| opus – copilot-gemini3.8flash | 33% | 0.04 | 30 |
| opus – copilot-gemini4argon | 77% | 0.00 | 30 |
| opus – copilot-gpt-5.3-codex | 50% | 0.08 | 30 |
| opus – copilot-grok4.6 | 70% | 0.21 | 30 |
| opus – copilot-grok4.7 | 60% | 0.17 | 30 |
| opus – copilot-luna | 63% | 0.21 | 30 |
| opus – copilot-sol | 70% | 0.17 | 30 |
| opus – copilot-terra | 63% | 0.29 | 30 |
| haiku – copilot-astra | 60% | 0.24 | 30 |
| haiku – copilot-gemini3.8flash | 27% | -0.10 | 30 |
| haiku – copilot-gemini4argon | 57% | 0.00 | 30 |
| haiku – copilot-gpt-5.3-codex | 50% | 0.18 | 30 |
| haiku – copilot-grok4.6 | 57% | 0.14 | 30 |
| haiku – copilot-grok4.7 | 43% | -0.03 | 30 |
| haiku – copilot-luna | 50% | 0.09 | 30 |
| haiku – copilot-sol | 53% | 0.06 | 30 |
| haiku – copilot-terra | 40% | -0.07 | 30 |
| copilot-astra – copilot-gemini3.8flash | 27% | -0.04 | 30 |
| copilot-astra – copilot-gemini4argon | 73% | 0.00 | 30 |
| copilot-astra – copilot-gpt-5.3-codex | 53% | 0.15 | 30 |
| copilot-astra – copilot-grok4.6 | 70% | 0.26 | 30 |
| copilot-astra – copilot-grok4.7 | 60% | 0.21 | 30 |
| copilot-astra – copilot-luna | 63% | 0.25 | 30 |
| copilot-astra – copilot-sol | 73% | 0.31 | 30 |
| copilot-astra – copilot-terra | 63% | 0.33 | 30 |
| copilot-gemini3.8flash – copilot-gemini4argon | 27% | 0.00 | 30 |
| copilot-gemini3.8flash – copilot-gpt-5.3-codex | 30% | 0.01 | 30 |
| copilot-gemini3.8flash – copilot-grok4.6 | 37% | 0.09 | 30 |
| copilot-gemini3.8flash – copilot-grok4.7 | 43% | 0.14 | 30 |
| copilot-gemini3.8flash – copilot-luna | 53% | 0.31 | 30 |
| copilot-gemini3.8flash – copilot-sol | 37% | 0.10 | 30 |
| copilot-gemini3.8flash – copilot-terra | 40% | 0.05 | 30 |
| copilot-gemini4argon – copilot-gpt-5.3-codex | 53% | 0.00 | 30 |
| copilot-gemini4argon – copilot-grok4.6 | 77% | 0.00 | 30 |
| copilot-gemini4argon – copilot-grok4.7 | 60% | 0.00 | 30 |
| copilot-gemini4argon – copilot-luna | 63% | 0.00 | 30 |
| copilot-gemini4argon – copilot-sol | 80% | 0.00 | 30 |
| copilot-gemini4argon – copilot-terra | 53% | 0.00 | 30 |
| copilot-gpt-5.3-codex – copilot-grok4.6 | 47% | 0.02 | 30 |
| copilot-gpt-5.3-codex – copilot-grok4.7 | 53% | 0.23 | 30 |
| copilot-gpt-5.3-codex – copilot-luna | 47% | 0.09 | 30 |
| copilot-gpt-5.3-codex – copilot-sol | 57% | 0.18 | 30 |
| copilot-gpt-5.3-codex – copilot-terra | 43% | 0.11 | 30 |
| copilot-grok4.6 – copilot-grok4.7 | 80% | 0.58 | 30 |
| copilot-grok4.6 – copilot-luna | 67% | 0.28 | 30 |
| copilot-grok4.6 – copilot-sol | 80% | 0.44 | 30 |
| copilot-grok4.6 – copilot-terra | 57% | 0.16 | 30 |
| copilot-grok4.7 – copilot-luna | 67% | 0.36 | 30 |
| copilot-grok4.7 – copilot-sol | 77% | 0.50 | 30 |
| copilot-grok4.7 – copilot-terra | 60% | 0.25 | 30 |
| copilot-luna – copilot-sol | 77% | 0.48 | 30 |
| copilot-luna – copilot-terra | 60% | 0.26 | 30 |
| copilot-sol – copilot-terra | 63% | 0.29 | 30 |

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

</details>
