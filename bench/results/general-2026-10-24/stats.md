# ความนิ่งของผล: plugin-krap เทียบ base-hint

- โจทย์ 16 ข้อ · รันซ้ำ 1 รอบ · judge: opus, fable, haiku
- หน่วยวิเคราะห์คือโจทย์: เฉลี่ยผลทุกรอบของโจทย์เดียวกันก่อน (ชนะ +1 แพ้ −1 เสมอ 0) แล้วนับว่าโจทย์เอียงไปทางไหน

## แยกตาม judge

| judge | คำตัดสินทั้งหมด (ชนะ-แพ้-เสมอ) | โจทย์ที่เอียงไปทาง plugin-krap / base-hint / เท่ากัน | sign test (ระดับโจทย์) | ตัดสินตรงกันสองลำดับ |
|---|---|---|---|---|
| opus | 10-2-4 | 10 / 2 / 4 | p = 0.039 | 75% |
| fable | 10-4-2 | 10 / 4 / 2 | p = 0.180 | 88% |
| haiku | 9-3-4 | 9 / 3 / 4 | p = 0.146 | 75% |

คะแนนเฉลี่ยต่อโจทย์ตาม opus (−1 = แพ้ทุกรอบ, +1 = ชนะทุกรอบ): **+0.50** · 95% bootstrap CI +0.12 ถึง +0.81

## ความนิ่งระหว่างรอบ (judge opus)

- โจทย์ที่ผลเหมือนกันทุกรอบ 0 จาก 0 · โจทย์ที่มีทั้งชนะและแพ้ในรอบต่าง ๆ 0
- รอบ 1: ชนะ 10 แพ้ 2 เสมอ 4

## judge เห็นตรงกันแค่ไหน

| คู่ judge | ตรงกัน | Cohen's kappa | จำนวนคู่ |
|---|---|---|---|
| opus – fable | 62% | 0.31 | 16 |
| opus – haiku | 62% | 0.33 | 16 |
| fable – haiku | 44% | 0.01 | 16 |

เสียงข้างมากของ judge ทุกตัว (16 คำตัดสินที่มีครบทุก judge): ชนะ 10 แพ้ 1 เสมอ 5

## แยกตามเกณฑ์ (judge opus ทุกรอบรวมกัน)

| เกณฑ์ | ชนะ | แพ้ | เสมอ |
|---|---|---|---|
| เป็นธรรมชาติ | 9 | 1 | 6 |
| ระดับภาษา | 3 | 1 | 12 |
| ศัพท์เทคนิค | 1 | 0 | 15 |
| ทำตามโจทย์ | 10 | 1 | 5 |

## รายโจทย์ (opus, รอบ 1)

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
