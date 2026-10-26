# เทคนิคและงานวิจัยเบื้องหลัง thai-native

หน้านี้อธิบายว่า thai-native ทำงานอย่างไร แต่ละส่วนมาจากงานวิจัยหรือหลักฐานอะไร อยู่ตรงไหนในโค้ด และวัดผลแล้วได้อะไร

ทุกข้อชี้ไปที่ไฟล์จริงใน repo และงานค้นคว้าต้นทางใน [`docs/research/`](research/) ซึ่งมี 10 ชุด แต่ละชุดตอบคำถามเดียว และติดป้ายระดับหลักฐานไว้ทุกข้อ ป้ายต่างกันไปตามชุด แต่แยกสามกลุ่มเหมือนกัน:
- **มีหลักฐาน:** งานวิจัย ตำรา หรือเอกสารทางการ เช่น ราชบัณฑิตยสภา ระเบียบงานสารบรรณ เอกสารของ Anthropic (ป้าย S, [หลัก], [วิจัย], [ทฤษฎี], [มาตรฐาน])
- **แนวปฏิบัติ:** สิ่งที่วงการทำกันจริง หรือหลักฐานอ่อน เช่น ตัวอย่างน้อย หรือผลจาก bench ของเราเอง (ป้าย W, [แนวปฏิบัติ], [วงการ])
- **ความเห็นของผู้วิจัย:** รวมถึงการเอาผลจากภาษาอื่นมาใช้กับภาษาไทย (ป้าย J, [ความเห็น])

ข้อที่เป็นความเห็นถือเป็นสมมติฐานที่ต้องวัดต่อ ไม่ใช่ข้อเท็จจริง ดูส่วน [หลักฐานหนักแน่นแค่ไหน](#หลักฐานหนักแน่นแค่ไหน)

## ภาพรวม: ข้อความหนึ่งข้อความผ่านอะไรบ้าง

```mermaid
flowchart TD
    U["ผู้ใช้สั่งงานภาษาไทย"] --> H["hook ก่อน Claude อ่านข้อความ<br/>ถามค่าตั้งที่ยังขาด · บอกศัพท์ตามคลังคำ"]
    H --> S["skill thai-writing<br/>อ่านบริบท → เลือกระดับภาษาและคำลงท้าย<br/>→ คิดเป็นประเด็น → เขียนไทยตรง ๆ"]
    S <--> K["ความรู้ที่โหลดเมื่อใช้<br/>14 ประเภทงาน · การ์ด 232 ใบ · คลังคำ 646 คำ"]
    S --> L["ตรวจด้วย script<br/>lint 96 กฎ · เทียบงานแปลกับต้นฉบับ"]
    L --> G{"ด่านคำตอบสุดท้าย<br/>มีจุดที่ผิดแน่ไหม"}
    G -- "มี: ขอแก้หนึ่งรอบ" --> S
    G -- "ไม่มี" --> R["ร่างพร้อมวาง"]
    R -. "ถ้าเปิด thai-learn" .-> T["เรียนจากที่ผู้ใช้แก้<br/>เก็บในเครื่อง เสนอกฎให้อนุมัติ"]
```

1. **ก่อน Claude อ่านข้อความ** (hook `UserPromptSubmit`)
   - ถ้ายังไม่ได้ตั้งค่า ให้ Claude ถามคำลงท้าย ระดับภาษา นโยบายศัพท์ และการตรวจไฟล์ก่อน
   - บอกว่าศัพท์อังกฤษในข้อความควรเขียนแบบไหนตามคลังคำ
2. **ระหว่างเขียน** (skill `thai-writing`) ทำตามขั้นตอนใน `SKILL.md`: สรุปบริบท → เลือกคำลงท้าย → คิดเป็นประเด็นแล้วเขียนไทยตรง ๆ → คุมศัพท์ → อ่านไฟล์ความรู้ของประเภทงาน → ตรวจ
3. **ค้นความรู้เมื่อต้องใช้** การ์ด 230 ใบที่มี ID ค้นด้วย BM25 บนตัวอักษรไทยสามตัว ไม่ต้องตัดคำ
4. **หลังเขียน**
   - lint ตรวจไฟล์ที่ Claude เขียน
   - เทียบงานแปลกับต้นฉบับ
   - ตัดสินว่าจะรับฉบับแก้หรือไม่
   - ด่านคำตอบสุดท้ายจับจุดที่ผิดแน่
5. **เรียนจากที่ผู้ใช้แก้** (เปิดเอง) เก็บในเครื่อง เสนอกฎส่วนตัวเมื่อเจอซ้ำพอ
6. **วัดผล** blind A/B กับ Claude ปกติ หลาย judge หลายค่าย และใบให้คะแนนสำหรับคน

## 1. คิดจากความหมาย ไม่แปลทีละคำ

ที่มา: research [02](research/02-translation-theory.md) · ใช้ใน: `SKILL.md` ขั้นที่ 1 และ 3, `references/translation.md`, การ์ด pattern 70 ใบ, `thai_check.py`

ปัญหาหลักคือ Claude เขียนไทยแล้วอ่านเหมือนแปล แม้ไม่มีต้นฉบับอังกฤษ งานวิจัยพบว่า model หลายภาษาวางแผนความหมายในพื้นที่ที่เอียงไปทางอังกฤษ thai-native จึงถือว่าการเขียนไทยทุกครั้งคือ "การแปลแฝง" แล้วใช้หลักจากทฤษฎีการแปล

- **ทิ้งรูปคำ เขียนจากความหมาย** (Interpretive Theory): SKILL.md สั่งให้จดประเด็นก่อน (ใครทำอะไร ทำไม ต่อไปทำอะไร) แล้วเขียนไทยจากประเด็นโดยตรง ไม่ร่างอังกฤษแล้วแปล
- **จุดประสงค์กำหนดวิธีเขียน** (Skopos): ขั้นแรกของทุกงานคือสรุปว่าใครอ่าน ช่องทางไหน อยากให้ผู้อ่านทำอะไร
- **สั่งว่า "เขียนให้ธรรมชาติ" เฉย ๆ ไม่ได้ผล:** งานวิจัยพบว่าคำสั่งกว้าง ๆ แทบไม่ช่วย บางกรณีภาษาแปลกลับเพิ่มเล็กน้อย (bench ของเราจึงเทียบกับ Claude ที่ได้คำสั่งแบบนี้เป็นหลัก) แต่ให้ร่างก่อนแล้วขัดเกลาอีกรอบ อัตราภาษาแปลลดจาก 43% เหลือ 25% และคำสั่งที่ชี้อาการเฉพาะได้ผลกว่า แต่แก้เกินได้ thai-native จึงใช้รายการอาการพร้อมคู่ ❌/✅ แล้วให้ lint ชี้จุด แก้เฉพาะจุดที่ถูกชี้ และมีด่านคืนย่อหน้าที่แย่ลง
- **ปัญหาโครงสร้างมากกว่าคำศัพท์ และคำศัพท์มากกว่าสำนวน:** งานวิจัยบทแปลไทยพบลำดับนี้ `translation.md` จึงวางตารางแปลงโครงสร้างอังกฤษ→ไทยก่อนตารางสำนวน และการ์ด pattern 70 ใบจับจากโครงอังกฤษในต้นฉบับ
- **ร่องรอยภาษาแปล** (interference, explicitation, normalization ตาม Toury และ Baker): เป็นที่มาของหมวด `translationese` และ `connector` ใน lint
- **ไม่หาย ไม่เติม:** ตัวเลข คำปฏิเสธ และ modality ต้องตรงต้นฉบับ เป็นที่มาของ `check-source`
- **โครงสร้างแบบไทย ศัพท์ตามทีม:** ปรับโครงประโยคให้เป็นไทย แต่ศัพท์เทคนิคตามนโยบายของทีม (ป้าย [ความเห็น])

## 2. ระดับภาษาและบริบท

ที่มา: research [03](research/03-register-context.md) · ใช้ใน: `SKILL.md` ขั้นที่ 1–2, `references/context-register.md`, `assets/presets.json`, กฎ lint หมวด register

- **กรอบระดับภาษา 5 ระดับจากตำราเรียน** แปลงเป็น 5 preset ตามงาน: `formal`, `business`, `team`, `casual`, `social` (การจับคู่ระดับในตำรากับ preset เป็นความเห็นของผู้วิจัย ไม่ใช่ห้าระดับเดียวกัน)
- **คิดบริบทก่อนเขียน:** แปลง SPEAKING model ของ Hymes เป็นคำถามสั้น ๆ ก่อนเขียน (เช่น ใครอ่าน ช่องทาง ประเภทงาน จุดประสงค์ ความเสี่ยง) และตารางปรับระดับ ±2 ขั้น เช่น ผู้อ่านเป็นคนนอกหรือเป็นข่าวร้ายขึ้นหนึ่งขั้น
- **คำลงท้ายผูกกับเพศ:** ห้ามเดาจากชื่อ ถามครั้งเดียวแล้วบันทึก ถ้ายังไม่รู้ให้สุภาพด้วยคำอื่น (กฎ `RG01`, `RG02`, `RG13`, `RG17` และคำถามค่าตั้งของ hook)
- **ค่ะ/คะ ผิดบ่อยที่สุดหลัง นะ:** งานวิจัยการแปรของ คะ/ค่ะ ในภาษาเขียนเป็นที่มาของ `RG03`–`RG05` และด่านคำตอบสุดท้าย
- **แชตใส่คำลงท้ายครั้งเดียว สไลด์และ UI ไม่ใส่** (`RG12`, `RG06`, ป้าย [ความเห็น + วงการ])
- **ขอโทษให้พอดีกับความผิด ปฏิเสธพร้อมเหตุผลและทางเลือก:** จากงานวิจัยการขอโทษและการปฏิเสธในภาษาไทย ทำเป็นบันได 0–4 ขั้นและแม่แบบการปฏิเสธ
- **ไม่ต้องใส่สรรพนามทุกประโยค และ you ไม่ใช่ คุณ เสมอ:** เลือกคำเรียกตามอาวุโส ความสนิท แล้วค่อยเพศ (`RG11` จับ คุณ ที่ถี่เกิน)
- **หนังสือราชการ** อิงระเบียบสำนักนายกรัฐมนตรีว่าด้วยงานสารบรรณ พ.ศ. 2526

## 3. ไวยากรณ์ คำเชื่อม และอักขรวิธี

ที่มา: research [01](research/01-thai-grammar-cohesion.md) · ใช้ใน: กฎหลักใน `SKILL.md`, `references/grammar-cohesion.md`, `references/mechanics.md`, กฎ lint หมวด translationese, connector, mechanics, spelling

- **`ถูก` ใช้กับเรื่องไม่ดี:** ประโยคกรรมด้วย `ถูก` หรือ `ได้รับการ…` กับเรื่องกลาง ๆ อ่านเหมือนแปล (งานวิจัยการหลีกเลี่ยงประโยคกรรม ถูก ในงานแปล) → กฎหลักข้อ 1, lint `TR01`–`TR03`
- **ตัดกริยาเปล่าและนามซ้อน:** `ทำการ`, `มีการ`, `ดำเนินการ` และ `การ/ความ` ซ้อนกัน (เอกสารข้อบกพร่องในการเขียนของสถาบันภาษาไทยสิรินธร จุฬาฯ) → `TR04`–`TR06`
- **ละประธานที่รู้แล้ว:** ภาษาไทยละประธานได้ และ it ที่ไม่มีความหมายไม่ต้องแปลเป็น มัน (งานวิจัย zero anaphor ในการแปลอังกฤษ–ไทย) → `TR12`
- **คำเชื่อมไม่ต้องมีทุกประโยค:** งานวิเคราะห์โครงสร้างวาทกรรมภาษาไทยพบว่าตัวบ่งชี้ความสัมพันธ์หายไปบ่อย และระบบยังจำแนกความสัมพันธ์ได้แม่นราว 82% โดยไม่ดูตัวบ่งชี้ ผู้อ่านไทยอนุมานจากลำดับความได้เอง → งบคำเชื่อมต่อย่อหน้าตามช่องทาง (`CN01`, `CN03`) และ `ซึ่ง` ที่ถี่เกิน (`TR09`, `TR10`) ตัวเลขงบเป็นความเห็นของผู้วิจัย
- **อักขรวิธีคำลงท้าย:** `นะคะ` ไม่ใช่ `นะค่ะ` ไม้ตรีและไม้จัตวาใช้กับอักษรกลางเท่านั้น → `RG03`–`RG05`, `SP04`
- **เว้นวรรค เครื่องหมาย ตัวเลข การสะกด** ตามหลักราชบัณฑิตยสภา → `mechanics.md`, `MC02`–`MC08`, `SP01`–`SP03` แก้อัตโนมัติเฉพาะคำสะกดผิดที่ปลอดภัย

## 4. "ภาษา AI" และสิ่งที่คุมสไตล์ของ LLM ได้จริง

ที่มา: research [04](research/04-llm-principles-ai-isms.md) · ใช้ใน: โครงของ `SKILL.md`, `references/ai-isms.md`, กฎ lint หมวด ai-ism

- **ปัญหาหลักคือโครงประโยค ไม่ใช่คำศัพท์** (ป้าย S): กฎหลัก 4 ข้อแรกใน SKILL.md จึงแก้โครงสร้างทั้งหมด
- **ตัวอย่างคุมสไตล์ได้ดีกว่าคำอธิบาย 3–5 ตัวอย่างที่หลากหลายก็พอ** (เอกสาร Anthropic และงานวิจัย few-shot): SKILL.md มีคู่ ❌/✅ 3 คู่ต่างประเภทงาน ไฟล์ประเภทงานมีเพิ่มไฟล์ละ 1–4 คู่
- **บอกสิ่งที่ให้ทำพร้อมเหตุผล ดีกว่ารายการคำห้าม:** กฎใน SKILL.md เขียนแบบ "ทำแบบนี้ เพราะ…" ส่วนรายการคำห้ามยาว ๆ อยู่ใน lint 94 กฎที่รันนอก context
- **ภาษาของ prompt แบบผสม:** ขั้นตอนเป็นอังกฤษ เสียง ตัวอย่าง และ checklist เป็นไทย เพราะภาษาไทยใช้ token ราว 2.1 เท่า (ป้าย W)
- **ตรวจตัวเองให้สั้น:** checklist ไม่เกิน 6 ข้อ แล้วใช้ lint ที่ตัดสินแน่นอนกับงานที่ยาวกว่า ~300 ตัวอักษร ไม่สั่ง "ตรวจทุกอย่าง" ซึ่งทำให้แก้เกิน
- **ใช้ format ตามประเภทงาน แทนการห้าม format:** `AI14` จับ format หนักเกินในงานที่ไม่ควรมี
- **แคตตาล็อกภาษา AI ภาษาไทย** (ปิดแบบ chatbot, เปิดด้วย นี่คือ…, buzzword): ส่วนใหญ่ติดป้าย J เพราะได้จากการเทียบรายการภาษาอังกฤษและงานวิจัยการแปล ต้องให้คนไทยตรวจ → `AI01`–`AI19`

## 5. ศัพท์เทคนิค: นโยบายรายคำ

ที่มา: research [05](research/05-tech-vocabulary.md) · ใช้ใน: `assets/glossary.csv` (644 คำ), `references/vocabulary.md`, กฎ `TM`, `SP02`–`SP03`

- **dev ไทยปนอังกฤษเป็นเรื่องปกติ:** ความผิดที่พบบ่อยของ Claude คือแปลคำที่ทีมไม่แปล (deploy → การปรับใช้, PR → คำขอดึง) คลังคำจึงมีนโยบายรายคำ 4 แบบ: คงอังกฤษ (`keep_en`), ทับศัพท์ (`translit`), ไทย (อังกฤษ) (`th_en`), แปลไทย (`translate`) และคอลัมน์คำที่ควรเลี่ยง (`TM02`, `TM03`)
- **ลำดับการตัดสินคำที่ไม่อยู่ในคลัง:** ชื่อบนหน้าจอหรือในโค้ด → มีคำไทยทั่วไปอยู่แล้ว → ศัพท์ทีมคงอังกฤษ → คำยืมที่กลมกลืนแล้วทับศัพท์ → ไทย (อังกฤษ) ครั้งแรกในงานทางการ → คำไทยมาตรฐานของ UI → ศัพท์บัญญัติไม่ใช่ค่าเริ่มต้น
- **นโยบายเปลี่ยนตามระดับภาษา:** มีคอลัมน์ `formal_policy` และ `casual_policy` แยก เช่น comment คงอังกฤษในทีม แต่เป็น ความคิดเห็น (comment) ในเอกสารทางการ
- **ทับศัพท์ตามหลักราชบัณฑิตยสภา:** อีเมล, ลิงก์, อัปเดต (`SP02` เตือนเมื่อสะกดผิดหลัก, `SP03` แจ้งเมื่อต่างจากหลักแต่คนใช้มาก เช่น แชท) คำที่ยังไม่ได้เทียบกับฐานข้อมูลของราชบัณฑิตฯ โดยตรงมีเครื่องหมายกำกับ
- **กติกาการเขียนปนอังกฤษ:** เว้นวรรครอบคำอังกฤษ ไม่เติม -s ไม่ผันกริยาอังกฤษ ไม่ใส่ `ทำการ` หน้าคำอังกฤษ และเขียนคำเดียวกันแบบเดียวทั้งเอกสาร (hook เตือนเรื่องนี้เมื่อข้อความยาว ≥ 1,500 ตัวอักษร)

**การส่งศัพท์ให้ Claude** (research [08](research/08-retrieval-indexing.md) §2): งานวิจัยเรื่องการบังคับศัพท์ใน MT พบว่าบอกคำแปลของคำที่อยู่ในข้อความจริงช่วยได้ดีกว่าแปะคลังคำทั้งไฟล์ hook จึงหาเฉพาะคำในข้อความ (รูปผันอย่าง pushes, rolled back สร้างจากฝั่งคลังคำ ไม่ stem ข้อความผู้ใช้) ส่งไม่เกิน 40 คำ มัธยฐานราว 140 token

## 6. สแลงและภาษาปัจจุบัน

ที่มา: research [06](research/06-slang-modern-thai.md)

- **คำมีอายุ:** `assets/slang.csv` 344 คำ มีสถานะ trending / stable / dated ปีที่เริ่มใช้ ระดับเสี่ยง (none / caution / blocked) และหลักฐาน (วันที่ + URL) `check-data` ตรวจ schema และค่าที่อนุญาต
- **ปิดไว้เป็นค่าเริ่มต้น:** ใช้สแลงเฉพาะระดับกันเองหรือโซเชียลเมื่อเปิดเอง และไม่ใช้คำที่ dated หรือ blocked
- **ไม่คัดลอกเนื้อหาที่มีลิขสิทธิ์:** ความหมายและตัวอย่างเขียนเอง เก็บแค่ลิงก์และวันที่ของแหล่ง
- **การปนอังกฤษ:** โครงประโยคไทย แทรกคำอังกฤษทีละคำ ไม่ผันรูปอังกฤษ (กฎ `TR19` จับ bugs, deployed) เว้นวรรคระหว่างไทยกับอังกฤษ (`MC02`)
- ข้อมูลคำฮิตอ้างจากสื่อที่ใช้ข้อมูล Wisesight และงานวิจัยการสลับภาษาใน TCI

## 7. Index และการ์ดความรู้

ที่มา: research [08](research/08-retrieval-indexing.md) · โค้ด: `skills/thai-writing/scripts/thai_index.py`

**ปัญหาที่วัดเจอก่อน:** Claude แทบไม่ไปค้นความรู้เอง ใน bench 30 โจทย์ สั่งค้นศัพท์ 0 ครั้ง ไม่เปิดไฟล์งานแปลในงานแปลเลย และเปิดไฟล์ประเภทงานแค่ 4 จากราว 10 งานที่ควรเปิด ความรู้จึงต้องเป็นชิ้นเล็กที่ส่งถึงมือได้ง่าย

- **การ์ดที่มี ID:** `assets/cards.jsonl` 230 ใบ (lint 94, pattern งานแปล 70, ตัวอย่าง 48, core ของแต่ละประเภทงาน 15, ระดับภาษา 3) สร้างจากช่วง `<!-- card: … -->` ใน `references/` และจาก `patterns.json` ด้วย `tools/build_cards.py` เนื้อหาจึงมีที่เดียว CI ตรวจว่าการ์ดไม่ล้าสมัย
- **งบต่อใบ:** core ≤ 500 token, pattern/lint/register ≤ 150, ตัวอย่าง ≤ 350
- **ค้นโดยไม่ตัดคำ:** ภาษาไทยไม่มีช่องว่างระหว่างคำ ตัวตัดคำต้องใช้ dependency งานวิจัยพบว่า character n-gram ใช้แทนตัวตัดคำได้ดีในภาษาที่ไม่มีตัวตัดคำ thai-native จึงใช้
  - normalize: Unicode NFC, ตัด zero-width, รวม `ํา` เป็น `ำ`, ตัวพิมพ์เล็ก
  - token: ไทยเป็นชุดตัวอักษรต่อเนื่องทีละ 3 ตัว (ช่วงที่สั้นกว่าเก็บทั้งคำ), อังกฤษและตัวเลขเป็นคำ
  - คะแนน: BM25 (k1 = 1.2, b = 0.5) ตัด n-gram ที่พบบ่อยเกิน 5% ของเอกสารเฉพาะคำค้นยาว
  - รวมผลจาก 3 ชั้น: ID ตรงตัวมาก่อน แล้วรวม trigger regex กับ BM25 ด้วย reciprocal rank fusion (k = 60)
  - ไม่มีไฟล์ index สร้างในหน่วยความจำทุกครั้ง ราว 13 ms
- **pattern ตามโครงต้นฉบับ:** งานแปลที่มีต้นฉบับอังกฤษ ≥ 200 ตัวอักษร หาโครงอังกฤษที่มักกลายเป็นภาษาแปล (`, which`, passive, `make sure`) แล้วส่งการ์ดวิธีเขียนไทยไม่เกิน 8 ใบ เรียงตามลำดับในต้นฉบับ (แนวคิดจาก Chain-of-Dictionary)
- **feedback ตามอาการ:** lint hook แนบคู่ ❌/✅ ของกฎที่เจอไม่เกิน 3 กฎ ตรงจุดกว่าการเดาความรู้จากคำขอ
- **ทดลองแล้วปิด:** การดันการ์ดของประเภทงานเข้าไปกับทุกข้อความ (`prompt_cards`) A/B 30 โจทย์ 3 judge ได้ 8–8 เสมอ 14 คือไม่ต่าง จึงปิดไว้ ส่วน arm การ์ดสุ่มงบเท่ากันมีไว้เป็นกลุ่มควบคุม

## 8. Lint

ที่มา: research [01](research/01-thai-grammar-cohesion.md), [04](research/04-llm-principles-ai-isms.md), [09](research/09-nlp-quality-techniques.md) §5 · ข้อมูล: `assets/patterns.json` · บันทึก: [`lint-calibration.md`](lint-calibration.md)

- **94 กฎ** 7 หมวด: ภาษาแปล, ภาษา AI, คำเชื่อม, ระดับภาษา, ศัพท์, เครื่องหมายและการเว้นวรรค, การสะกด
- **ระดับ:** `error` ผิดแน่ · `warn` น่าจะเป็นภาษาแปลหรือภาษา AI · `info` ข้อสังเกต hook ไม่แสดง info
- **บทเรียนจาก LanguageTool และ Vale:** ทุกกฎมีตัวอย่างผิด (`bad`) และถูก (`good`) ที่ CI ตรวจว่าจับถูกและไม่จับผิด กฎความสม่ำเสมอของศัพท์ทำแบบ `consistency` ของ Vale
- **แม่นก่อนครอบคลุม:** ถ้า lint จับผิด Claude จะแก้ประโยคที่ดีอยู่แล้วจนแย่ลง ตอน calibrate (69 กฎ รุ่น 0.1.x)
  - ตัวอย่างที่ถูก 880 ชิ้นจาก research: error 0, warn 3 (ทั้ง 3 อยู่ในคำอธิบาย ไม่ใช่ตัวอย่าง)
  - คำตอบ Claude ที่ไม่มี plugin 18 ข้อ: warn 26 ทุกจุดเป็นปัญหาจริง
  - recall บนตัวอย่างผิด 626 ชิ้นคือ 39% ส่วนที่จับไม่ได้ส่วนใหญ่เป็นวัจนปฏิบัติ ซึ่ง regex ตัดสินไม่ได้ ให้ checklist ใน SKILL.md ดูแลแทน
- **ภาษาไทยไม่มีช่องว่างระหว่างคำ:** regex จึงจับในคำได้ (`ราคาถูก`, `วันทำการ`, `ขอบคุณ`) ทุกกฎจึงมี lookbehind/lookahead และตัวอย่างที่ "เกือบตรง" อย่างน้อย 2 ตัว
- **ไม่ใช้ตัวจัดอันดับ:** lint ใช้คัดของแย่ออก ไม่ได้ใช้เลือกร่างที่ดีที่สุดจากหลายร่าง (ดู "สิ่งที่ไม่ใช้")

## 9. ด่านตรวจ

ที่มา: research [09](research/09-nlp-quality-techniques.md) §1–3 · โค้ด: `thai_check.py`, `thai_gate.py`

แต่ละด่านเลือกเฉพาะสิ่งที่ script ตัดสินได้แน่นอน ส่วนที่ต้องใช้วิจารณญาณให้ Claude ตัดสิน

- **เทียบงานแปลกับต้นฉบับ** (`check-source`): ตัวเลข, code, URL, placeholder, @mention, เลข ticket, โครง Markdown, คำปฏิเสธ, modality (might → อาจ, should → ควร, must → ต้อง), ความยาวที่ผิดสัดส่วน (นอกช่วง 0.5–1.8 เท่า) และศัพท์คำเดียวกันที่เขียนสองแบบ
- **รับหรือไม่รับฉบับแก้** (`compare`): งานวิจัยพบว่าให้ LLM ขัดเกลาซ้ำช่วยให้ลื่นขึ้น แต่ความหมายเพี้ยนได้ thai-native จึงขัดเกลารอบเดียว แล้วเทียบทีละย่อหน้า ย่อหน้าที่ตัวเลขหรือคำปฏิเสธหาย lint แย่ลง หรือไม่มีจุดถูกชี้แต่แก้เกิน 35% จะคืนเป็นข้อความเดิม ส่วนย่อหน้าที่แก้เยอะแต่จุดที่ถูกชี้ไม่ลด ให้ตรวจความหมายเอง
- **ด่านคำตอบสุดท้าย** (Stop hook): จับเฉพาะจุดที่ผิดในทุกบริบท (ครับ/ค่ะ แบบมีทับ, `นะค่ะ`, คำถามลงท้าย `ค่ะ`, ไม้ตรีบนอักษรต่ำ, ลายเซ็น Generated with Claude Code ในร่างที่ผู้ใช้เอาไปวาง) ขอแก้ไม่เกินครั้งเดียวต่อคำตอบ 3 ครั้งต่อ session ไม่เคยใช้คำเตือนเชิงสไตล์ เพราะถ้าจับผิด ผู้ใช้เสียคำตอบเพิ่มหนึ่งรอบ ลองย้อนกับคำตอบเก่าใน bench ทุกครั้งที่ด่านทำงานเป็นจุดผิดจริง

## 10. เรียนจากที่ผู้ใช้แก้

ที่มา: research [10](research/10-evaluation-learning-loops.md) (แนวคิดจาก CIPHER, PROSE, ExpeL) · โค้ด: `thai_learn.py`

- ปิดไว้เป็นค่าเริ่มต้น ข้อมูลอยู่ในเครื่องเท่านั้น (มี test ตรวจว่า module ไม่ import ตัวต่อเน็ต)
- เทียบร่างของ Claude กับฉบับที่ผู้ใช้แก้ แยกเป็นศัพท์ วลีที่ลบหรือแทน และคำลงท้าย
- เสนอเป็นกฎเมื่อเจอใน ≥ 3 เอกสาร ใน ≥ 2 วัน และขอบล่างของ Wilson interval (z = 1.645) ≥ 0.5 กฎส่วนตัวไม่เกิน 40 ข้อ ทุกข้อต้องกดยอมรับเอง
- กฎ lint ที่ผู้ใช้ไม่ยอมรับซ้ำ ๆ (≥ 10 ครั้ง และขอบบนอัตรายอมรับ < 0.3) ถูกเสนอให้ทบทวน
- สำเนาร่างเก็บ 30 วัน คู่ร่าง/ฉบับแก้เก็บ 60 วัน

## 11. การวัดผล

ที่มา: research [10](research/10-evaluation-learning-loops.md) · โค้ด: `tools/bench*.py` · ผล: [`bench/`](../bench/)

- **blind แบบจับคู่:** judge เห็นคำตอบ A และ B โดยไม่รู้ที่มา ตัดสินสองครั้งสลับตำแหน่ง นับชนะเมื่อสองครั้งตรงกัน (LLM judge มีอคติเรื่องตำแหน่ง)
- **ห้ามให้คะแนนเพราะยาวกว่า:** judge ชอบคำตอบยาวและ format เยอะ เกณฑ์จึงสั่งไว้ตรง ๆ และรายงานความยาวคำตอบประกอบ
- **กลุ่มควบคุมที่ยุติธรรม:** เทียบกับ Claude ที่สั่งหนึ่งประโยคว่า "เขียนไทยให้ธรรมชาติ" (`base-hint`) ไม่ใช่แค่ Claude เปล่า เพื่อแยกผลของ plugin ออกจากการแค่บอกให้ใส่ใจ
- **หลาย judge หลายค่าย:** Opus, Fable, Haiku และ model ค่ายอื่น 9 ตัวผ่าน GitHub Copilot (OpenAI 5, Google 2, xAI 2 · `tools/bench_copilot.py`) แล้วรายงานว่าเห็นตรงกันแค่ไหน (Cohen's kappa) งานวิจัยพบว่า judge ภาษาอื่นนอกจากอังกฤษนิ่งน้อยกว่า และคณะ judge หลายตัวเชื่อได้กว่าตัวเดียว ผล: เสียงข้างมากของค่ายอื่นให้ชนะ 13–1 (นอกสายเทค) และ 23–1 (ทีมเทค) ทิศทางเดียวกับ Claude ([รายงาน](../bench/results/copilot-judge/README.md))
- **ตรวจว่าสองลำดับเป็นอิสระจริง:** ถ้าเหตุผลของการตัดสินครั้งที่สองคือครั้งแรกแค่สลับ A กับ B แปลว่า judge เห็นคำตัดสินเดิม (เกิดกับ 6 ใน 9 ตัวในรอบแรกที่ตัดสินหลายชุดในแชตเดียว จึงตัดสินใหม่ใน session แยก) `import` เตือนเมื่อเจอ และ `cli` เรียก Copilot CLI ใน session ใหม่ทุกครั้งเพื่อกันปัญหานี้
- **ความยาวเป็นตัวแปรกวน:** คำตอบของ plugin สั้นกว่าใน 45 จาก 46 โจทย์ และ judge เกือบทุกตัวเลือกคำตอบที่สั้นกว่า 60–98% ของครั้ง รายงานจึงแสดงอัตรานี้ของทุก judge ไว้คู่กับผลชนะ
- **held-out กัน overfit:** โจทย์ที่ใช้ตัดสินใจว่าจะแก้อะไรผูกกับการตัดสินใจนั้นไปแล้ว คะแนนบนชุดนั้นจึงขึ้นได้โดยที่ความเก่งจริงไม่ขึ้น (Dwork et al. 2015, The reusable holdout) ก่อนแก้แต่ละรอบจึงเขียนโจทย์ held-out 12 ข้อ ไม่อ่านคำตอบรายข้อระหว่างปรับ และเลิกใช้ชุดที่ถูกเปิดอ่านแล้ว (`bench/tasks-heldout.json` ถูกอ่านตอนวิเคราะห์รอบ v5 จึงเขียน `tasks-heldout2.json` แทน) ผล: held-out 24 ข้อ Claude 3 ตัวให้ชนะ 15–3 และค่ายอื่น 9 ตัว 17–1 ใกล้เคียงโจทย์เดิม ([รายงาน](../bench/results/rounds-v4-v6.md))
- **เทียบรอบโดยคุมฝั่งเทียบ:** ทุกรอบใช้คำตอบ `base-hint` ชุดเดิม และเทียบรายโจทย์ด้วย judge ชุดเดียวกัน (`bench_rounds.py`) แต่คำตอบ plugin สุ่มใหม่ทุกรอบ ผลรายโจทย์จึงพลิกเองได้ ต้องดูผลรวมและ sign test (0.3.0 → v6: ดีขึ้น 8 แย่ลง 10 ไม่ต่างอย่างมีนัยสำคัญ)
- **สถิติ:** หน่วยวิเคราะห์คือโจทย์ (เฉลี่ยทุกรอบของโจทย์เดียวกันก่อน), sign test แบบ exact, Wilson CI, bootstrap CI ระดับโจทย์ และนับโจทย์ที่ผลพลิกระหว่างรอบ
- **ตัวชี้วัดที่ script วัดได้แน่นอน:** lint ต่อ 1,000 ตัวอักษรไทย, ศัพท์ตรงคลังคำ, คำลงท้ายแบบมีทับ, หมายเหตุท้ายร่าง, placeholder (`bench_checks.py`) และความเพี้ยนจากต้นไปท้ายของข้อความยาว (`bench_long.py`)
- **คนตัดสินคือมาตรฐานสูงสุด:** ใบให้คะแนนแบบ Error Span Annotation ย่อ (ขีดช่วงที่ "คนไทยไม่เขียนแบบนี้" แล้วเลือก 1/2/=) ยังรอคนไทยช่วยตัดสิน
- **จำนวนตัวอย่าง:** ถ้าจะพิสูจน์การปรับรอบเล็กที่อัตราชนะ 65% ต้องมีคู่ที่ตัดสินได้ราว 90 คู่ การปรับรอบเล็กจึงดูตัวชี้วัดที่ script วัดเป็นหลัก
- **ข้อเท็จจริงในไฟล์ความรู้:** ไฟล์ประเภทงานใหม่ทั้ง 6 ไฟล์ของ 0.3.0 ให้ agent ที่ไม่ได้เขียนตรวจข้อเท็จจริง แก้ไป 13 จุด

## 12. รูปแบบ plugin และต้นทุน token

ที่มา: research [07](research/07-platform-spec-prior-art.md) และการวัดใน [DESIGN §4](DESIGN.md)

- **ภาษาไทยแพงกว่า:** เนื้อหาเดียวกันใช้ token ราว 2.1 เท่าของอังกฤษ (วัดกับ Claude) คำสั่งเชิงขั้นตอนใน skill จึงเป็นอังกฤษ ส่วนตัวอย่างและ checklist เป็นไทย
- **skill ที่ Claude เรียกเองมีตัวเดียว:** description ของทุก skill อยู่ใน context ตลอด จึงรวมทุกประเภทงานไว้ใน `thai-writing` แล้วแยกรายละเอียดเป็นไฟล์ที่โหลดเมื่อใช้ (progressive disclosure ตาม Agent Skills spec) `check_skills.py` คุมงบ SKILL.md ไม่เกิน 3,600 token
- **งานที่ตัดสินแน่นอนได้ให้ script ทำ:** คลังคำ lint config อยู่ใน Python มาตรฐาน ไม่มี dependency ไม่ต่อเน็ต
- **ใช้กับ AI ตัวอื่น:** `SKILL.md` เป็นต้นฉบับเดียว แล้ว build เป็นกฎย่อสำหรับ AGENTS.md, Cursor, Copilot และ ChatGPT
- **งานที่มีอยู่แล้ว:** ศึกษา [kien-thai](https://github.com/chakrit/kien-thai) (ความเป็นธรรมชาติของร้อยแก้วไทย) และ [humanizer](https://github.com/blader/humanizer) (การจัดกลุ่ม AI tells และการวัดแบบ blind) แล้ววาง thai-native ไว้ที่งานเขียนในที่ทำงานและการคุมศัพท์รายคำ

## หลักฐานหนักแน่นแค่ไหน

**ส่วนที่มีหลักฐานหนักแน่น**
- ภาษาแปลเป็นปัญหาโครงสร้างมากกว่าคำศัพท์ (งานวิจัยบทแปลไทย 2547 และ Li et al. 2025)
- `ถูก` กับเรื่องกลาง ๆ เป็นร่องรอยภาษาแปล (วิทยานิพนธ์จุฬาฯ เรื่องการหลีกเลี่ยงประโยคกรรม ถูก)
- ข้อผิดพลาด คะ/ค่ะ และหลักอักขรวิธี (งานวิจัยการแปรของ คะ/ค่ะ และหลักราชบัณฑิตยสภา)
- หลักการเขียน prompt และ skill (เอกสารของ Anthropic)
- อคติของ LLM judge เรื่องตำแหน่งและความยาว (Zheng et al. 2023, Wang et al. 2023)

**ส่วนที่เป็นแนวปฏิบัติหรือความเห็น** ต้องให้คนไทยตัดสินต่อ
- งบคำเชื่อมต่อย่อหน้า และความถี่ของคำลงท้าย
- ระดับภาษาเริ่มต้นของแต่ละประเภทงาน
- แคตตาล็อกภาษา AI ภาษาไทย

**ข้อจำกัดของการค้นคว้า** (บันทึกไว้ในไฟล์ research แต่ละชุด)
- research 01, 03 และ 04 ใช้โควตาค้นเว็บหมดระหว่างทำ (ราว 30–34 ครั้ง) หัวข้อที่ค้นไม่ครบติดป้ายความเห็นไว้
- ฐานข้อมูลคำทับศัพท์และศัพท์บัญญัติของราชบัณฑิตยสภาไม่ให้โปรแกรมเข้าอ่าน ตัวสะกดในคลังคำจึงมาจากแหล่งรองที่อ้างราชบัณฑิตฯ คำที่ยังไม่ได้ตรวจกับฐานข้อมูลโดยตรงมีเครื่องหมายกำกับ
- ทฤษฎีการแปลบางตัวและตำราแปลไทยบางเล่มอ่านผ่านแหล่งรอง
- งานวิจัยเรื่องสรรพนามสำรวจนักศึกษา ไม่ใช่คนทำงานสายเทค

ส่วนที่วัดได้จริงอยู่ใน [`bench/`](../bench/) (ผลชนะ แพ้ เสมอ และตัวชี้วัดที่ script วัด) และ [`lint-calibration.md`](lint-calibration.md) (ความแม่นของ lint)

## สิ่งที่พิจารณาแล้วไม่ใช้

| เทคนิค | เหตุผลที่ไม่ใช้ |
|---|---|
| ดันการ์ดเข้า context ทุกข้อความ | A/B 30 โจทย์ไม่ต่าง (8–8 เสมอ 14) แต่เพิ่ม token มัธยฐาน ~590 |
| embeddings, ตัวตัดคำ (PyThaiNLP, AttaCut), ไฟล์ index | ต้องมี dependency และไฟล์ใหญ่ ส่วน BM25 บน 3-gram เร็วพอและไม่ต้องติดตั้งอะไร |
| สร้างหลายร่างแล้วเลือก (best-of-N, MBR, QE reranking) | แพงราว 8 เท่าที่ N = 20 และตัวชี้วัดที่ใช้เลือกมีอคติ (metric bias) |
| COMET หรือ perplexity วัดคุณภาพ | ต้องใช้ PyTorch และชุดข้อมูล MEET-MR พบว่า COMET-kiwi ไม่จับความเป็นธรรมชาติของภาษาไทย |
| ขัดเกลาซ้ำหลายรอบ | ลื่นขึ้นแต่ความหมายเพี้ยน จึงขัดเกลารอบเดียวและมีด่าน `compare` |
| lint ที่ตัดสินวัจนปฏิบัติ | regex ตัดสินไม่ได้ ให้ checklist และ Claude ดูแล |
| export เป็น Custom GPT หรือ Gem | กำลังถูกยกเลิก |

## ข้อจำกัดที่รู้อยู่

- plugin เปลี่ยนแค่คำสั่ง ตัวอย่าง และด่านตรวจ ไม่ได้เพิ่มความรู้ภาษาไทยให้ model ผลจึงขึ้นกับรุ่นของ model
- กฎหลายข้อมาจากตำรา ครูภาษาไทย และความเห็นของผู้วิจัย (ป้าย J) ต้องยืนยันด้วยคนไทยตัดสิน
- judge ส่วนใหญ่ยังเป็น Claude และ plugin ถูกปรับตามความเห็นของ Claude ผลจาก judge ค่ายอื่นและจากคนจึงสำคัญ
- รายการเต็มอยู่ใน [DESIGN §13](DESIGN.md)

## แหล่งอ้างอิงหลัก

รายการด้านล่างคัดลอกจากรายการอ้างอิงท้ายไฟล์ research แต่ละชุด ลิงก์เป็นของช่วงที่ค้นคว้า รายการเต็มอยู่ท้ายไฟล์ research นั้น

**ไวยากรณ์ คำเชื่อม อักขรวิธี** ([research 01](research/01-thai-grammar-cohesion.md))
- ปฤณา มโนมัยวิบูลย์ (2547), การหลีกเลี่ยงประโยคกรรม "ถูก" ในงานแปล, จุฬาฯ: https://cuir.car.chula.ac.th/bitstream/123456789/2717/3/Preena.pdf
- Pathanasin & Aroonmanakun (2014), Centering Theory analysis of subject zero anaphor in English–Thai translation, Manusya 17(1): https://digital.car.chula.ac.th/manusya/vol17/iss1/3
- Thai Rhetorical Structure Analysis (arXiv 1002.1919): https://arxiv.org/pdf/1002.1919
- อิทธิพลภาษาต่างประเทศต่อโครงสร้างประโยคภาษาไทยร่วมสมัย (วารสารครุพิบูล): https://so17.tci-thaijo.org/index.php/KRUPAK/article/view/1428
- การใช้คำ "ซึ่ง" ในปัจจุบัน (วรรณวิทัศน์): https://so06.tci-thaijo.org/index.php/VANNAVIDAS/article/view/62279
- จุฬาลงกรณ์มหาวิทยาลัย สถาบันภาษาไทยสิรินธร, writing_08 (ข้อบกพร่องในการเขียน): https://www.sti.chula.ac.th/wp-content/uploads/2021/04/writing_08_doc.pdf

**ทฤษฎีการแปลและภาษาแปล** ([research 02](research/02-translation-theory.md))
- Wendler et al. (2024). Do Llamas Work in English? On the Latent Language of Multilingual Transformers. https://aclanthology.org/2024.acl-long.820
- Li et al. (2025). Lost in Literalism: How Supervised Training Shapes Translationese in LLMs. https://aclanthology.org/2025.acl-long.630
- Kunilovskaya et al. (2024). Mitigating Translationese with GPT-4: Strategies and Performance. EAMT. https://aclanthology.org/2024.eamt-1.35.pdf
- ณัฐมา พงศ์ไพโรจน์ และ ปรีมา มัลลิกะมาส (2547). อิทธิพลของภาษาอังกฤษในบทแปลภาษาไทย. *วารสารอักษรศาสตร์* 33(1). https://cuir.car.chula.ac.th/handle/123456789/13803
- Nord, C. (1997). *Translating as a Purposeful Activity*. St. Jerome.
- Baker, M. *In Other Words*, ฉบับที่ 4 (Routledge): https://www.routledge.com/In-Other-Words-A-Coursebook-on-Translation/Baker-Jones/p/book/9781032569413

**ระดับภาษาและวัจนปฏิบัติ** ([research 03](research/03-register-context.md))
- ระเบียบสำนักนายกรัฐมนตรีว่าด้วยงานสารบรรณ พ.ศ. 2526
- Hymes, D. (1974). *Foundations in Sociolinguistics* (SPEAKING model)
- Tiratanti, P. (2022). การแปรของคำว่า "คะ" และ "ค่ะ" ในภาษาเขียนภาษาไทย. https://so04.tci-thaijo.org/index.php/abc/article/view/237206
- Weerachairattana, R. & Wannaruk, A. (2016). Refusal Strategies in L1 and L2 by Native Speakers of Thai. https://so05.tci-thaijo.org/index.php/sjss/article/download/59597/48972/139356
- เพชรรัตนโมรา, จ. (2544). การศึกษาการขอโทษของผู้พูดที่มีสถานภาพทางสังคมต่างกันในภาษาไทย. https://cuir.car.chula.ac.th/handle/123456789/72832
- Surdhar, A. & Butsabokkaew, T. (2022). การใช้คำสรรพนามบุรุษที่ 1 และ 2: กรณีศึกษานักศึกษามหาวิทยาลัยแม่ฟ้าหลวง. https://so02.tci-thaijo.org/index.php/human_dru/article/download/257969/174612/999547

**LLM กับภาษาไทยและการคุมสไตล์** ([research 04](research/04-llm-principles-ai-isms.md))
- Guo et al. (2024–25). Do Large Language Models Have an English Accent? Evaluating and Improving the Naturalness of Multilingual LLMs. https://arxiv.org/abs/2410.15956
- Anthropic. Prompting best practices. https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Anthropic. Skill authoring best practices. https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- Enomoto et al. (2025). A Fair Comparison without Translationese: English vs. Target-language Instructions for Multilingual LLMs. NAACL 2025 (Short).
- Zhang et al. (2024). From Lists to Emojis: How Format Bias Affects Model Alignment. https://arxiv.org/abs/2409.11704

**ศัพท์เทคนิคและการทับศัพท์** ([research 05](research/05-tech-vocabulary.md))
- ราชบัณฑิตยสภา: https://www.orst.go.th · ฐานข้อมูลคำทับศัพท์ https://transliteration.orst.go.th · ศัพท์บัญญัติออนไลน์ https://coined-word.orst.go.th/
- งานวิจัยการทับศัพท์ใน Vogue Thailand (ความผิดพลาดด้านวรรณยุกต์เป็นปัญหาหลัก): https://so04.tci-thaijo.org/index.php/larhcu/article/view/193165

**สแลงและการปนภาษา** ([research 06](research/06-slang-modern-thai.md))
- Thaweephol & Saisuwan (2021-12-30) Attitudes towards Thai-English code-switching among Gen Y — https://so03.tci-thaijo.org/index.php/JLC/article/view/257581
- Yiamkhamnuan (2011) The Mixing of Thai and English in Internet Chat Rooms — https://so04.tci-thaijo.org/index.php/kjss/article/view/246758
- Marketing Oops (2023-12-14) คำฮิตโซเชียล 2023 ข้อมูลจาก Wisesight — https://www.marketingoops.com/?p=318741

**รูปแบบ plugin และงานที่มีอยู่แล้ว** ([research 07](research/07-platform-spec-prior-art.md))
- Claude Code docs: [plugins](https://code.claude.com/docs/en/plugins/publish.md) · [skills](https://code.claude.com/docs/en/skills.md) · [hooks](https://code.claude.com/docs/en/hooks.md) · [plugin evals](https://code.claude.com/docs/en/plugin-evals.md)
- Agent Skills [specification](https://agentskills.io/specification)
- [chakrit/kien-thai](https://github.com/chakrit/kien-thai) · [blader/humanizer](https://github.com/blader/humanizer)

**Retrieval และ index** ([research 08](research/08-retrieval-indexing.md))
- Ogundepo et al. 2022, Better Than Whitespace: IR for Languages without Custom Tokenizers: https://arxiv.org/abs/2210.05481
- McNamee & Mayfield, character n-gram tokenization (SIGIR 2008 poster): https://userpages.cs.umbc.edu/nicholas/601/SIGIR08-Poster.pdf
- Cormack et al. 2009, Reciprocal Rank Fusion: https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf
- Lu et al. 2024, Chain-of-Dictionary Prompting: https://arxiv.org/html/2305.06575v6
- Bergmanis & Pinnis 2021, Facilitating Terminology Translation with Target Lemma Annotations: https://arxiv.org/abs/2101.10035
- Anthropic, Effective context engineering for AI agents: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- อัลกอริทึม BM25 (อ้างอิงทั่วไป ไม่ได้อยู่ในรายการของ research 08): Robertson, S. & Zaragoza, H. (2009). The Probabilistic Relevance Framework: BM25 and Beyond. *Foundations and Trends in Information Retrieval* 3(4).

**คุณภาพภาษาและด่านตรวจ** ([research 09](research/09-nlp-quality-techniques.md))
- Feng et al. (2025). TEaR: Improving LLM-based Machine Translation with Systematic Self-Refinement. NAACL Findings 2025. https://arxiv.org/html/2402.16379v3
- Tan et al. (2026). What Does LLM Refinement Actually Improve? A Systematic Study on Document-Level Literary Translation. https://arxiv.org/pdf/2605.13368
- Kovacs et al. (2024). Mitigating Metric Bias in Minimum Bayes Risk Decoding. WMT 2024. https://aclanthology.org/2024.wmt-1.109
- Phuangrot et al. (2026). Machine Translation Evaluation English-Thai MQM Ranking Dataset (MEET-MR). EACL 2026 (Short). https://aclanthology.org/2026.eacl-short.41
- Phatthiyaphaibun et al. (2023). PyThaiNLP: Thai Natural Language Processing in Python. NLP-OSS 2023. https://export.arxiv.org/pdf/2312.04649
- LanguageTool. Development overview. https://dev.languagetool.org/development-overview
- Vale. Styles. https://docs.vale.sh/topics/styles

**การวัดผลและการเรียนจากการใช้งาน** ([research 10](research/10-evaluation-learning-loops.md))
- Zheng et al. 2023, Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena (NeurIPS): https://arxiv.org/abs/2306.05685
- Wang et al. 2023, Large Language Models are not Fair Evaluators (ACL 2024): https://arxiv.org/abs/2305.17926
- Verga et al. 2024, Replacing Judges with Juries (PoLL): https://arxiv.org/abs/2404.18796
- Fu et al. 2025, How Reliable is Multilingual LLM-as-a-Judge? (EMNLP Findings): https://arxiv.org/abs/2505.12201
- Kocmi et al. 2024, Error Span Annotation (WMT): https://aclanthology.org/2024.wmt-1.131
- Miller 2024, Adding Error Bars to Evals: https://arxiv.org/abs/2411.00640
- Dwork et al. 2015, The reusable holdout: Preserving validity in adaptive data analysis (Science): https://arxiv.org/abs/1506.02629
- Gao et al. 2024, Aligning LLM Agents by Learning Latent Preference from User Edits (PRELUDE/CIPHER, NeurIPS): https://arxiv.org/abs/2404.15269
- WangchanThaiInstruct (EMNLP 2025): https://arxiv.org/abs/2508.15239
