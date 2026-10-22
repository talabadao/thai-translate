---
type: regex
pattern: 'ตรวจสอบให้แน่ใจ|อย่าลังเล|ในยุคปัจจุบัน|ในยุคดิจิทัล|หวังว่า.{0,25}(เป็นประโยชน์|ช่วยได้)|ยกระดับ|ขับเคลื่อน|ไร้รอยต่อ|ขอบคุณสำหรับความช่วยเหลือ|ทำการ|ถูก[^\n]{1,25}โดย(?!เฉพาะ|ตรง|รวม|ทั่วไป)|หวังว่าอีเมลฉบับนี้|ขออภัยเป็นอย่างสูง|กราบขออภัย'
match: not_contains
target: last_message
---

Fails if the final answer contains AI-sounding or translated Thai patterns.
