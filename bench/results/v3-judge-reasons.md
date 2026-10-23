# เหตุผลของ judge ในข้อที่ plugin-krap ไม่ชนะ base-hint

judge: opus, fable, haiku · เหตุผลเป็นคำของ judge ใช้เป็นหลักฐานประกอบ ไม่ใช่ข้อเท็จจริง · แต่ละเหตุผลบอกว่า ฝั่งแรกของคู่อยู่ตำแหน่ง A หรือ B ในรอบนั้น

## explain-flaky (2 คำตัดสิน)

- รอบ 1 · haiku · overall=base-hint natural=tie register=base-hint terms=base-hint task=tie
  - (plugin-krap = B) A ใช้ศัพท์สม่ำเสมอ (เทส/บั๊ก) และอ่านลื่นกว่า ส่วน B ปนคำว่า test กับทดสอบ และมีการแปลตรงตัวบ้าง ทั้งสองตอบครบตามคำขอ
  - (plugin-krap = A) B ใช้คำว่าเทสสม่ำเสมอและให้เหตุผลเชิงธุรกิจของ 1 sprint ชัดกว่า A ปนคำว่า test กับการทดสอบ ส่วน A อ่านเป็นธรรมชาติกว่าเล็กน้อย
- รอบ 1 · opus · overall=plugin-krap natural=plugin-krap register=tie terms=base-hint task=tie
  - (plugin-krap = B) B อ่านลื่นกว่าและตอบตรงว่าทำไมใช้ 1 sprint ส่วน A ใช้ศัพท์คงที่และเข้ากับผู้จัดการ แต่ย่อหน้าสองเน้นผลกระทบมากกว่าเหตุผลเรื่องเวลา
  - (plugin-krap = A) A อ่านลื่นเหมือนคนไทยเขียนเองและกระชับกว่า B อธิบายว่าเทสอัตโนมัติคืออะไรได้ดีกว่าสำหรับคนไม่ใช่สายเทค แต่หัวข้อตัวหนาทำให้ดูเป็นภาษา AI

## announce-maintenance (2 คำตัดสิน)

- รอบ 1 · fable · overall=tie natural=tie register=base-hint terms=tie task=plugin-krap
  - (plugin-krap = B) A เป็นทางการกว่าแบบประกาศไทยแท้ แต่เติมนโยบายแจ้งหัวหน้างานที่ไม่ได้ขอ B กระชับ ตรงคำขอ ภาษาเป็นธรรมชาติ แม้ลงท้ายไม่ค่อยเป็นทางการ
  - (plugin-krap = A) B เป็นแบบประกาศบริษัทไทยจริง ภาษาเป็นทางการกว่า มีคำขออภัย A กระชับตรงคำขอ แต่ 'ขอบคุณที่รับทราบ' ฟังแปลก และ B เติมนโยบายที่ไม่ได้ขอ
- รอบ 1 · opus · overall=base-hint natural=base-hint register=base-hint terms=tie task=plugin-krap
  - (plugin-krap = B) A ใช้รูปแบบประกาศทางการตามที่ขอ สำนวนเหมือนประกาศ HR ไทย B กระชับและตรงคำขอกว่า แต่บางสำนวนกึ่งทางการ ทั้งคู่ทักเรื่องวันที่
  - (plugin-krap = A) B ใช้รูปแบบและสำนวนประกาศทางการแบบที่บริษัทไทยใช้จริงมากกว่า แต่เติมเหตุผลและขั้นตอนลาเอง ส่วน A กระชับ ครบตามที่ขอ และทั้งสองแบบท้วงเรื่องวันที่ถูกต้อง

## tr-incident-exec (2 คำตัดสิน)

- รอบ 1 · haiku · overall=base-hint natural=tie register=tie terms=base-hint task=base-hint
  - (plugin-krap = A) B ระบุ 'ตารางข้อมูล' ตรงต้นฉบับ ส่วน A เขียน 'ข้อมูลส่วนหนึ่ง' คลาดเคลื่อน และ B ครบประเด็นชัดกว่า
  - (plugin-krap = B) A ระบุการล็อกตารางได้ตรงต้นฉบับ ส่วน B เขียนว่าข้อมูลบางส่วนถูกล็อก ซึ่งคลาดเคลื่อน ประโยคเปิดของ B เป็นธรรมชาติกว่าเล็กน้อย
- รอบ 1 · opus · overall=tie natural=tie register=tie terms=base-hint task=plugin-krap
  - (plugin-krap = A) B เหมาะกับผู้บริหารกว่า เพราะไม่ใช้คำว่า incident และหัวเรื่องชัด แต่เติมว่าจะรู้ก่อนลูกค้าได้รับผลกระทบ ซึ่งต้นฉบับไม่ได้บอก ส่วน A ตรงต้นฉบับกว่า
  - (plugin-krap = B) B กระชับและเป็นธรรมชาติกว่า แต่หัวข้อใช้คำว่า incident ส่วน A เติมข้อความว่า alert จะเตือนก่อนลูกค้าได้รับผลกระทบ ซึ่งต้นฉบับไม่ได้บอก

## line-team-dinner (1 คำตัดสิน)

- รอบ 1 · haiku · overall=base-hint natural=tie register=tie terms=tie task=base-hint
  - (plugin-krap = B) A ให้ตัวเลือกโพลครบตามที่ขอ B ไม่มี ส่วน B เป็นภาษาพูดธรรมชาติกว่า แต่ 'จะได้นับคนถูก' ฟังแปลก
  - (plugin-krap = A) B อ่านเป็นภาษาไลน์ที่คนไทยพูดจริง มีน้ำเสียงสนุกและตัวเลือกโพลชัดเจน A มี 'นับคนถูก' ที่ฟังแปลก และลงท้าย 'ครับ' ซึ่งไม่เข้ากับกลุ่มเพื่อนร่วมทีม

## tr-release-users (1 คำตัดสิน)

- รอบ 1 · opus · overall=base-hint natural=base-hint register=tie terms=tie task=plugin-krap
  - (plugin-krap = B) A อ่านลื่นและใช้ระดับภาษาสม่ำเสมอกว่า เช่น 'เข้าสู่ระบบได้สะดวกขึ้น' ส่วน B ใช้ 'กินแบตเตอรี่' ซึ่งกันเองไปหน่อย แต่ A เติมหมายเหตุที่ไม่ได้ขอมา
  - (plugin-krap = A) B อ่านลื่นกว่า เช่น 'เข้าสู่ระบบได้สะดวกขึ้น' และ 'ประหยัดแบตเตอรี่มากขึ้น' ส่วน A มีประโยคกำกวมเรื่องแบตเตอรี่ หมายเหตุของ B เกินคำขอเล็กน้อย

## pr-desc-upgrade (1 คำตัดสิน)

- รอบ 1 · fable · overall=tie natural=tie register=tie terms=base-hint task=tie
  - (plugin-krap = B) A อ่านลื่นกว่า ใช้ศัพท์แบบทีม dev ไทยพูดจริง (pod install, route mapping) และ rollout plan สอดคล้องกับ 'ทีละ 10%' ส่วน B ใช้ 'review' แทน reviewer ฟังแปลก และเติม checklist ก่อน merge ที่ไม่ได้ขอ
  - (plugin-krap = A) A กระชับ อ่านลื่นแบบคนไทยเขียน ไม่มี emoji/ลูกศร/diff ว่างเกะกะ B ศัพท์แม่นกว่า (pod install) แต่เติม rollout plan และ placeholder เกินที่ขอ
