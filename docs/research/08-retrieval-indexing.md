# 08 · Retrieval และ index: อะไรเพิ่มคุณภาพต่อ token ได้จริงสำหรับ thai-native

> เอกสารวิจัยชุดที่ 8 ของโปรเจกต์ thai-native (23 ต.ค. 2026)
>
> คำถามจากเจ้าของโปรเจกต์: "ระบบ LLM ใช้ index กัน ทำไม plugin เราไม่มี search หรือ index (ตามเลข ตาม domain) ให้เร็วขึ้นและดีขึ้น ไปค้นเทคนิคกับงานวิจัย หา algorithm ที่พาเราไปได้ไกลกว่านี้ แล้วเสนอวิธีทำ"
>
> วิธีทำ: ค้นเว็บราว 40 ครั้งและอ่านต้นฉบับ (arXiv, ACL Anthology, WMT findings, เอกสาร Anthropic และ Claude Code) แล้ววัดของจริงใน repo (commit `3ce632c`): ขนาดไฟล์, latency ของ script, transcript ของ bench รอบ 23 ต.ค. และ prototype char n-gram BM25 ที่เขียนไว้นอก repo ไม่ได้แก้โค้ดของ plugin

## วิธีอ่านป้ายระดับหลักฐาน

| ป้าย | ความหมาย |
|---|---|
| **S** | หลักฐานแข็ง: งาน peer-reviewed, เอกสารทางการของ Anthropic, หลายแหล่งตรงกัน หรือค่าที่วัดซ้ำได้แบบ deterministic ใน repo นี้ (ขนาดไฟล์ token latency) |
| **W** | หลักฐานอ่อน: preprint ชิ้นเดียว, งานภาษาอื่นหรือโมเดลอื่น, blog ของ vendor, ผล bench ของเราที่ n เล็ก (12–30 โจทย์) |
| **J** | ความเห็นของผู้วิจัย อิงหลักฐานข้างบนแต่ยังไม่มีงานวัดตรง ต้อง A/B ก่อนเชื่อ |

ตัวเลขที่ขึ้นว่า "วัดเอง" มาจาก repo นี้และเขียนวิธีวัดไว้ในหัวข้อ 1

---

## TL;DR: 10 ข้อ

1. **plugin มี index อยู่แล้วครึ่งหนึ่ง** script ค้นคลังศัพท์ด้วย exact match ของคำและ alias 1,307 ชื่อ ส่วนที่ขาดคือ index ของ "ความรู้ด้านสไตล์" ซึ่งยังเป็นไฟล์ Markdown ทั้งไฟล์ที่รอให้ Claude ตัดสินใจเปิดอ่านเอง (S, วัดเอง)
2. **ปัญหาหลักคือ Claude ไม่ไปค้น ความเร็วไม่ใช่ปัญหา** ใน bench Claude สั่ง `terms` 0/30 ครั้ง อ่าน `translation.md` 0/2 ครั้งในงานแปลทั้งที่ SKILL.md สั่งให้อ่านก่อน และอ่านไฟล์ genre แค่ 4 จาก ~10 งานที่ควรอ่าน Vercel เจอแบบเดียวกัน: agent ไม่เรียก skill ใน 56% ของเคส (S วัดเอง, W ภายนอก)
3. **ทุกครั้งที่ Claude ต้อง "ไปเปิด" ข้อมูลเอง เสีย round trip** ใน bench โจทย์ที่ Claude อ่านไฟล์ genre มีค่าใช้จ่ายฝั่ง input สูงขึ้นราว $0.019–0.027 ต่อการอ่านหนึ่งครั้ง ขณะที่เนื้อหาไฟล์เอง (1,000–1,600 token) คิดเป็นเงินราว $0.004–0.006 ดังนั้น **push ข้อมูลชิ้นเล็กผ่าน hook ถูกกว่าและแน่นอนกว่า pull ผ่านคำสั่ง search** (S วัดเอง, J ต่อยอด)
4. **ค้นด้วยโครงสร้างก่อน ค้นด้วยความคล้ายทีหลัง** สำหรับคลังแค่ ~28,500 token ที่จัดหมวดชัด การ route ด้วย metadata (genre, register, งานแปลหรือเขียน) และ ID แม่นกว่า similarity search ทดลองแล้ว BM25 ที่ใช้ prompt ผู้ใช้เป็น query ดึงกฎสไตล์มาแบบมี noise สูง เพราะ prompt บอกเนื้อหา ไม่ได้บอกปัญหาสไตล์ (S วัดเอง, J ตีความ)
5. **ค้นตาม "อาการ" แม่นที่สุด** lint เจอ pattern ในร่างแล้ว ให้ hook แนบการ์ด ❌/✅ ของกฎนั้น (ID เดียวกับ lint) เป็น feedback เฉพาะจุด และสำหรับงานแปล ให้ trigger การ์ดจากโครงสร้างอังกฤษที่มีอยู่จริงในต้นฉบับ (`, which`, `ensure`, `-ly`) แบบเดียวกับ dictionary-based prompting ในงาน MT (S/W)
6. **ศัพท์: แม่นสำคัญกว่าครบ** งาน WMT 2025 พบว่า dictionary ที่ตรงช่วยมากกว่า dictionary สุ่ม ส่วนงาน TAG พบว่า homograph และ entry ที่ไม่เกี่ยวคือต้นเหตุ error ส่วนใหญ่ ให้คง exact match ฝั่งอังกฤษ เพิ่มรูปผัน (plural, -ing, -ed) ตอน build และ **อย่า** match ฝั่งไทยใน prompt hook (ลองแล้วได้คำซ้ำที่ไม่มีข้อมูลใหม่ 45 คำใน 20/30 โจทย์) (S/W, วัดเอง)
7. **ตัวอย่าง: คุณภาพและความต่างสำคัญกว่าความคล้าย** ตอนนี้แต่ละ genre มีตัวอย่างแค่ 2–4 ชิ้น การเลือกแบบ kNN จึงยังไม่มีอะไรให้เลือก ค่อยทำเมื่อคลังตัวอย่างโตถึง ~10+ ต่อ genre และเลือกตามสถานการณ์ (แจ้งเลื่อน ขอโทษ ปฏิเสธ) มากกว่าตามเนื้อหา (S/W/J)
8. **ภาษาไทยไม่มีช่องว่าง ใช้ character 3-gram ได้โดยไม่ต้องตัดคำ** สำหรับการ์ดสั้นและ query สั้น prototype แบบ stdlib build index 582 การ์ดใน 17 ms ค้นต่ำกว่า 1 ms จึงไม่ต้องมีไฟล์ index สำเร็จรูป (ไฟล์ JSON ของ postings ใหญ่ถึง 558 KB) สร้างในหน่วยความจำทุกครั้งพอ (S วัดเอง, W ภายนอก)
9. **เนื้อหาที่ดึงมาต้องอยู่ใน hook ไม่ใช่ใน SKILL.md** ถ้าบรรทัด `!` ให้ผลต่างกันทุกครั้ง Claude Code จะแนบ SKILL.md ทั้งก้อน (~3,200 token) ซ้ำทุกครั้งที่ Claude เรียก skill ใหม่ ส่วน hook ต่อท้าย prompt ไม่ทำให้ cache ของ system prompt เสีย (S)
10. **ลำดับงาน:** P0 = การ์ดมี ID + lint แนบ ❌/✅ + รูปผันของศัพท์ · P1 (A/B ก่อนเปิด default) = hook ฉีด core card ของ genre และการ์ดแปลตามต้นฉบับ + คำสั่ง `search` `card` `examples` · P2 = คลังตัวอย่างและ translation/edit memory ดูสเปกในหัวข้อ 8 และแผน A/B ในหัวข้อ 9

---

## 0. ตอบคำถามเจ้าของโปรเจกต์ตรง ๆ

- **"ทำไมไม่มี index"** มีแล้วสำหรับศัพท์ (regex รวม alias ทุกคำ เรียงคำยาวก่อน ทำงานแบบ inverted index ของคำ) และ lint มีเลขกฎ (`TR01`, `AI03`) ที่ทำหน้าที่เป็น index ตามเลขอยู่แล้ว ที่ยังไม่มีคือเลขและ metadata ของความรู้ใน `references/` ทำให้ระบบหยิบ "ชิ้นที่ต้องใช้" ให้ Claude ไม่ได้ ต้องให้ Claude เปิดทั้งไฟล์เอง (S, วัดเอง)
- **"index จะทำให้เร็วขึ้นไหม"** script ทำงาน 70–80 ms อยู่แล้ว ความเร็วจึงไม่ใช่คอขวด สิ่งที่แพงคือ API round trip ที่เกิดเมื่อ Claude เรียก tool เพิ่ม (S, วัดเอง)
- **"index จะทำให้ดีขึ้นไหม"** ได้ ถ้าใช้ index เพื่อ **ส่งชิ้นเล็กที่ตรงงานเข้า context อัตโนมัติ** ตอนที่ต้องใช้ และใช้ ID เดียวกันตั้งแต่ก่อนเขียน (การ์ด) จนหลังเขียน (lint) ไม่ใช่เพื่อสร้าง search engine ให้ Claude ไปค้นเอง (J ที่อิง S)
- **"ตามเลข ตาม domain"** ตรงกับข้อสรุปของเอกสารนี้: ID ที่คนอ่านออก (`jira.core`, `TR09`) + metadata (genre, register, task, domain) คือ index หลัก ส่วน BM25 แบบ char n-gram เป็นชั้นรองสำหรับค้นอิสระ คลังตัวอย่าง และ translation memory (J)

---

## 1. สภาพปัจจุบัน วัดจาก repo

### 1.1 ขนาดของแต่ละชั้น

ประมาณ token ด้วยสูตรเดียวกับ `tools/check_skills.py` (ไทย 2.8 ตัวอักษรต่อ token, อื่น ๆ 3.5)

| ส่วน | ขนาด | เข้า context เมื่อไร |
|---|---|---|
| `SKILL.md` body | ≈ 3,199 token (ตาราง genre 524, workflow 1,105, กฎหลัก 748, ตัวอย่าง 370, checklist 164) | ทุกครั้งที่ skill ทำงาน |
| ผลของ `context` ในบรรทัด `!` | 1,095 ตัวอักษร ≈ 350 token (ศัพท์หลัก 50 คำ) | พร้อม SKILL.md |
| prompt hook (ศัพท์ในข้อความผู้ใช้) | median 9 คำ ≈ 134 token, สูงสุด 29 คำ ≈ 248 token (30 โจทย์ bench) | ทุก prompt ที่มีอักษรไทย |
| `references/` 14 ไฟล์ | รวม ≈ 28,500 token · ไฟล์ genre 999–1,584 · ไฟล์ทั่วไป 2,268–3,517 | เมื่อ Claude ตัดสินใจ Read |
| `glossary.csv` 495 คำ | ≈ 26,600 token ถ้าโหลดทั้งไฟล์ | ไม่เคยโหลดทั้งไฟล์ |
| `slang.csv` / `patterns.json` | ≈ 18,300 / ≈ 15,000 token | ไม่เข้า context (script ใช้) |

(S, วัดเอง)

### 1.2 Claude ไปเปิดข้อมูลเองบ่อยแค่ไหน และต้องจ่ายเท่าไร

จาก transcript ของ `bench/results/2026-10-23/raw/` (18 โจทย์, Sonnet 5.5, `claude -p`)

| แบบ | turn | ค่าใช้จ่ายต่อโจทย์ |
|---|---|---|
| base (ไม่มี plugin) | 1 | median $0.054 |
| plugin, ไม่อ่านไฟล์เพิ่ม (14 โจทย์) | 3 | $0.076–0.083 (median $0.080) |
| plugin, อ่านไฟล์ genre 1 ไฟล์ (postmortem, slides ×2, ux) | 4–5 | $0.108–0.120 (median $0.110) |

- โจทย์ที่อ่านไฟล์เพิ่มมี cache read เพิ่ม ~49,500 token (ส่ง context เดิมซ้ำอีกรอบ) และ cache write เพิ่ม 3,000–4,000 token ต่อการอ่านหนึ่งครั้ง (S, วัดเอง)
- ถ้าคิดราคาด้วยโมเดลราคาที่ประมาณจาก transcript ($3/M input, cache write 1.25 เท่า, cache read 0.05 เท่า, output $15/M ซึ่งให้ค่าสูงกว่าที่ CLI รายงาน ~5%) ค่าใช้จ่ายฝั่ง input ของโจทย์ที่อ่านไฟล์คือ $0.092–0.100 เทียบ $0.073 ของโจทย์ที่ไม่อ่าน ส่วนต่าง $0.019–0.027 ต่อการอ่านหนึ่งครั้ง ส่วนที่เหลือของส่วนต่างรวม (median $0.080 → $0.110) มาจาก output ของงานสไลด์ที่ยาวกว่า เนื้อหา 1,500 token ที่ฉีดเข้า context ครั้งเดียวมีราคาราว $0.006 (J, ราคาประมาณจาก bench)
- งานแปล 2 ข้อ Claude ไม่อ่าน `translation.md` เลยทั้งที่ SKILL.md บอกให้อ่านก่อน งานที่ SKILL.md บอกให้อ่านไฟล์ genre (เอกสาร สไลด์ UX อีเมลลูกค้าและผู้บริหาร ticket description) มีราว 10 ข้อ อ่านจริง 4 ข้อ (S วัดเอง, n เล็ก)
- Claude สั่ง `thai_native.py terms` เอง 0/18 ใน bench หลัก และ 0/12 ใน bench ศัพท์ (S วัดเอง)

### 1.3 Latency ของ script

| งาน | เวลา (median, wall clock) |
|---|---|
| เปิด Python เปล่า | 12 ms |
| `hook prompt` ทั้งรอบ (โหลด glossary + compile regex 1,307 ชื่อ + match) | 72 ms |
| `lint --genre jira` กับไฟล์ `jira.md` | 81 ms |
| prototype: อ่าน reference + แบ่งการ์ด 582 ชิ้น + build BM25 char 3-gram | 25 + 17 ms |
| prototype: ค้น 1 query | < 1 ms (สูงสุด 0.64 ms) |

งบ < 300 ms ยังเหลือเยอะ การเพิ่ม retrieval ในทุก hook ทำได้โดยไม่ต้องมี index สำเร็จรูป (S, วัดเอง)

### 1.4 bench ศัพท์ล่าสุด

`bench/results/terms-2026-10-23/` (12 โจทย์ศัพท์หนัก มี prompt hook แล้ว): ตรงคลังคำ plugin เต็ม 92% · ไม่มี plugin 88% · plugin ไม่มีคลังคำ 85% แปลว่า prompt hook ที่ฉีดศัพท์อัตโนมัติเริ่มให้ผล แต่ต่างกันไม่กี่จุดและ n ยังเล็ก (W, วัดเอง)

---

## 2. ศัพท์เฉพาะ: งานวิจัย terminology-constrained generation

### 2.1 WMT terminology shared task

- **WMT 2023** (zh→en, en→cs, de→en, 7 ทีม 21 ระบบ) ให้ dictionary 3 แบบ: ไม่มี, ศัพท์จริง (proper), วลีสุ่มที่ align กับ reference (random) ใส่ระดับประโยคเป็นคู่ `X → Y` เฉลี่ย 1.1–3.8 คู่ต่อประโยค ผลที่น่าสนใจคือ **วลีสุ่มช่วยได้พอ ๆ กับศัพท์จริง** ผู้จัดสรุปว่า "incorporating an equal amount of information from the reference leads to similar results" และเตือนว่า metric อาจไม่ไวพอกับศัพท์ ระบบส่วนใหญ่ใส่ศัพท์ถูก 60–70% (S)
- **WMT 2025** (ชื่อ findings: "Terminology is Useful Especially for Good MTs") Track 1 ระดับประโยคให้ dictionary เฉพาะคำในประโยค 1–2 คำ ระบบดี ๆ ถูกเกิน 97% จนผู้จัดมองว่าโจทย์อิ่มตัว Track 2 ระดับเอกสารให้ dictionary ทั้งรายงานสูงสุด ~1,000 คำ ความแม่นศัพท์ตกเหลือ 70–80% (S)
- ปี 2025 ยืนยันว่า **ศัพท์จริงดีกว่าศัพท์สุ่ม** สำหรับระบบที่เก่ง เช่น o3-term-guide ได้ chrF++ 71.0 (proper) · 68.1 (random) · 63.6 (ไม่มี) และในโหมด random ใส่ศัพท์ถูกแค่ ~49% "Most systems involve an LLM in some way" (S)

**อ่านให้ thai-native:** dictionary ที่ "ตรงประโยค" และสั้นคือโจทย์ที่ LLM ทำได้เกือบ 100% แล้ว ส่วน dictionary ยาวระดับเอกสารยังพลาดเยอะ prompt hook ของเรา (ศัพท์ที่อยู่ใน prompt จริง median 9 คำ) จึงอยู่ฝั่งที่ได้ผล ส่วนการแปลไฟล์ยาวต้องดึงศัพท์ทีละช่วงหรือทั้งไฟล์ผ่าน `terms --file` (J ที่อิง S)

### 2.2 วิธีใส่ศัพท์: prompt vs constrained decoding

- งาน WMT 2023 มีทั้ง constrained/forced decoding (VARCO-MT ForceGen ได้ term success สูงสุด 0.800) และ LLM ที่ prompt ด้วยคู่ศัพท์ ไม่มีผู้ชนะขาดทุกด้าน (S)
- Claude ผ่าน Claude Code ไม่เปิดให้คุม decoding เราจึงมีแค่ prompt + ตรวจหลังเขียน (lint `TM01`–`TM03`) ซึ่งเป็นแนวเดียวกับระบบ AdaptTerm ใน WMT 2023 ที่ใช้ LLM แก้คำแปลที่ขาดศัพท์หลังสร้าง (S เรื่องข้อจำกัด, J เรื่องความคล้าย)
- **DiPMT** (Ghazvininejad et al. 2023) ใส่ hint แบบ "In this context, the word X means A; the word Y means B" ไม่ใส่ hint ให้ 500 คำที่พบบ่อยที่สุด ให้คำแปลไม่เกิน 3 แบบต่อคำ ได้ +0.9 ถึง +1.1 BLEU ในภาษา low-resource และ +9.4 BLEU นอก domain และ **hint ผิดแทบไม่ทำให้แย่ลง** ("for the false hint setting, we get almost no change") (S)
- **Chain-of-Dictionary** (Lu et al. EMNLP 2024) ใส่ dictionary แบบต่อหลายภาษา ตัด stopword ออก เรียง entry ตามลำดับในต้นฉบับ (สลับลำดับแล้วแย่ลง) ช่วยมากในภาษาที่ baseline ต่ำ และ few-shot ปกติช่วยน้อยกว่ามาก (S/W)
- **Moslem et al. (EAMT 2023)** ใส่ศัพท์สูงสุด 5 หรือ 10 คู่ต่อประโยค อัตราใช้ศัพท์ EN→AR จาก 0.67 เป็น 0.94 และ spBLEU zero-shot จาก 27.6 เป็น 35.38 (S)

### 2.3 รูปแบบ entry และ noise

- **รูปแบบมีผลน้อย** Lackner et al. (JDTL 2025) เทียบ JSON, Markdown, YAML, TBX ความต่างของ term adherence ต่ำกว่า 4 จุด YAML ดีกว่าเล็กน้อยในโหมดย่อหน้า และ TAG ยกอัตราใช้ศัพท์ของ GPT-4o-mini de→en จาก 67.48% เป็น 90.18% (W, งานเดียว)
- **noise มาจาก entry ที่ไม่เกี่ยวและคำพ้องรูป** งาน TAG ชิ้นแรก (CEUR 2025) พบว่า homograph ทำให้พลาด 9 จาก 15 จุด และมี false positive แบบโมเดลตีความ entry `campaign` เป็น election campaign (W)
- Lingo.dev (blog ของ vendor) รายงาน 3 เรื่อง: ตั้ง threshold หลวมแล้ว "unrelated terms leak into the prompt" และโมเดลทำตามเป็นบางครั้ง · ตั้ง threshold เข้มแล้ว `Deploying` ไม่ match `deploy` · ใส่ glossary 100–150 คำต่อคู่ภาษาแล้ว terminology error ลด 17–45% (Claude −24%) (W)
- งาน long-context RAG พบว่า **hard negative** (ข้อมูลที่คล้ายแต่ไม่ใช่) เป็นต้นเหตุหลักที่คุณภาพตกเมื่อดึงข้อมูลมามากขึ้น และ hard negative จาก retriever ที่เก่งกว่าทำร้ายมากกว่า (Jin et al. ICLR 2025) (S)

### 2.4 การจับคู่ศัพท์: รูปผัน alias และฝั่งไทย

- **รูปผัน** งานแปลเข้าภาษาที่มีการผันพบว่าการ match รูปตรงตัวพลาดมาก Bergmanis & Pinnis (EACL 2021) ใช้ lemma แทน ได้ศัพท์ถูก 92.9% เทียบ 45.2% ของวิธี match รูปตรงตัว (S) ภาษาไทยไม่ผันคำ แต่ **ฝั่งอังกฤษใน prompt ผัน** (notes, uploading, blockers)
- **วัดเอง:** ใน 30 prompt ของ bench มีศัพท์ที่ regex ปัจจุบันพลาดเพราะรูปผันราว 6–8 คำ เช่น `push notifications`, `uploading`, `blockers`, `checks` (W, ตัดสินด้วยตา)
- **อย่า stem ฝั่ง query** ลอง stem แบบง่ายแล้วได้ false positive ทันที (`not` ไป match `note` เพราะ stemmer ตัด alias `notes` เหลือ `not`) ทางที่ปลอดภัยกว่าคือ **สร้างรูปผันของศัพท์ตอนโหลดคลัง** (plural, -ed, -ing, คำผันไม่ปกติจากรายการ) แล้วยัง match แบบตรงตัว (S วัดเอง, J ทางแก้)
- **ฝั่งไทยใน prompt hook ให้ข้อมูลน้อย** ถ้าเปิด `include_thai=True` จะได้ entry เพิ่ม 45 รายการใน 20/30 prompt เกือบทั้งหมดเป็นคำที่ผู้ใช้เขียนเป็นไทยอยู่แล้ว (ลูกค้า → customer, หน้า → page, อีเมล → email) จึงเพิ่ม token โดยไม่ให้ข้อมูลใหม่ การเลือกปิดไว้ตอนนี้ถูกแล้ว ฝั่งไทยให้ lint (`TM01`, `SP02`) ดูแลหลังเขียน (S วัดเอง, J คุณค่า)
- **ทับศัพท์หลายสะกด** (`คอมมิท` / `คอมมิต`) งานค้นคืนไทย-อังกฤษของจุฬาฯ (1998) ใช้รหัสเสียงแบบ Soundex ได้ recall ~90% precision 78% กับคำยาวกว่า 7 ตัวอักษร ของเรามีคอลัมน์ `avoid` อยู่แล้ว ให้ใช้ char n-gram เป็นตัวสำรองเวลาค้นคำที่ไม่อยู่ในคลัง (W)

### 2.5 ข้อสรุปเรื่องศัพท์

1. คง exact match ฝั่งอังกฤษ เพิ่มรูปผันที่สร้างตอนโหลดคลัง (S/J)
2. ไม่ match ฝั่งไทยใน prompt hook (S วัดเอง)
3. ใส่ flag `ambiguous` ให้คำพ้องรูปในคลัง (เช่น issue, case, story, release, page) แล้วให้ hook แสดงความหมายที่ใช้ในงานเทคไว้ในวงเล็บ (W/J)
4. คงรูปแบบสั้นแบบ `keep English: …` / `write as: x→y` ไว้ เพราะรูปแบบมีผลน้อย และรูปแบบนี้ถูกที่สุด (W)
5. ไฟล์ยาวที่แปล ให้ดึงศัพท์ทั้งไฟล์ผ่าน hook หรือ `prep --file` ไม่ฝากให้ Claude จำไปสั่งเอง (J ที่อิง S หัวข้อ 1.2)

---

## 3. เลือกตัวอย่างด้วย retrieval (in-context example selection)

### 3.1 สิ่งที่งาน MT พบ

- **Agrawal et al. (Findings ACL 2023):** BM25 ดึง 100 ตัวเลือก แล้ว rerank ให้ครอบคลุม n-gram ของต้นฉบับ (R-BM25) ดีกว่า BM25 ล้วนทุกชุด ได้ถึง +23 BLEU ใน domain กฎหมายเทียบ prompt ตายตัว แต่ใน domain เดิมได้น้อย ตัวอย่างไม่ดีเพียงชิ้นเดียวทำพังได้: prompt 1-shot ที่ดีที่สุดได้ 32.14 BLEU ที่แย่ที่สุด 1.12 พอรวมสองชิ้นเหลือ 25.54 และโมเดลลอกแม่แบบของตัวอย่างไปใช้ตรง ๆ (S)
- **Vilar et al. (ACL 2023):** "example quality is the most important factor" kNN ไม่ได้ดีกว่าสุ่มอย่างสม่ำเสมอเมื่อคลังตัวอย่างสะอาด 1 → 5 shot ได้ผลเพิ่มแล้วผลตอบแทนลดลงหลัง 5 และรันซ้ำสองรอบ 516 จาก 1,000 ประโยคเปลี่ยนเกิน 1 BLEURT (S)
- **Zebaze et al. (2024):** similarity search ช่วยน้อยกับภาษาเป้าหมายที่ทรัพยากรเยอะ (+0.1–0.5) แต่ช่วยมากกับภาษาทรัพยากรน้อย (ถึง +10) BM25 ดีเป็นอันดับสองรองจาก embedding ที่ดีที่สุด และ rerank แบบ Agrawal ไม่ช่วยเพิ่ม (W, preprint)
- **Moslem et al. (EAMT 2023):** fuzzy match จาก translation memory ช่วยมากและเพิ่มต่อเนื่อง EN→AR spBLEU 27.6 (0) → 36.38 (1) → 38.41 (2) → 41.33 (5) → 41.81 (7) ขณะที่ 2-shot แบบสุ่มได้แค่ 28.94 (S)
- **Bertsch et al. (2024):** ข้อได้เปรียบของ BM25 retrieval เหนือการสุ่มลดจาก 51.5 จุดที่ 1-shot เหลือ 4.9 จุดที่ 1,500-shot แปลว่า **retrieval สำคัญที่สุดเมื่อใส่ตัวอย่างได้น้อย** ซึ่งตรงกับสถานการณ์ของเรา (W)
- **Koneru et al. (2023):** งาน post-editing การเลือกตัวอย่างด้วย FAISS ไม่ต่างจากสุ่ม และ 5-shot แย่กว่า 2-shot กับโมเดลขนาดกลาง (W)

### 3.2 ความคล้าย vs ความหลากหลาย

- Liu et al. (DeeLIO 2022) พบว่าตัวอย่างที่ความหมายใกล้ input ช่วย GPT-3 ได้ดีกว่าสุ่ม (S)
- Levy et al. (ACL 2023) พบว่างานที่ต้อง generalize การเลือกตัวอย่างที่ "ครอบคลุมโครงสร้างที่ต้องใช้รวมกัน" ดีกว่าเลือกตัวที่คล้ายที่สุด (S)
- Anthropic แนะนำตัวอย่าง 3–5 ชิ้นที่ relevant และ diverse "so that Claude doesn't pick up unintended patterns" และ context engineering แนะนำ "diverse, canonical examples" แทนการยัด edge case (S)
- ลำดับตัวอย่างมีผล (Zhao et al. ICML 2021: เปลี่ยนลำดับแล้วความแม่นแกว่งจากระดับเดาสุ่มถึงระดับ state of the art) (S, งานจัดประเภท)

### 3.3 คู่ ❌/✅ (contrastive) ช่วยงานสไตล์ไหม

- Gao & Das (AAAI 2024) ใส่คำตอบที่ดีคู่กับคำตอบที่แย่ ใน Reddit few-shot ปกติชนะ zero-shot 64% ของเคส แบบ contrastive + ให้วิเคราะห์ก่อนชนะ 76% และที่งบ token เท่ากัน contrastive ดีกว่า few-shot คำตอบแย่ที่ให้ LLM สร้างเองใช้ได้พอ ๆ กับของคน (W, อังกฤษ วัดด้วย metric อัตโนมัติ)
- LEAP (ICML 2024) แปลงความผิดพลาดเป็นหลักการสั้น ๆ ช่วย GPT-4 บน DROP จาก 72.05 เป็น 79.55 แต่ไม่ช่วยโมเดลที่ทำตามคำสั่งได้ไม่ดี (W สำหรับงานเขียน)
- research 04 บันทึกความเสี่ยง "white bear": ใส่สิ่งที่ห้ามไว้ใน context ทำให้โมเดลมีโอกาสเขียนสิ่งนั้นมากขึ้น (W)

### 3.4 ข้อสรุปเรื่องตัวอย่าง

1. **ตอนนี้ยังไม่ต้องมี kNN** แต่ละไฟล์ genre มีตัวอย่าง 2–4 ชิ้น (25 บล็อก `<example>` ทั้ง repo) ยังไม่มีอะไรให้เลือก ตัวอย่างใน SKILL.md 3 ชิ้นต่าง genre ถูกแล้วตามคำแนะนำ 3–5 ชิ้น (S วัดเอง + S Anthropic)
2. เมื่อคลังตัวอย่างโตถึง ~10+ ต่อ genre ค่อยเลือก 1–2 ชิ้นต่องาน โดย **กรองด้วย metadata ก่อน** (genre, วัจนกรรมเช่น แจ้งเลื่อน ขอ ปฏิเสธ ขอโทษ, register, particle) แล้วใช้ BM25 ตัดสินเมื่อเสมอ และใช้ MMR กันตัวอย่างซ้ำกัน เพราะความคล้ายด้านเนื้อหาทำให้ Claude ลอกเนื้อหาและโครงของตัวอย่าง (J ที่อิง S)
3. ❌ ใส่เฉพาะตอนที่ lint เจอ pattern นั้นในร่างแล้ว (โมเดลเขียนออกมาแล้ว การโชว์ ❌ จึงไม่เพิ่มความเสี่ยงจะ prime) ส่วนการ์ดที่ฉีดล่วงหน้าให้เน้น ✅ และบอกสิ่งที่ไม่ใช่ในวลีสั้น ๆ (J ที่อิง W)
4. ตัวอย่างต้องผ่านการคัดคุณภาพ ห้ามเอา output ของ Claude เข้าคลังโดยไม่มีคนตรวจ เพราะตัวอย่างแย่ชิ้นเดียวทำพังได้ (S Agrawal/Vilar)

---

## 4. Lexical retrieval ภาษาไทยแบบไม่มี dependency

### 4.1 หลักฐานเรื่อง tokenization สำหรับการค้นภาษาไทย

| งาน | ผล | ระดับ |
|---|---|---|
| Mr. TyDi ภาษาไทย (Ogundepo et al. 2022) | BM25 แบบตัดด้วยช่องว่าง MRR@100 0.191 · Lucene Thai analyzer (ตัดคำด้วยพจนานุกรม) 0.401 · mBERT wordpiece 0.006 | S |
| MIRACL ภาษาไทย | BM25 nDCG@10 0.484, Recall@100 0.887 · mDPR 0.358 · hybrid 0.599 | S |
| ภาษาจีน (Microsoft) | คำ+ตัวอักษร AP 0.4290 · bigram+ตัวอักษร 0.4254 ใกล้กัน แต่ index ของ bigram ใช้เวลาสร้างมากกว่าเท่าตัว | S |
| ภาษายุโรป (McNamee & Mayfield SIGIR 2008) | char 4-gram MAP 0.4274 vs คำ 0.4162 (+2.7%), 4-gram กับ 5-gram ดีพอ ๆ กัน | S |
| survey การทำ index ภาษาไทย (TCI) | n = 3 และ 4 เหมาะกับไทย เพราะ n-gram ที่พบบ่อยหลายตัวเป็นคำเต็ม แต่เป็นการให้เหตุผล ไม่ใช่การทดลอง | W |
| ตัวตัดคำไทย (AttaCut paper) | PyThaiNLP `newmm` เร็วที่สุดแต่ word-level F1 0.67 บน BEST-2010 เทียบ DeepCut 0.93 | S |
| bm25s | เร็วกว่า rank_bm25 ราว 5 ถึงหลายร้อยเท่าแล้วแต่ชุดข้อมูล แต่ต้องใช้ numpy | S |

**อ่านให้ thai-native:**

- งานค้นเอกสารยาวภาษาไทย การตัดคำด้วยพจนานุกรมดีกว่าการตัดด้วยช่องว่างมาก (S) แต่ไม่มีงานที่เทียบ char n-gram กับการตัดคำสำหรับไทยโดยตรงใน benchmark สมัยใหม่ หลักฐานจากจีนและภาษายุโรปบอกว่า n-gram ได้ผลใกล้เคียงคำ (S ภาษาอื่น, W สำหรับไทย)
- คลังของเราเป็นการ์ดสั้นและ query สั้น ส่วนใหญ่เป็นวลีตรงตัว (`ถูก…โดย`, `ตรวจสอบให้แน่ใจ`) char 3-gram จับวลีพวกนี้ได้ตรง และไม่ต้องพึ่งพจนานุกรมที่ไม่รู้จักศัพท์ทับศัพท์ใหม่ ๆ (J)
- ใช้ PyThaiNLP ไม่ได้อยู่แล้วตามข้อจำกัด stdlib และตัวตัดคำที่เร็วก็แม่นต่ำ (S)

### 4.2 การ tokenize ข้อความไทยปนอังกฤษ

1. **normalize:** Unicode NFC, ลบ zero-width space (U+200B), แปลง `ํา` (นิคหิต + สระอา) เป็น `ำ`, ตัวอังกฤษเป็นตัวเล็ก, ยุบช่องว่าง (J)
2. **อังกฤษ/ตัวเลข:** token ตามคำ `[a-z0-9][a-z0-9_.+#/-]*` ไม่ stem ฝั่ง query (หัวข้อ 2.4) (J ที่อิง S วัดเอง)
3. **ไทย:** ตัดเป็นช่วงอักษรไทยต่อเนื่อง แล้วทำ character 3-gram ช่วงที่สั้นกว่า 3 ตัวเก็บทั้งช่วง (W/J)
4. **stop n-gram:** ตัด 3-gram ที่อยู่ในเกิน 5% ของการ์ด (ได้ ~128 ตัว เช่น ชิ้นส่วนของ `ภาษาไทย` `ประโยค`) และตั้ง BM25 `b = 0.5` เพราะการ์ดสั้นมาก (J, ทดลองแล้วลด noise บางแบบได้ ดู 4.4)
5. **ค้นด้วย ID หรือคำตรงก่อนเสมอ** (`TR09`, `jira.core`, ศัพท์ในคลัง) แล้วค่อยใช้ BM25 เป็นชั้นรอง รวมผลด้วย Reciprocal Rank Fusion (`1/(60 + rank)`) ซึ่ง Cormack et al. (SIGIR 2009) พบว่าดีกว่าระบบเดี่ยวทุกระบบและดีกว่า Condorcet 4–5% (S วิธี, J การใช้)

### 4.3 ผล prototype (วัดเอง)

- แบ่ง `references/` ได้ 102 หัวข้อ (H2/H3 median 230 token, p90 495, สูงสุด 1,394) หรือ 582 หน่วยย่อย (แถวตาราง 344 · ข้อในลิสต์ 213 · บล็อกตัวอย่าง 25) หน่วยย่อย median ~26–30 token บล็อกตัวอย่าง median 114 token มีคู่ ❌/✅ อยู่ใน 181 หน่วย (S วัดเอง)
- build BM25 ในหน่วยความจำ: 102 หัวข้อ 26 ms · 582 หน่วยย่อย 17 ms ค้นหนึ่งครั้งต่ำกว่า 1 ms (S วัดเอง)
- เขียน postings ของ char 3-gram เป็น JSON ได้ไฟล์ 558 KB โหลด 17 ms คือใหญ่กว่า reference ทั้งชุดหลายเท่าแต่ไม่ได้เร็วกว่าการ build ใหม่ **จึงไม่ควร ship ไฟล์ index** ship แค่ `cards.jsonl` (208 KB ถ้าแบ่งแบบหน่วยย่อย) แล้ว build ตอนรัน (S วัดเอง)

### 4.4 ทดลอง: ใช้ prompt ผู้ใช้ค้นกฎสไตล์ตรง ๆ ได้ไหม

ให้ prompt 30 ข้อของ bench เป็น query กับ BM25 char 3-gram (S วัดเอง, ตีความ J)

| ตั้งค่า | ผล |
|---|---|
| ค้นทั้งหัวข้อ ไม่กรอง | top-3 รวม 1,044–2,817 token (มากกว่าอ่านไฟล์ genre เสียอีก) และดึงหัวข้อผิดที่บ่อย เช่น งาน Jira เรื่อง flaky test ได้กฎของไฟล์ UX |
| ค้นหน่วยย่อย กรองตาม genre ของงาน | top-5 median 283 token แต่มีแถว "hub" ที่โผล่ข้ามโจทย์ แถว `;` อยู่ใน top-5 ของ 10/30 โจทย์ |
| + stop n-gram + `b = 0.5` + ตัดหน่วยที่สั้นกว่า 25 token | แถว `;` เหลือ 1/30 แต่ hub ตัวอื่นโผล่แทน (ตัวอย่าง certificate 6/30) |
| งานแปล (ต้นฉบับอังกฤษอยู่ใน prompt) | ดึงแถวของ `translation.md` ที่ตรงโครงสร้างได้ดี เพราะต้นฉบับกับตัวอย่างในแถวใช้คำอังกฤษชุดเดียวกัน |

**ข้อสรุป:** prompt บอก "เนื้อหา" (crash, กล้อง, permission) ไม่ได้บอก "ปัญหาสไตล์" ที่จะเกิด การค้นกฎสไตล์จาก prompt ด้วยความคล้ายจึงได้ distractor ซึ่งงานวิจัยบอกว่าทำร้ายคุณภาพ (หัวข้อ 5.1) ให้ใช้ BM25 กับงานที่ query มีข้อมูลจริง: ค้นอิสระ (คนหรือ Claude พิมพ์เอง), translation memory, เลือกตัวอย่างเมื่อเสมอกัน ส่วนการฉีดอัตโนมัติให้ใช้ metadata, trigger และผล lint (J ที่อิง S วัดเอง)

---

## 5. Context engineering: ดึงมาเท่าไร วางตรงไหน ใครเป็นคนดึง

### 5.1 ปริมาณและ noise

- **Lost in the Middle** (TACL 2024): โมเดลใช้ข้อมูลที่ต้นหรือท้าย context ได้ดีกว่าตรงกลาง ผลตกได้เกิน 20% และ 20 → 50 เอกสารเพิ่มผลแค่ ~1.5% (GPT-3.5) ~1% (Claude 1.3) (S)
- **Shi et al. (ICML 2023):** ข้อมูลไม่เกี่ยวข้องทำให้ความแม่นตกมาก บรรเทาได้ด้วยการบอกให้ข้ามข้อมูลไม่เกี่ยว (S)
- **Context rot (Chroma 2025, 18 โมเดล):** แค่ distractor ชิ้นเดียวก็ทำให้แย่ลง ยิ่ง input ยาวยิ่งแย่ Claude เป็นกลุ่มที่ hallucinate น้อยแต่มักงดตอบเมื่อไม่แน่ใจ (W, รายงานของ vendor แต่ทำละเอียด)
- **Same Task, More Tokens** (ACL 2024): reasoning แย่ลงตั้งแต่ input ยาวไม่ถึงขีดจำกัดของโมเดล (S)
- **Jin et al. (ICLR 2025):** เพิ่มจำนวน passage แล้วคุณภาพขึ้นก่อนแล้วลง (inverted-U) และ hard negative จาก retriever ที่เก่งกว่าทำร้ายมากกว่า (S)
- **Anthropic Contextual Retrieval:** สำหรับ QA ส่ง top-20 chunk ดีกว่า top-5/10 และถ้าคลังเล็กกว่า 200,000 token "you can just include the entire knowledge base" พร้อม prompt caching (S, แต่เป็นบริบท QA ของแอป API)

**อ่านให้ thai-native:** งานของเราไม่ใช่ QA ที่ต้องหาคำตอบที่ซ่อนอยู่ แต่เป็นการคุมสไตล์ ทุกกฎที่ไม่เกี่ยวกับงานตรงหน้าคือ distractor คลังทั้งหมด (~88,000 token รวม glossary slang patterns) เล็กกว่า 200k ก็จริง แต่ plugin เอาคลังไปวางใน system prompt ซึ่งเป็นส่วนที่ cache ได้คุ้มที่สุดไม่ได้ ถ้าฉีดทั้งหมดจะเพิ่ม context ราว 27 เท่าของ SKILL.md และหลัง compaction Claude Code เก็บ skill ไว้แค่ 5,000 token แรก จึงต้องเลือกส่งเฉพาะชิ้น (J ที่อิง S)

### 5.2 แนวทางของ Anthropic

- context engineering: หา "the smallest possible set of high-signal tokens" มอง context เป็นทรัพยากรที่ผลตอบแทนลดลง ใช้แบบผสมคือดึงบางส่วนไว้ล่วงหน้าแล้วให้ agent ค้นต่อเองแบบ just-in-time ผ่าน identifier เบา ๆ (S)
- Agent Skills: progressive disclosure 3 ชั้น "If certain contexts are mutually exclusive or rarely used together, keeping the paths separate will reduce the token usage" (S)
- Skill best practices: ไฟล์ reference ยาวเกิน 100 บรรทัดให้มีสารบัญด้านบน เพราะ Claude อาจอ่านแค่ `head -100` และให้ reference ลึกแค่ชั้นเดียวจาก SKILL.md (S) ตอนนี้ไฟล์ทั่วไปของเรายาว 2,268–3,517 token ยังไม่มีสารบัญ (S วัดเอง)
- เขียน tool สำหรับ agent: tool ค้นควรคืนเฉพาะสิ่งที่เกี่ยวข้อง ใช้ ID ที่มีความหมายแทน UUID ("significantly improves Claude's precision") มีโหมด concise/detailed (S)
- Tool Search Tool: ค้นนิยาม tool ด้วย regex หรือ BM25 แทนโหลดทั้งหมด ลด token 85% และความแม่นในการเลือก tool ของ Opus 4 จาก 49% เป็น 74% และ deferred tool ไม่ทำให้ prompt cache เสีย (S) งาน RAG-MCP พบแบบเดียวกัน: เลือก tool ถูก 43.13% เทียบ 13.62% เมื่อยัดทุกนิยาม (W)

### 5.3 push vs pull: ใครเป็นคนดึง

- Vercel ทดสอบ agent ด้วยเอกสาร framework: agent ไม่เรียก skill 56% ของเคส ผ่าน 53% เท่ากับไม่มี skill · สั่งชัดให้เรียก 79% · ใส่ index ย่อของเอกสาร (8 KB) ไว้ใน `AGENTS.md` ตลอดเวลา 100% เหตุผลคือ "there's no moment where the agent must decide" (W, blog ของ vendor แต่ตรงกับที่เราเจอ)
- bench ของเรา: `terms` 0/30, `translation.md` 0/2, ไฟล์ genre 4/~10 (S วัดเอง)
- เอกสาร Anthropic เองแนะนำแบบผสม ไม่ใช่ pull ล้วน (S)

**ข้อสรุป:** สิ่งที่ต้องเกิดทุกครั้งให้ hook ทำ (push) คำสั่ง `search` / `card` มีไว้สำหรับคน แพลตฟอร์มที่ไม่มี hook และกรณีที่ Claude สงสัยเอง ไม่ใช่ทางหลัก (J ที่อิง S/W)

### 5.4 ตำแหน่งที่วาง และ prompt caching

- hook `UserPromptSubmit` ใส่ `additionalContext` "alongside the submitted prompt" เป็น system reminder จำกัด 10,000 ตัวอักษร (ถ้าเกิน Claude Code จะเขียนลงไฟล์แล้วส่งแค่ตัวอย่าง 2,000 ตัวอักษร) และควรเขียนเป็นข้อเท็จจริง ไม่ใช่คำสั่ง เพื่อไม่ชนกับระบบกัน prompt injection (S)
- `PostToolUse` วางข้อความไว้ข้าง tool result คือตรงจุดที่ Claude กำลังแก้งาน (S)
- ตำแหน่งท้าย context ใกล้คำขอของผู้ใช้ดีที่สุดตาม Lost in the Middle และคำแนะนำของ Anthropic ที่ให้วางคำถามไว้ท้าย (S) ข้อความจาก hook จึงอยู่ในตำแหน่งที่ดีอยู่แล้ว (J)
- prompt caching: prefix คือ `tools → system → messages` เปลี่ยนชั้นไหนก็ทำให้ cache ชั้นนั้นและชั้นถัดไปเสีย cache read ของ Sonnet 5.5/Opus 5.5 คิด 0.05 เท่า cache write 1.25 เท่า อายุ 5 นาที (S) ข้อความจาก hook ต่อท้าย messages จึงไม่ทำให้ cache ของ system prompt เสีย จ่าย cache write ครั้งเดียว แล้ว turn ต่อไปอ่านจาก cache (J ที่อิง S)
- **กับดักของ `!` ใน SKILL.md:** skill ที่ render แล้วอยู่ใน context ไปตลอด และถ้าเรียกซ้ำโดยผลเหมือนเดิม Claude Code แนบแค่โน้ตสั้น แต่ "When the rendered content differs… Claude Code appends the full content again" ถ้าเอาผล retrieval ที่เปลี่ยนตามงานไปใส่ในบรรทัด `!` จะเสีย ~3,200 token ทุกครั้งที่ Claude เรียก skill ใหม่ ให้บรรทัด `!` คงที่ แล้วย้ายเนื้อหาที่เปลี่ยนตามงานไปไว้ใน hook (S)
- dedupe ต่อ session: hook ได้ `session_id` ทุกครั้ง ให้จำว่าฉีดการ์ดไหนไปแล้วและไม่ฉีดซ้ำ เพราะข้อความที่ฉีดอยู่ใน transcript อยู่แล้ว ล้างความจำเมื่อเกิด compaction (`SessionStart` ที่ `source = compact`) (S กลไก, J การใช้)
- เรียงการ์ดให้ deterministic (ตาม ID หรือตามลำดับในต้นฉบับ) เพื่อให้ผลเหมือนเดิมเมื่อ input เหมือนเดิม และ CoD พบว่าเรียง entry ตามลำดับต้นฉบับดีกว่าสลับ (S/W)

---

## 6. ทำ index ของ asset ตัวเอง: การ์ด

### 6.1 ควรแบ่ง reference เป็นการ์ดไหม

**ควร แต่แบ่งตาม "หน้าที่" ไม่ใช่แบ่งเท่า ๆ กัน** (J ที่อิง S วัดเอง)

| ชนิดการ์ด | ขนาดเป้าหมาย | ตัวอย่าง | เลือกด้วย |
|---|---|---|---|
| `core` ต่อ genre | ≤ 500 token | `jira.core` = โครงคอมเมนต์ + โครง ticket + กฎ 7 ข้อแบบย่อ | genre router (metadata) |
| `pattern` ต่อโครงสร้าง | ≤ 80 token | `tr.which` = `, which…` → แตกประโยค ✅/❌ | trigger regex บนต้นฉบับอังกฤษ |
| `lint` ต่อกฎ lint | ≤ 80 token | `TR09` = ซึ่ง ซ้อน + ❌/✅ + fix | ID จากผล lint |
| `register` | ≤ 150 token | `reg.senior-external`, `reg.bad-news` | สัญญาณใน prompt (ผู้บริหาร ลูกค้า ขอโทษ) |
| `example` | ≤ 150 token | `ex.jira.status-qa` | metadata + BM25 + MMR |
| `pref` / `tm` (P2) | ≤ 100 token | คำที่ผู้ใช้แก้บ่อย, ประโยคที่ผู้ใช้อนุมัติ | char n-gram fuzzy |

วัดจากไฟล์ genre ตอนนี้: intro + โครง + กฎ รวม 660–810 token ต่อไฟล์ ส่วนตัวอย่าง 283–605 และ "AI มักพลาด" 115–200 (ซ้ำกับ lint) ถ้าเขียน core ให้กระชับเหลือ ≤ 500 แล้วแนบตัวอย่างที่ตรงที่สุด 1 ชิ้น (~120) จะเหลือ ~620 token ต่องาน เทียบอ่านทั้งไฟล์ 999–1,584 (S วัดเอง, J เป้าหมาย)

`translation.md` (3,199 token): ขั้นตอน + จุดที่ความหมายเพี้ยน = 573 token เป็น core ส่วนตาราง 2 ชุด (แปลงโครงสร้าง 1,394 + สำนวนแปลตรง 928) แตกเป็นการ์ด `pattern` ได้ ~38 ใบ (median 50 token) prototype ที่เขียน trigger regex ง่าย ๆ ให้แต่ละแถว ยิงการ์ด 2–9 ใบต่อโจทย์แปล รวม 115–597 token (median ~180) (S วัดเอง)

### 6.2 lint อ้าง ID ของการ์ด

- ทำเลย ID ของการ์ด `lint` = ID ของกฎใน `patterns.json` (70 กฎ มีตัวอย่าง bad/good อยู่แล้ว 69 กฎ ประกอบเป็นการ์ดได้ median 46 token) (S วัดเอง)
- การ์ด `pattern` ของงานแปลอ้าง ID ของกฎ lint ที่ตรวจผลลัพธ์ฝั่งไทย เช่น `, which` → `TR09`/`TR10`, `ensure` → `TR14`, `-ly` → `TR18`, `thank you for` → `TR16`, `I hope this helps` → `AI03`, `perform/conduct` → `TR04`, `it is important that` → `TR17` **ก่อนเขียน Claude เห็นการ์ด หลังเขียน lint ตรวจด้วย ID เดียวกัน** ทำให้วัดได้ว่าการ์ดที่ฉีดไปได้ผลไหม (J)
- hook หลังเขียนไฟล์แนบ ❌/✅ ของกฎที่ flag ไม่เกิน 3 กฎ แทนการบอกให้ Claude ไปเรียก `card <ID>` เพราะการ์ดเล็ก (~20 token ส่วนเพิ่มต่อกฎ) แต่ round trip แพง (S วัดเอง หัวข้อ 1.2) และ feedback ที่ระบุ pattern ชัดลด translationese ได้มากกว่าคำสั่งกว้าง ๆ (S, Kunilovskaya et al. ใน research 04)

### 6.3 คำสั่ง `search` ตาม ID, domain, genre, คำค้น

ควรมี แต่เป็นทางเสริม (หัวข้อ 5.3) ประโยชน์จริงคือ (1) คนในทีมค้นและอ้างการ์ดได้ใน issue หรือ PR (2) claude.ai, Codex, Cursor ที่ไม่มี hook ยังเข้าถึงการ์ดได้ (3) Claude ค้นเองเมื่อสงสัยศัพท์นอกคลังหรือสำนวนเฉพาะ (J)

### 6.4 ประมาณ token: แบบเดิมเทียบแบบการ์ด

| งาน | ตอนนี้ | แบบการ์ด (push ผ่าน hook) | ผลต่าง |
|---|---|---|---|
| แชต, Jira comment, review comment สั้น | SKILL + context + ศัพท์ ≈ 3,700 | เท่าเดิม ไม่ฉีด core card (ตารางใน SKILL.md พอ ตาม workflow ข้อ 5) | 0 |
| เอกสาร สไลด์ UX อีเมลลูกค้า หนังสือทางการ ticket description | ≈ 3,700 + ไฟล์ genre 999–1,584 เฉพาะตอนที่ Claude อ่าน (4/~10) + round trip (ฝั่ง input ≈ $0.02–0.027) | ≈ 3,700 + core ≤ 500 + ตัวอย่าง 1 ชิ้น ~120 ทุกครั้ง ไม่มี round trip เพิ่ม | ส่วน genre −40 ถึง −60% และได้เนื้อหาครบทุกครั้ง |
| แปล EN→TH (ต้นฉบับใน prompt หรือไฟล์) | ≈ 3,700 + `translation.md` 3,199 เมื่ออ่าน (0/2) + round trip | ≈ 3,700 + core 573 + pattern ที่ trigger 115–600 + ศัพท์ | ส่วนแปล −60 ถึง −80% เทียบอ่านทั้งไฟล์ |
| แก้งานหลัง lint | ≤ 300 (message + fix) | + ❌/✅ ≤ 3 กฎ ≈ +60 | +20% ของ output lint แต่ได้ตัวอย่างตรงจุด |
| session ยาวหลายงาน genre เดียว | อ่านไฟล์ genre ซ้ำได้ | ฉีด core ครั้งแรกครั้งเดียวต่อ session | ไม่ซ้ำ |

(S สำหรับตัวเลขที่วัด, J สำหรับส่วนที่ประมาณ)

ข้อควรระวัง: สำหรับงานที่ Claude ไม่เคยอ่านไฟล์อยู่แล้ว แบบการ์ด **เพิ่ม** token ~620 ต่องาน ประโยชน์ที่ได้คือความครบและความสม่ำเสมอ ไม่ใช่การประหยัด ต้องพิสูจน์ด้วย A/B ว่าคุณภาพขึ้นจริง (J)

---

## 7. Translation memory และความจำจากการแก้ของผู้ใช้

### 7.1 เกณฑ์ fuzzy match ของเครื่องมือ CAT

- เครื่องมือ CAT ถือว่า match ต่ำกว่า 75% เป็นประโยคใหม่ และแนะนำให้ขั้นต่ำไม่ต่ำกว่า 75% เพราะ match ต่ำต้องแก้เยอะจนแปลใหม่เร็วกว่า ลดได้ถึง 30% เมื่อ TM เล็กมาก (W, เอกสารสอนจาก Mainz)
- งาน TAG ใช้ fuzzy 70–80% พร้อม stemming ในการค้นศัพท์ (W)

### 7.2 LLM กับ translation memory

- Moslem et al.: fuzzy match ที่คล้ายช่วยมาก และผลลดลงเมื่อความคล้ายต่ำ (S)
- Mu et al. (Findings ACL 2023): ใช้ TM คุณภาพสูงเป็น prompt ยกผลของ LLM ขึ้นจนใกล้ NMT ที่ train ใน domain (S)
- Koneru et al.: ให้ LLM เห็นประโยคก่อนหน้าในเอกสารที่คนแก้แล้ว ได้ +4.14 BLEU เทียบการแปลทีละประโยค ผู้เขียนคาดว่าจะลดงานแก้ในประโยคถัดไป แต่ไม่ได้วัดตรง (W)

### 7.3 เรียนจากการแก้ของผู้ใช้

- **MemPrompt** (Madaan et al. EMNLP 2022): เก็บ feedback ของผู้ใช้เป็นคู่ คำถาม → คำอธิบาย ดึงมาใช้เมื่อ cosine ≥ 0.9 เท่านั้น ความแม่น lexical QA จาก 0.37 เป็น 0.98 และเพิ่มขึ้นเรื่อย ๆ เมื่อความจำโต (S)
- **CIPHER** (Gao et al. NeurIPS 2024): ให้ LLM สรุป "ความชอบ" จาก diff ที่ผู้ใช้แก้ แล้วดึงความชอบจาก k บริบทที่ใกล้ที่สุดมาใช้กับงานใหม่ ได้ edit distance ต่ำสุดเทียบ baseline โดยต้นทุนเพิ่มน้อย ความชอบที่เรียนได้อ่านและแก้ได้ (S, ทดสอบกับผู้ใช้จำลอง)

### 7.4 ออกแบบสำหรับ thai-native

| ชั้น | เก็บอะไร | ดึงอย่างไร | ฉีดเมื่อไร |
|---|---|---|---|
| ศัพท์ (มีแล้ว) | overlay `glossary.csv` ของผู้ใช้และทีม | exact match | prompt hook ตามเดิม |
| `pref` (ใหม่) | วลีที่ผู้ใช้แก้ซ้ำ ≥ 2 ครั้ง เช่น `ดำเนินการแก้ไข` → `แก้` และประโยคความชอบสั้น ๆ ที่ผู้ใช้อนุมัติ | genre + char 3-gram ของบริบท | ≤ 3 บรรทัด (~60 token) ต่อ prompt |
| `tm` (ใหม่) | คู่ประโยค EN → TH ที่ผู้ใช้อนุมัติ | BM25 หา 20 ตัวเลือก → `difflib.SequenceMatcher` คิด % | ≥ 85% ฉีดอัตโนมัติ 1–2 คู่ · 70–85% แสดงเฉพาะใน `tm search` หรือ `/thai-translate` พร้อมบอก % · < 70% ไม่ใช้ |

- เก็บใน `~/.config/thai-native/memory.jsonl` (ผู้ใช้) และ `.thai-native/tm.jsonl` (ทีม เลือก commit เอง) ไม่ส่งออกนอกเครื่อง (J)
- ทุกอย่างเข้าคลังผ่านการอนุมัติของคน (`thai-learn` เสนอ diff ผู้ใช้กดรับ) เพราะตัวอย่างแย่ชิ้นเดียวทำพังได้ (J ที่อิง S หัวข้อ 3.1)
- threshold ใช้ 85/70 ตาม CAT และ MemPrompt แล้วปรับตามข้อมูลจริง ไม่ใช่ค่าตายตัว (J)

---

## 8. สเปกที่แนะนำสำหรับ thai-native (เรียงตามลำดับทำ)

### 8.1 ภาพรวม

```text
                ┌ ID / ศัพท์ตรงตัว (exact) ──────┐
 query ────────►├ trigger regex บนต้นฉบับ EN ────┼─► RRF ─► กรอง metadata ─► MMR ─► ตัดตามงบ token ─► ข้อความสั้น
                └ BM25 char 3-gram (ชั้นรอง) ────┘
 แหล่ง query: prompt ผู้ใช้ (hook) · ร่างที่เขียน (lint → ID) · ต้นฉบับที่จะแปล · คำค้นที่คนหรือ Claude พิมพ์
```

### 8.2 รูปแบบข้อมูล

**`skills/thai-writing/assets/cards.jsonl`** (สร้างตอน release จาก `references/*.md` ด้วย `tools/build_cards.py`, CI ตรวจว่าไม่ล้าสมัยแบบเดียวกับ `exports/`)

```json
{"id":"jira.core","kind":"core","title":"Jira: โครงคอมเมนต์และ ticket","genre":["jira"],"task":["write"],"register":["team"],"inject":"once","text":"…","tokens":480,"src":"references/genres/jira.md#โครงคอมเมนต์"}
{"id":"tr.which","kind":"pattern","title":", which… → แตกประโยค","task":["translate","polish"],"trigger_en":",\\s*which\\b","good":"token หมดอายุ ทุกคนเลยหลุดจากระบบ","bad":"token หมดอายุ ซึ่งส่งผลให้ผู้ใช้ถูกล็อกเอาต์","fix":"แตกประโยค หรือใช้ เลย / แปลว่า","lint":["TR09","TR10"],"tokens":48,"src":"references/translation.md#2"}
{"id":"TR09","kind":"lint","title":"ซึ่ง ซ้อนในช่วงสั้น","good":"…","bad":"…","fix":"…","see":["tr.which","gc.thi-sueng"],"tokens":46}
{"id":"ex.jira.status-qa","kind":"example","genre":["jira"],"act":["status","request"],"register":["team"],"particle":"krap","text":"…","tokens":130}
```

ฟิลด์: `id` (คนอ่านออก ไม่ซ้ำ) · `kind` (`core|pattern|lint|register|example|pref|tm`) · `title` · `genre[]` · `task[]` (`write|translate|polish`) · `register[]` · `act[]` · `domain[]` · `trigger_en` และ `trigger_th` (regex) · `text` สำหรับการ์ดยาว หรือ `good` `bad` `fix` สำหรับการ์ดคู่ · `lint[]` · `see[]` · `tokens` (คำนวณตอน build) · `src` · `status` (J)

**ที่มาของการ์ดใน Markdown:** ใส่ anchor เป็น comment ที่คนอ่านข้ามได้ เช่น `<!-- card: tr.which task=translate,polish lint=TR09,TR10 trigger_en=",\s*which\b" -->` เหนือแถวหรือหัวข้อ ทำให้ `references/` ยังเป็นแหล่งเดียว และ Read ทั้งไฟล์ได้เหมือนเดิมบนแพลตฟอร์มที่ไม่มี hook (J)

**ไม่ ship ไฟล์ inverted index** build ในหน่วยความจำทุกครั้ง (~20 ms) ถ้าวันหนึ่งคลังโตเกิน ~5,000 การ์ด ค่อย cache เป็น pickle ใน `CLAUDE_PLUGIN_DATA` โดยใช้ sha1 ของ `cards.jsonl` เป็น key (S วัดเอง, J ขีดเปลี่ยน)

**glossary:** เพิ่มคอลัมน์ `ambiguous` (ว่างหรือคำอธิบายความหมายสั้น ๆ) และสร้างรูปผันอังกฤษตอนโหลด (`pluralize`, `-ed`, `-ing`, รายการคำผันไม่ปกติเล็ก ๆ) ไม่ต้องเพิ่มใน CSV (J)

### 8.3 Algorithm

1. **normalize** ตาม 4.2
2. **exact:** ID (`^[A-Z]{2}\d{2}$` หรือ slug ที่มีจุด), ศัพท์และ alias รวมรูปผัน, trigger regex ของการ์ด `pattern` (คืนตามลำดับที่เจอในต้นฉบับ)
3. **BM25:** char 3-gram ไทย + คำอังกฤษ, `k1 = 1.2`, `b = 0.5`, ตัด stop n-gram ที่ df > 5%
4. **fusion:** RRF `score = Σ 1/(60 + rank)` ระหว่างชั้น exact, trigger, BM25
5. **filter:** `kind`, `genre`, `task`, `register`, `domain`, `status != dated`
6. **diversity:** MMR (Carbonell & Goldstein 1998) λ = 0.7 ใช้ Jaccard ของ 3-gram เฉพาะ `example` และ `tm`
7. **budget:** เลือกแบบ greedy ตามคะแนนจนเต็มงบ token ของจุดที่เรียก แล้วเรียงผลตาม ID หรือตามลำดับต้นฉบับให้ deterministic

(วิธีแต่ละข้อ S ตามแหล่ง, ค่าพารามิเตอร์ J ต้องปรับด้วย offline eval)

### 8.4 คำสั่ง CLI

| คำสั่ง | ทำอะไร | ขนาด output |
|---|---|---|
| `card <ID> [<ID>…]` | แสดงการ์ดเต็ม รับทั้ง ID ของ lint และ slug | ≤ 150 token ต่อใบ, core ≤ 500 |
| `search "<คำค้น>" [--kind …] [--genre …] [--register …] [--domain …] [--k 5] [--json]` | ค้นแบบผสม คืน 1 บรรทัดต่อผล: ID · ชื่อ · ใจความ | ≤ 10 บรรทัด ≤ 400 token |
| `examples --genre <g> [--act …] [--register …] [--query "…"] [--k 2]` | เลือกตัวอย่างตาม 3.4 | ≤ 2 ชิ้น ≤ 300 token |
| `prep --file <ต้นฉบับ>` หรือ `prep "<ข้อความ>"` | ชุดก่อนแปล: ศัพท์ + การ์ด pattern ที่ trigger + TM ที่ ≥ 85% | ≤ 1,200 token |
| `terms --domain <d>` | รายการศัพท์ตาม domain (ให้คนดูและ `/thai-term`) | ตามจำนวนคำ |
| `tm add` / `tm search`, `learn` (P2) | จัดการ translation memory และความชอบจาก diff | ≤ 300 token |

ทุกคำสั่งมี `--json` และข้อความ error ที่บอกวิธีแก้ (เช่น ไม่เจอ ID ให้เสนอ ID ที่ใกล้ที่สุดด้วย char n-gram) ตามแนวทางเขียน tool ของ Anthropic (S แนวทาง, J รายละเอียด)

### 8.5 จุดที่เรียก retrieval

| จุด | ทริกเกอร์ | ส่งอะไร | งบ |
|---|---|---|---|
| `UserPromptSubmit` hook (push) | prompt มีอักษรไทยหรือคำว่า thai (ตามเดิม) | ศัพท์ในข้อความ (มีแล้ว + รูปผัน) | ≤ 250 token |
| ″ | router เจอ genre ที่ SKILL.md บอกให้อ่านไฟล์ (เอกสาร สไลด์ UX อีเมลลูกค้า/ผู้บริหาร หนังสือทางการ ticket description) และยังไม่ฉีดใน session นี้ | `core` ของ genre 1 ใบ + `example` 1 ชิ้น | ≤ 650 token |
| ″ | มีสัญญาณ register (ผู้บริหาร ลูกค้า หัวหน้า ขอโทษ ปฏิเสธ) | `register` 1 ใบ | ≤ 150 token |
| ″ | prompt มีต้นฉบับอังกฤษ ≥ 200 ตัวอักษรและเป็นงานแปล | `translate.core` (ครั้งแรก) + `pattern` ที่ trigger ≤ 8 ใบ + TM ≥ 85% | ≤ 1,300 token |
| `PostToolUse` / `PreToolUse` lint hook (push) | lint เจอ warn/error | ผล lint เดิม + ❌/✅ ของ ≤ 3 กฎ | ≤ 400 token |
| บรรทัด `!` ใน SKILL.md | skill ทำงาน | **คงเดิม** (config + ศัพท์หลัก) ห้ามใส่ผล retrieval ที่เปลี่ยนตามงาน | เท่าเดิม |
| `/thai-translate`, `/thai-polish` | ผู้ใช้เรียก | ให้คำสั่งของ skill รัน `prep --file` / `lint` ในบรรทัด `!` ของคำสั่งนั้น | ≤ 1,300 token |
| `search`, `card`, `examples` (pull) | Claude หรือคนเรียกเอง | ตามที่ขอ | ตามตาราง 8.4 |

**กติการ่วม:** รวมทุกส่วนในหนึ่ง hook ไม่เกิน 4,000 ตัวอักษร (~1,400 token ไทย ห่างจากเพดาน 10,000 ตัวอักษร) · เขียนเป็นข้อเท็จจริง ("งานนี้ดูเป็น Jira ticket, การ์ด jira.core: …") ไม่ใช่คำสั่ง · จำ ID ที่ฉีดแล้วต่อ `session_id` ใน `CLAUDE_PLUGIN_DATA/sessions/` ลบไฟล์ที่เก่าเกิน 7 วัน · router เจอหลาย genre ให้เลือกตามลำดับ งานแปลหรือเกลา > ช่องทางที่ระบุชื่อ (Jira, Slack, อีเมล, สไลด์) > ประเภทเอกสาร และถ้าเกิน 2 genre ไม่ฉีด core (J)

router แบบ keyword ที่ลองเขียนจับ genre ที่ถูกได้ใน 27/30 prompt ของ bench แต่ prompt ส่วนใหญ่เจอ 2–4 genre พร้อมกัน และผู้วิจัยเขียน regex โดยดู prompt ชุดนี้ ผลจึงดีเกินจริง ต้องวัดกับโจทย์ชุดใหม่ (W, วัดเอง)

### 8.6 ลำดับการทำ

**P0 (ทำได้เลย ความเสี่ยงต่ำ)**

1. `tools/build_cards.py` + `assets/cards.jsonl` + anchor ใน `references/` + CI ตรวจความสดและขนาด (core ≤ 500, การ์ดอื่น ≤ 150 token, trigger ทุกตัวมีตัวอย่าง hit/miss แบบเดียวกับกฎ lint)
2. lint hook แนบ ❌/✅ ของกฎที่ flag ≤ 3 กฎ พร้อม ID
3. glossary: รูปผันอังกฤษตอนโหลด + คอลัมน์ `ambiguous` · คงการไม่ match ฝั่งไทยใน prompt hook
4. ใส่สารบัญบนไฟล์ reference ที่ยาวเกิน 100 บรรทัด (คำแนะนำทางการ ต้นทุนแทบศูนย์)

**P1 (ทำแล้ว A/B ก่อนเปิดเป็นค่าเริ่มต้น)**

5. prompt hook: genre router + `core` ครั้งเดียวต่อ session + `register` card
6. การ์ด `pattern` ของงานแปล + `prep` + ให้ prompt hook ยิงเมื่อมีต้นฉบับใน prompt
7. คำสั่ง `card`, `search`, `examples` + บรรทัดเดียวใน SKILL.md บอกว่ามี

**P2 (หลังมีข้อมูลจาก P1)**

8. คลังตัวอย่าง ≥ 10 ต่อ genre ที่คนไทยเขียนหรืออนุมัติ + `examples` ที่เลือกตาม metadata/MMR
9. `thai-learn` + `pref` / `tm` ตามหัวข้อ 7.4

**P3**

10. ถ้า A/B ยืนยันว่า hook ส่งเนื้อหาได้ไม่แพ้การอ่านไฟล์ ค่อยพิจารณาย่อตาราง genre ใน SKILL.md (524 token) แต่ต้องคิดถึง claude.ai ที่ไม่มี hook ด้วย

---

## 9. แผน A/B

### 9.1 offline eval (ไม่ต้องเรียก LLM, รันใน CI ได้)

- ทำชุด gold 50 prompt (30 ของ bench + 20 ใหม่ที่ไม่เคยใช้ปรับ regex) ระบุว่าควรฉีดการ์ดไหน แล้ววัด precision/recall ของ router และ trigger เป้า precision ≥ 0.9 recall ≥ 0.8 (J)
- false injection บน prompt อังกฤษล้วนต้องเป็น 0 token (ใช้ eval `no-trigger-english-code` ที่มีอยู่) (J)
- latency p95 ของ hook < 150 ms และขนาด output ไม่เกินงบในตาราง 8.5 (J)

### 9.2 online A/B ด้วย `tools/bench.py`

| แขน | เนื้อหา | ตอบคำถามอะไร |
|---|---|---|
| A | ตอนนี้ (v0.1 + prompt hook ศัพท์) | baseline |
| B | A + P0 + P1 แบบ push | การ์ดช่วยไหม |
| C | A + P0 + การ์ดแบบ pull อย่างเดียว (มีคำสั่ง ไม่มีการฉีด) | push ต่างจาก pull แค่ไหน |
| D | B แต่สุ่มการ์ดในงบ token เท่ากัน | ผลมาจากความตรงของการ์ด หรือแค่มีข้อความมากขึ้น (แบบเดียวกับโหมด random terminology ของ WMT) |

- โจทย์: 18 + 12 ของเดิม + 20 ใหม่ + session หลาย turn 6 ชุด (3–5 turn เพื่อวัด dedupe และ context ที่โต) + prompt อังกฤษล้วน 5 ข้อ
- รันซ้ำ 3 รอบต่อโจทย์ เพราะผลแกว่งระหว่างรอบ (Vilar: 516/1,000 ประโยคเปลี่ยนเกิน 1 BLEURT) (S)
- ตัวชี้วัด: judge แบบ blind สองลำดับ (มีอยู่แล้ว) · lint density · อัตราตรงคลังคำ (`terms-report`) · **อัตราละเมิดการ์ดที่ฉีด** (ผล lint ที่ ID ตรงกับการ์ดที่ฉีดไป) · token, turn และค่าใช้จ่ายจาก transcript · latency ของ hook · คนไทยตัดสินแบบ blind 1 ชุดย่อย
- สถิติ: sign test แบบจับคู่ต่อโจทย์ และ bootstrap ช่วงความเชื่อมั่นของค่าใช้จ่าย
- **เกณฑ์ตัดสินเปิด B เป็นค่าเริ่มต้น:** (1) judge รวม B ไม่แพ้ A (ชนะหรือเสมอ และแพ้ไม่เกิน 1 โจทย์จาก 50) (2) ค่าใช้จ่ายของงานที่ต้องอ่านไฟล์ genre ลดลง ≥ 15% (3) อัตราละเมิดการ์ดในงานแปลลดลง (4) prompt อังกฤษได้ 0 token (5) B ดีกว่า D ถ้า B ไม่ชนะ D แปลว่าเนื้อหาที่ดึงมายังไม่ตรงพอ ให้แก้ router/trigger ก่อน (J)

---

## 10. สิ่งที่ไม่แนะนำ และเหตุผล

| ไอเดีย | เหตุผลที่ไม่ทำตอนนี้ |
|---|---|
| embedding / vector search | ต้องมี model หรือ network ผิดข้อจำกัด และ query ของเราเป็นวลีตรงตัว ซึ่ง BM25 จับได้ดี (Anthropic: embedding มักพลาด identifier ตรงตัว) (S/J) |
| ship ไฟล์ inverted index | JSON ของ postings 558 KB แต่ build ใหม่ใช้แค่ 17–26 ms (S วัดเอง) |
| PyThaiNLP หรือตัวตัดคำใด ๆ | ผิดข้อจำกัด stdlib และตัวที่เร็วแม่นแค่ F1 0.67 (S) |
| ใส่ผล retrieval ในบรรทัด `!` ของ SKILL.md | เนื้อหาเปลี่ยนตามงานทำให้แนบ SKILL.md ซ้ำทั้งก้อนเมื่อ Claude เรียก skill ใหม่ (S) |
| match ศัพท์ฝั่งไทยใน prompt hook | +45 entry ใน 20/30 prompt ที่แทบไม่มีข้อมูลใหม่ (S วัดเอง) |
| stem คำอังกฤษฝั่ง query | false positive (`not` → `note`) ให้สร้างรูปผันฝั่งคลังแทน (S วัดเอง) |
| ค้นกฎสไตล์จาก prompt ด้วย BM25 แล้วฉีดอัตโนมัติ | ได้ hub และ distractor (หัวข้อ 4.4) (S วัดเอง) |
| ยัดคลังทั้งหมดเข้า context | ~88,000 token, plugin วางคลังใน system prompt ไม่ได้ และ compaction เก็บ skill แค่ 5,000 token แรก (S/J) |
| ให้ Claude เรียก `search` เป็นทางหลัก | Claude เรียกเครื่องมือเสริมเองน้อยมาก และทุกครั้งที่เรียกเสีย round trip (S วัดเอง, W ภายนอก) |
| เอา output ของ Claude เข้าคลังตัวอย่างอัตโนมัติ | ตัวอย่างแย่ชิ้นเดียวทำพังได้ และจะได้สำเนียงแปลของโมเดลกลับมาเป็นต้นแบบ (S/J) |

---

## 11. ข้อจำกัดของรอบนี้

- ไม่มีงานวิจัยที่วัด retrieval ของกฎสไตล์สำหรับภาษาไทยโดยตรง ข้อสรุปเรื่องการ์ดเป็น J ที่อิงงาน MT, RAG และเอกสาร Anthropic ต้องยืนยันด้วย A/B ในหัวข้อ 9
- ตัวเลข bench มาจาก 18 + 12 โจทย์ รอบเดียว และใช้ Claude เป็น judge
- prototype ใช้ heading และแถวตารางเป็นหน่วยการ์ดแบบอัตโนมัติ การ์ดที่เขียนตั้งใจ (core ≤ 500) จะมีขนาดและคุณภาพต่างไปจากนี้
- trigger regex ของงานแปลเป็นของร่างที่เขียนเร็ว ๆ เพื่อวัดขนาด ยังมี false positive (เช่น `you`, `-ly`) ต้องมีตัวอย่าง hit/miss แบบกฎ lint ก่อนใช้จริง
- ราคาต่อ token ประมาณจากตัวเลขใน transcript ไม่ได้อ่านจากหน้าราคาโดยตรง

---

## แหล่งอ้างอิง

**ศัพท์และ MT**
- Semenov et al. 2023, Findings of the WMT 2023 Shared Task on Machine Translation with Terminologies: https://aclanthology.org/2023.wmt-1.54
- WMT25 Terminology Translation Task: https://www2.statmt.org/wmt25/terminology.html · findings: https://aclanthology.org/2025.wmt-1.30.pdf
- Ghazvininejad et al. 2023, Dictionary-based Phrase-level Prompting (DiPMT): https://arxiv.org/abs/2302.07856
- Lu et al. 2024, Chain-of-Dictionary Prompting: https://arxiv.org/html/2305.06575v6
- Moslem et al. 2023, Adaptive Machine Translation with Large Language Models: https://aclanthology.org/2023.eamt-1.22
- Bergmanis & Pinnis 2021, Facilitating Terminology Translation with Target Lemma Annotations: https://arxiv.org/abs/2101.10035
- Lackner et al. 2025, Terminology-Augmented Generation and terminology formats: https://jdtl.padovauniversitypress.it/system/files/papers/jdtl_lackner_et_al_2025.pdf
- TAG preliminary study (CEUR Vol-3990): https://ceur-ws.org/Vol-3990/short10.pdf
- Lingo.dev, Retrieval Augmented Localization: https://lingo.dev/en/research/retrieval-augmented-localization · glossary retrieval: https://lingo.dev/en/engineering/rag-localization-glossary-retrieval
- Mu et al. 2023, Augmenting LLM Translators via Translation Memories: https://arxiv.org/abs/2305.17367
- Bulte & Tezcan 2019, Neural Fuzzy Repair: https://aclanthology.org/P19-1175/
- Koneru et al. 2023, Contextual Refinement of Translations: https://arxiv.org/abs/2310.14855

**การเลือกตัวอย่าง**
- Agrawal et al. 2023, In-context Examples Selection for Machine Translation: https://arxiv.org/abs/2212.02437
- Vilar et al. 2023, Prompting PaLM for Translation: https://aclanthology.org/2023.acl-long.859
- Zebaze et al. 2024, In-Context Example Selection via Similarity Search Improves Low-Resource MT: https://arxiv.org/abs/2408.00397
- Bertsch et al. 2024, In-Context Learning with Long-Context Models: https://arxiv.org/abs/2405.00200
- Liu et al. 2022, What Makes Good In-Context Examples for GPT-3?: https://aclanthology.org/2022.deelio-1.10
- Levy et al. 2023, Diverse Demonstrations Improve In-context Compositional Generalization: https://arxiv.org/abs/2212.06800
- Zhao et al. 2021, Calibrate Before Use: https://arxiv.org/abs/2102.09690
- Gao & Das 2024, Customizing Language Model Responses with Contrastive In-Context Learning: https://arxiv.org/abs/2401.17390
- Zhang et al. 2024, In-Context Principle Learning from Mistakes (LEAP): https://arxiv.org/abs/2402.05403
- Anthropic, Use examples (multishot prompting): https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/multishot-prompting

**การค้นภาษาไทยและ lexical retrieval**
- Ogundepo et al. 2022, Better Than Whitespace: IR for Languages without Custom Tokenizers: https://arxiv.org/abs/2210.05481
- Zhang et al. 2022, MIRACL: https://arxiv.org/abs/2210.09984
- On the Use of Words and N-grams for Chinese Information Retrieval: https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/words_ngrams_chinese_learning.pdf
- McNamee & Mayfield, character n-gram tokenization (SIGIR 2008 poster): https://userpages.cs.umbc.edu/nicholas/601/SIGIR08-Poster.pdf
- A Survey of Automatic Indexing Techniques for Thai Text Documents: https://ph01.tci-thaijo.org/index.php/IT_Journal/article/view/54142
- Chormai et al. 2019, AttaCut: https://arxiv.org/abs/1911.07056
- bm25s: https://pypi.org/project/bm25s
- Thai-English cross-language transliterated word retrieval (จุฬาฯ): https://www.cp.eng.chula.ac.th/~somchai/spj/papers/ThaiText/ncsec98-clir.pdf · https://digital.car.chula.ac.th/chulaetd/21442
- Cormack et al. 2009, Reciprocal Rank Fusion: https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf
- Carbonell & Goldstein 1998, MMR: https://people.eng.unimelb.edu.au/ammoffat/sigir98/abstracts/carbonell.html

**context engineering**
- Liu et al. 2024, Lost in the Middle (TACL): https://aclanthology.org/2024.tacl-1.9
- Shi et al. 2023, LLMs Can Be Easily Distracted by Irrelevant Context: https://arxiv.org/abs/2302.00093
- Chroma 2025, Context Rot: https://www.trychroma.com/research/context-rot
- Levy et al. 2024, Same Task, More Tokens: https://aclanthology.org/2024.acl-long.818
- Jin et al. 2025, Long-Context LLMs Meet RAG: https://arxiv.org/abs/2410.05983
- Anthropic, Effective context engineering for AI agents: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Anthropic, Equipping agents for the real world with Agent Skills: https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- Anthropic, Skill authoring best practices: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- Anthropic, Writing effective tools for agents: https://www.anthropic.com/engineering/writing-tools-for-agents
- Anthropic, Advanced tool use (Tool Search Tool): https://www.anthropic.com/engineering/advanced-tool-use
- Anthropic, Contextual Retrieval: https://www.anthropic.com/news/contextual-retrieval
- Anthropic, Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Claude Code, Skills: https://code.claude.com/docs/en/skills
- Claude Code, Hooks: https://code.claude.com/docs/en/hooks
- Gan et al. 2025, RAG-MCP: https://arxiv.org/abs/2505.03275
- Vercel, AGENTS.md outperforms skills in our agent evals: https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals

**translation memory และความจำจากผู้ใช้**
- Translation memory basics, fuzzy match threshold (Mainz): https://ecolotrain.uni-mainz.de/en/courses/translation-memory/translation-memories-1/tm-1-basic-features-of-tm-tools-2/10
- Madaan et al. 2022, MemPrompt: https://arxiv.org/abs/2201.06009
- Gao et al. 2024, Aligning LLM Agents by Learning Latent Preference from User Edits (CIPHER): https://www.microsoft.com/en-us/research/publication/aligning-llm-agents-by-learning-latent-preference-from-user-edits/

**ในโปรเจกต์นี้**
- research 04 (หลักฐานเรื่องตัวอย่าง, feedback เฉพาะจุดของ Kunilovskaya et al., white bear): `docs/research/04-llm-principles-ai-isms.md`
- ผล bench: `bench/results/2026-10-23/`, `bench/results/terms-2026-10-23/`
