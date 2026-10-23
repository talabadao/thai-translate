---
type: regex
pattern: '^(?![^\n]*["“”])[^\n]*?(?:ตรวจสอบให้แน่ใจ|อย่าลังเล|ในยุคปัจจุบัน|ในยุคดิจิทัล|หวังว่า.{0,25}(เป็นประโยชน์|ช่วยได้)|ยกระดับ|ขับเคลื่อน|ไร้รอยต่อ|ขอบคุณสำหรับความช่วยเหลือ|(?<!วัน)(?<!เวลา)ทำการ|ถูก[^\n]{1,25}โดย(?!เฉพาะ|ตรง|รวม|ทั่วไป)|อย่างไรก็ตาม|ได้รับการ)'
flags: m
match: not_contains
target: last_message
---

Fails if the final answer contains AI-sounding or translated Thai patterns outside quoted text (the list of changes may quote the original).
