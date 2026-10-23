<p align="center"><img src=".claude-plugin/icon.png" width="96" alt="thai-native"></p>

<h1 align="center">thai-native</h1>

<p align="center"><b>ให้ AI เขียนภาษาไทยแบบที่คนไทยในทีมเทคเขียนกันจริง</b><br>
Jira · PR review · Slack/LINE · อีเมล · สไลด์ · เอกสาร · แปลอังกฤษเป็นไทย</p>

<p align="center">
<a href="LICENSE"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
<img alt="Agent Skills" src="https://img.shields.io/badge/Agent%20Skills-compatible-6b4fbb">
<img alt="Claude Code plugin" src="https://img.shields.io/badge/Claude%20Code-plugin-d97757">
<a href="README.en.md"><img alt="English" src="https://img.shields.io/badge/README-English-lightgrey"></a>
</p>

Claude เขียนไทยถูกไวยากรณ์ แต่หลายครั้งอ่านแล้วรู้เลยว่าแปลมาหรือ AI เขียน: `ถูก…โดย` ทุกประโยค, `ตรวจสอบให้แน่ใจว่า`, เรียกเพื่อนร่วมทีมว่า `คุณ`, ใส่ `ครับ` ในสไลด์ แปล `deploy` เป็น `การปรับใช้` thai-native เป็น plugin + skill ที่แก้เรื่องพวกนี้ทั้งระดับโครงประโยค ระดับภาษา และศัพท์เทคนิค

## ก่อน / หลัง

ข้อความด้านล่างคัดมาจากผล [bench](bench/results/2026-10-23/outputs.json) ตรงตัว (Claude Code + Sonnet 5.5, โจทย์เดียวกัน) ตัดเฉพาะประโยคเกริ่นและหมายเหตุนอกตัวงานของทั้งสองฝั่งออก

**คำขอ:** *"ช่วยเขียน comment ลง Jira ticket MOB-412 ให้หน่อย บอกว่าแก้ crash ตอนเปิดกล้องบน Android 14 แล้ว สาเหตุคือไม่ได้ขอ camera permission แบบ runtime ก่อนเรียก CameraX ตอนนี้ deploy ขึ้น staging แล้ว รอ QA test ต่อ"*

<table>
<tr><th>ไม่มี thai-native</th><th>มี thai-native</th></tr>
<tr><td>

**อัปเดตสถานะ: แก้ crash ตอนเปิดกล้องบน Android 14 แล้ว**

**สาเหตุ:** แอปไม่ได้ขอ camera permission แบบ runtime ก่อนเรียก CameraX บน Android 14 จึงเกิด crash ตอนเปิดกล้อง

**การแก้ไข:** เพิ่มการขอ camera permission แบบ runtime และตรวจสอบว่าได้รับสิทธิ์แล้ว ก่อนเริ่มใช้งาน CameraX

**สถานะ:** deploy ขึ้น staging เรียบร้อยแล้ว รอ QA ทดสอบต่อ

</td><td>

```text
แก้ crash ตอนเปิดกล้องบน Android 14 แล้ว
สาเหตุ: ไม่ได้ขอ camera permission แบบ runtime ก่อนเรียก CameraX
deploy ขึ้น staging แล้ว รอ QA test ต่อ
```

</td></tr>
</table>

**คำขอ:** *"ช่วยเขียนข้อความตอบ PM ใน Slack ว่าขอไม่รับงานเพิ่ม (ทำหน้า referral) ใน sprint นี้ เพราะงานเต็มแล้วและมี bug P1 ต้องแก้ แต่เสนอว่าใส่ sprint หน้าได้"*

<table>
<tr><th>ไม่มี thai-native</th><th>มี thai-native</th></tr>
<tr><td>

สวัสดีครับพี่ ขอบคุณที่ส่งงานหน้า referral มานะครับ 🙏

ขอเรียนตามตรงว่า sprint นี้ผมขอยังไม่รับงานนี้เพิ่มครับ เพราะ 2 เหตุผลหลักๆ:
• งานใน sprint ตอนนี้เต็ม capacity แล้ว
• มี bug P1 ที่ต้องรีบแก้ก่อน ซึ่งกระทบ user โดยตรง จึงต้องให้ความสำคัญกับตัวนี้ก่อน

ถ้าฝืนรับเพิ่ม เสี่ยงที่ทั้ง bug P1 และหน้า referral จะออกมาไม่ดีหรือหลุด deadline ครับ

เลยขอเสนอว่าใส่หน้า referral ไว้ใน **sprint หน้า** แทน … (ตัดย่อ ฉบับเต็มเสนอเวอร์ชันสั้นให้อีกแบบด้วย)

</td><td>

ขอไม่รับหน้า referral ใน sprint นี้นะ งานใน sprint เต็มแล้ว และตอนนี้มีบั๊ก P1 ที่ต้องแก้ก่อน ถ้ารับเพิ่มเกรงว่าจะกระทบทั้งงานเดิมและตัวหน้า referral เอง

ขอยกไปไว้ sprint หน้าได้ไหม จะได้เริ่มตั้งแต่ต้น sprint ถ้าสะดวก ขอ sync สั้น ๆ เรื่อง scope กับ priority ก่อนเริ่ม

(ใส่ ครับ หรือ ค่ะ ท้ายข้อความได้เลย)

</td></tr>
</table>

<sub>บรรทัดสุดท้ายฝั่งขวาเกิดเพราะโจทย์ไม่ได้บอกว่าผู้เขียนใช้ครับหรือค่ะ thai-native ไม่เดาเพศ ถ้าตั้งค่า `particle` ไว้ (ตอนติดตั้งหรือ `/thai-native:thai-config`) จะใส่ให้เลย</sub>

<!-- BENCH:START -->
## ผลทดสอบ

โจทย์จริง 18 ข้อ (Jira, ticket, สไลด์, อีเมล, code review, Slack, LINE, แปล, MoM, postmortem, UX, ประกาศทางการ) รันด้วย Claude Code + Sonnet 5.5 แบบไม่มีและมี plugin ให้ Claude Opus ตัดสินแบบ blind สองรอบสลับตำแหน่ง นับชนะเมื่อสองรอบตรงกันเท่านั้น

| | ไม่มี plugin | มี thai-native |
|---|---|---|
| judge เลือก | 0 | **10** (เสมอ 8) |
| ชนะด้าน "อ่านเป็นธรรมชาติ" | 0 | **11** (เสมอ 7) |
| skill ทำงานเองโดยไม่ต้องสั่ง | – | 18/18 |
| ค่าใช้จ่ายต่อโจทย์ (single-shot) | $0.055 | $0.087 |

judge เป็น Claude เหมือนกัน จึงมีอคติได้ ใช้เป็นสัญญาณเบื้องต้นเท่านั้น รายละเอียด คำตอบทั้งหมด และเหตุผลของ judge อยู่ใน [`bench/`](bench/) ถ้าเป็นคนไทยสายเทค [ช่วยตัดสินแบบ blind](bench/README.md) ได้เลย
<!-- BENCH:END -->

## ทำอะไรได้บ้าง

- **วิเคราะห์บริบทก่อนเขียน** ใครอ่าน ช่องทางไหน งานประเภทอะไร แล้วเลือกระดับภาษา สรรพนาม และคำลงท้ายให้เข้ากัน
- **5 ระดับภาษา** `formal` ทางการ · `business` กึ่งทางการ · `team` ภาษาทีม · `casual` กันเอง · `social` เสียงแบรนด์ เลือกเองได้หรือให้เลือกตามงาน
- **คุมศัพท์เทคนิครายคำ** คงอังกฤษ / ทับศัพท์ / ไทย (อังกฤษ) / แปลไทย จากคลังคำของทีม dev ไทยกว่า 300 คำ ทีมเพิ่มคำของตัวเองได้ใน repo
- **กฎที่มาจากงานวิจัย** ไวยากรณ์และคำเชื่อม, ทฤษฎีการแปล (Skopos, Interpretive Theory, translationese), ระดับภาษาตามหลักสูตรไทย, วัจนปฏิบัติในที่ทำงาน
- **Lint ภาษาไทย** 69 กฎ จับภาษาแปล คำแบบ AI ระดับภาษาผิด สะกดผิด โดยไม่ต้องลงอะไรเพิ่ม (Python มาตรฐาน)
- **ภาษาอัปเดตได้** คลังสแลงและคำใหม่มีสถานะ trending / stable / dated เปิดรับคำใหม่ผ่าน issue
- **ประหยัด token** skill ที่ Claude เรียกเองมีตัวเดียว รายละเอียดแยกเป็นไฟล์ที่โหลดเมื่อจำเป็น คลังคำไม่เข้า context ทั้งไฟล์

## ติดตั้ง

**Claude Code**

```text
/plugin marketplace add YOUR_GITHUB_USER/thai-native
/plugin install thai-native@thai-native
```

ตอนติดตั้งจะถามค่าเริ่มต้น 4 ข้อ (ระดับภาษา, คำลงท้ายของคุณ, นโยบายศัพท์, lint หลังเขียนไฟล์) แก้ทีหลังได้ด้วย `/thai-native:thai-config`

**claude.ai / Cowork** · Customize → Plugins → Add marketplace แล้วใส่ URL ของ repo นี้ หรือดาวน์โหลด `thai-writing.zip` จากหน้า [Releases](../../releases) แล้วอัปโหลดที่ Customize → Skills

**Codex, Cursor, Gemini CLI, Copilot และ agent อื่นที่รองรับ Agent Skills**

```bash
npx skills add YOUR_GITHUB_USER/thai-native
```

**ChatGPT, Cursor rules, Copilot instructions, AGENTS.md** · ใช้ไฟล์ใน [`exports/`](exports/) (กฎแบบย่อ ไม่มี lint)

## ใช้งาน

ไม่ต้องสั่งอะไรเพิ่ม เวลาให้ Claude เขียนภาษาไทย skill `thai-writing` จะทำงานเอง คำสั่งที่เรียกเองได้:

| คำสั่ง | ทำอะไร |
|---|---|
| `/thai-native:thai-polish [ไฟล์หรือข้อความ]` | เกลาข้อความไทยให้เป็นธรรมชาติ (lint → แก้เฉพาะจุด) ไม่ใส่อะไรเลยจะเกลาข้อความล่าสุดที่ Claude เขียน |
| `/thai-native:thai-translate [ไฟล์หรือข้อความ] [สำหรับใคร]` | แปลเป็นไทยแบบวางแผนความหมายก่อน แล้วตรวจกับต้นฉบับ |
| `/thai-native:thai-config` | ดูและตั้งค่า ระดับภาษา คำลงท้าย นโยบายศัพท์ สแลง hook |
| `/thai-native:thai-term deploy` | ดูว่าคำนี้เขียนแบบไหนในแต่ละระดับ หรือเพิ่มคำของทีม |

สั่งในแชตได้ตลอด เช่น "เขียนแบบทางการ", "ใช้คำไทยทั้งหมด", "เขียนแบบกันเองได้เลย" คำสั่งในแชตชนะค่าที่ตั้งไว้เสมอ

## ตั้งค่าทั้งทีม

commit โฟลเดอร์ `.thai-native/` ไว้ใน repo ของทีม:

```text
.thai-native/
├── config.json      # {"register": "team", "term_policy": "auto"}
└── glossary.csv     # ศัพท์ของทีม ใช้ header เดียวกับ skills/thai-writing/assets/glossary.csv
```

ลำดับความสำคัญ: คำสั่งในแชต → `.thai-native/` ของ repo → `~/.config/thai-native/` ของผู้ใช้ → ค่าใน `/plugin configure` → ค่าเริ่มต้น

## Lint

```bash
python3 skills/thai-writing/scripts/thai_native.py lint --genre jira --file comment.md
python3 skills/thai-writing/scripts/thai_native.py lint --register team "ระบบถูกพัฒนาโดยทีมงานของเรา"
```

ใน Claude Code มี hook ตรวจไฟล์ `.md` และไฟล์ข้อความอื่นที่ Claude เพิ่งเขียน (ปิดด้วย `/thai-native:thai-config set file_hook off`) และ hook ตรวจข้อความก่อนโพสต์ลง Jira, Confluence, Slack, Linear หรือ Notion ผ่าน MCP (ปิดไว้เป็นค่าเริ่มต้น เปิดด้วย `/thai-native:thai-config set post_hook block-once` ถ้าเจอปัญหาชัด ๆ จะให้ Claude แก้ก่อนโพสต์หนึ่งครั้ง หรือตั้งเป็น `warn` ถ้าอยากให้แค่เตือน)

## ใช้ token เท่าไหร่

| สถานะ | สิ่งที่เข้า context |
|---|---|
| ติดตั้งแล้ว ยังไม่ได้เขียนไทย | description ของ skill เดียว (~150 token) |
| เขียนงานไทยครั้งแรกใน session | SKILL.md + ค่าตั้ง + ศัพท์หลัก ~3,300 token (โหลดครั้งเดียว อยู่ต่อทั้ง session) |
| งานเอกสาร สไลด์ ticket อีเมลถึงลูกค้า | + ไฟล์ของงานประเภทนั้น ~1,000–1,600 token |
| lint | เฉพาะผลตรวจ ~100–400 token |

ค่าใช้จ่ายที่เพิ่มจริงส่วนใหญ่ไม่ได้มาจากเนื้อหาของ skill แต่มาจากการเรียก tool เพิ่ม 1–2 รอบ (โหลด skill, อ่านไฟล์ genre) ซึ่งแต่ละรอบส่ง context เดิมซ้ำแบบ cache ใน bench ที่ถามแค่คำถามเดียวแล้วจบ ค่าใช้จ่ายต่อโจทย์เพิ่มจาก $0.055 เป็น $0.087 ใน session ยาว ๆ ส่วนนี้จ่ายครั้งเดียว

ภาษาไทยกิน token ราว 2.1 เท่าของอังกฤษเมื่อสื่อความเดียวกัน (วัดกับ Claude จริง) คำสั่งเชิงขั้นตอนใน skill จึงเขียนเป็นอังกฤษ ส่วนตัวอย่างและ checklist เป็นไทย

## หลักคิดและงานวิจัย

- [`docs/DESIGN.md`](docs/DESIGN.md) สถาปัตยกรรมและเหตุผลของการออกแบบ
- [`docs/research/`](docs/research/) งานค้นคว้า 7 ชุด: ไวยากรณ์และคำเชื่อม, ทฤษฎีการแปล, ระดับภาษาและบริบท, หลักการทำงานของ LLM กับ AI-isms ภาษาไทย, ศัพท์เทคและการทับศัพท์, สแลงและภาษาใหม่, spec ของ plugin และ prior art

## ความเป็นส่วนตัว

thai-native ไม่ส่งข้อมูลออกนอกเครื่อง script ทุกตัวใช้ Python มาตรฐาน อ่านแค่ไฟล์ในโฟลเดอร์ของ plugin ไฟล์ตั้งค่า และไฟล์ที่สั่งให้ตรวจ และไม่ได้มีไว้หลบ AI detector

## ช่วยกันพัฒนา

- เจอสำนวนแปลก ๆ เปิด issue แบบ "เจอสำนวนแปลก / ภาษาแปล"
- อยากเพิ่มหรือแก้คำศัพท์ เปิด issue แบบ "เสนอคำศัพท์" หรือส่ง PR แก้ `glossary.csv`
- รายละเอียดอยู่ใน [CONTRIBUTING.md](CONTRIBUTING.md)

## ขอบคุณ

- [chakrit/kien-thai](https://github.com/chakrit/kien-thai) งานเรื่องความเป็นธรรมชาติของร้อยแก้วไทยที่ลึกที่สุดตอนนี้ ถ้าเขียนบทความหรืองานยาว ลองใช้คู่กัน
- [blader/humanizer](https://github.com/blader/humanizer) ต้นแบบการจัดกลุ่ม AI tells และการวัดผลแบบ blind
- [Boom-Vitt/claude-thai-skills](https://github.com/Boom-Vitt/claude-thai-skills) skill งานไทยเฉพาะทาง (ใบกำกับภาษี, PDPA, PromptPay) ใช้คู่กันได้
- ราชบัณฑิตยสภา, PyThaiNLP และนักวิจัยภาษาไทยที่งานของพวกเขาอยู่ใน `docs/research/`

## สำหรับผู้ดูแล repo

ก่อนเผยแพร่ ให้ใส่ชื่อผู้ใช้ GitHub และชื่อเจ้าของแทนตัวแทนชั่วคราวในไฟล์ต่าง ๆ แล้วสร้าง exports ใหม่ (ทำแล้วลบหัวข้อนี้ได้)

```bash
python3 tools/set_owner.py <github-user> "<ชื่อ>"
python3 tools/build_exports.py
```

ไฟล์ zip ในหน้า Releases สร้างอัตโนมัติเมื่อ push tag ที่ตรงกับเวอร์ชันใน `.claude-plugin/plugin.json` (เช่น `v0.1.0`)

## License

[MIT](LICENSE)
