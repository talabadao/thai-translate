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

คำขอ: *"เขียนข้อความ Slack ขอให้พี่ต้น (senior) ช่วย review PR #231 ด่วน เพราะต้อง merge ก่อน code freeze บ่าย 3 วันนี้"* (Claude Code, Sonnet 5.5)

**ไม่มี thai-native**

> สวัสดีครับพี่ต้น รบกวนขอความช่วยเหลือหน่อยครับ 🙏
>
> ผมมี PR #231 ที่ต้อง merge ให้ทันก่อน code freeze บ่าย 3 โมงวันนี้ครับ รบกวนพี่ช่วย review ให้ด่วนหน่อยได้ไหมครับ
>
> ถ้าพี่สะดวก ขอเป็นภายในบ่าย 2 ครึ่งจะได้เหลือเวลาแก้ตามคอมเมนต์ก่อน merge ครับ ถ้ามีจุดไหนที่อยากให้ผมอธิบายเพิ่มหรือ walk through ให้ บอกได้เลยนะครับ ขอบคุณมากครับพี่ 🙏
>
> (+ เวอร์ชันสั้นอีกหนึ่งแบบ)

**มี thai-native**

> พี่ต้นครับ ขอรบกวนช่วยรีวิว PR #231 หน่อยครับ ต้อง merge ก่อน code freeze บ่าย 3 วันนี้ ติดตรงไหนทักผมได้เลย

<!-- BENCH:START -->
ผลทดสอบเต็มอยู่ใน [`bench/`](bench/)
<!-- BENCH:END -->

## ทำอะไรได้บ้าง

- **วิเคราะห์บริบทก่อนเขียน** ใครอ่าน ช่องทางไหน งานประเภทอะไร แล้วเลือกระดับภาษา สรรพนาม และคำลงท้ายให้เข้ากัน
- **5 ระดับภาษา** `formal` ทางการ · `business` กึ่งทางการ · `team` ภาษาทีม · `casual` กันเอง · `social` เสียงแบรนด์ เลือกเองได้หรือให้เลือกตามงาน
- **คุมศัพท์เทคนิครายคำ** คงอังกฤษ / ทับศัพท์ / ไทย (อังกฤษ) / แปลไทย จากคลังคำของทีม dev ไทยกว่า 300 คำ ทีมเพิ่มคำของตัวเองได้ใน repo
- **กฎที่มาจากงานวิจัย** ไวยากรณ์และคำเชื่อม, ทฤษฎีการแปล (Skopos, Interpretive Theory, translationese), ระดับภาษาตามหลักสูตรไทย, วัจนปฏิบัติในที่ทำงาน
- **Lint ภาษาไทย** จับภาษาแปล คำแบบ AI ระดับภาษาผิด สะกดผิด โดยไม่ต้องลงอะไรเพิ่ม (Python มาตรฐาน)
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

ใน Claude Code มี hook ตรวจไฟล์ `.md` ที่ Claude เพิ่งเขียน (ปิดได้) และ hook ตรวจข้อความก่อนโพสต์ลง Jira/Slack ผ่าน MCP (ปิดไว้เป็นค่าเริ่มต้น เปิดด้วย `/thai-native:thai-config set post_hook block-once`)

## ใช้ token เท่าไหร่

| สถานะ | สิ่งที่เข้า context |
|---|---|
| ติดตั้งแล้ว ยังไม่ได้เขียนไทย | description ของ skill เดียว (~150 token) |
| เขียนงานไทย | SKILL.md + ค่าตั้ง + ศัพท์หลัก (~3,000 token ครั้งเดียวต่อ session) + ไฟล์ของงานประเภทนั้นถ้าต้องใช้ |
| lint | เฉพาะผลตรวจ (~100–400 token) |

ภาษาไทยกิน token ราว 2 เท่าของอังกฤษเมื่อสื่อความเดียวกัน (วัดกับ Claude จริง) คำสั่งเชิงขั้นตอนใน skill จึงเขียนเป็นอังกฤษ ส่วนตัวอย่างและ checklist เป็นไทย

## หลักคิดและงานวิจัย

- [`docs/DESIGN.md`](docs/DESIGN.md) สถาปัตยกรรมและเหตุผลของการออกแบบ
- [`docs/research/`](docs/research/) งานค้นคว้า 7 ชุด: ไวยากรณ์และคำเชื่อม, ทฤษฎีการแปล, ระดับภาษาและบริบท, หลักการทำงานของ LLM กับ AI-isms ภาษาไทย, ศัพท์เทคและการทับศัพท์, สแลงและภาษาใหม่, spec ของ plugin และ prior art

## ความเป็นส่วนตัว

thai-native ไม่ส่งข้อมูลออกนอกเครื่อง script ทุกตัวใช้ Python มาตรฐาน อ่านแค่ไฟล์ในโฟลเดอร์ของ plugin และไฟล์ตั้งค่าของคุณ และไม่ได้มีไว้หลบ AI detector

## ช่วยกันพัฒนา

- เจอสำนวนแปลก ๆ เปิด issue แบบ "เจอสำนวนแปลก / ภาษาแปล"
- อยากเพิ่มหรือแก้คำศัพท์ เปิด issue แบบ "เสนอคำศัพท์" หรือส่ง PR แก้ `glossary.csv`
- รายละเอียดอยู่ใน [CONTRIBUTING.md](CONTRIBUTING.md)

## ขอบคุณ

- [chakrit/kien-thai](https://github.com/chakrit/kien-thai) งานเรื่องความเป็นธรรมชาติของร้อยแก้วไทยที่ลึกที่สุดตอนนี้ ถ้าคุณเขียนบทความหรืองานยาว ลองใช้คู่กัน
- [blader/humanizer](https://github.com/blader/humanizer) ต้นแบบการจัดกลุ่ม AI tells และการวัดผลแบบ blind
- [Boom-Vitt/claude-thai-skills](https://github.com/Boom-Vitt/claude-thai-skills) skill งานไทยเฉพาะทาง (ใบกำกับภาษี, PDPA, PromptPay) ใช้คู่กันได้
- ราชบัณฑิตยสภา, PyThaiNLP และนักวิจัยภาษาไทยที่งานของพวกเขาอยู่ใน `docs/research/`

## License

[MIT](LICENSE)
