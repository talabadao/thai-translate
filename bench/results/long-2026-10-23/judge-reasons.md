# เหตุผลของ judge ในข้อที่ plugin-krap ไม่ชนะ base-hint

judge: opus, fable · เหตุผลเป็นคำของ judge ใช้เป็นหลักฐานประกอบ ไม่ใช่ข้อเท็จจริง · แต่ละเหตุผลบอกว่า ฝั่งแรกของคู่อยู่ตำแหน่ง A หรือ B ในรอบนั้น

## long-mom-from-thread (3 คำตัดสิน)

- รอบ 1 · fable · overall=base-hint natural=base-hint register=tie terms=base-hint task=tie
  - (plugin-krap = A) B ใช้ศัพท์แบบทีม dev พูดจริง (maintenance window, upload slip, model ฝั่ง app) สม่ำเสมอกว่า A ที่แปลบางคำเป็นไทยจนแปลก เนื้อหาครบถ้วนทั้งคู่
  - (plugin-krap = B) A เก็บศัพท์แบบที่ทีม dev พูดจริง (maintenance window, campaign, model) ส่วน B แปลเป็น ปิดปรับปรุงระบบ/แคมเปญ/โมเดล ฟังแข็ง เนื้อหาครบใกล้กัน
- รอบ 1 · opus · overall=tie natural=tie register=tie terms=base-hint task=tie
  - (plugin-krap = A) ทั้งสองแบบครบและแปลงวันที่ถูก แต่ B ใช้ศัพท์ที่ทีม dev พูดจริงอย่างสม่ำเสมอ ส่วน A แปลบางคำ เช่น maintenance window เป็นปิดปรับปรุงระบบ
  - (plugin-krap = B) ทั้งคู่เป็นธรรมชาติ A ใช้ศัพท์ทีม dev สม่ำเสมอกว่า แต่ B ชี้ว่างานแก้ model ฝั่งแอปยังไม่มี owner และไม่มี milestones ซ้ำซ้อน
- รอบ 2 · opus · overall=tie natural=tie register=tie terms=base-hint task=tie
  - (plugin-krap = A) B ใช้ศัพท์ตามที่ทีมพูดจริงได้ดีกว่า แต่ A จัด action items ได้ตรงกว่า ส่วน B ปน milestone และส่วนความเสี่ยงที่ไม่ได้ขอไว้ด้วย
  - (plugin-krap = B) ทั้งสองครบถ้วนและถูกต้องใกล้เคียงกัน แต่ A ใช้ศัพท์ code, app, model, campaign แบบที่ทีมพูดจริงอย่างสม่ำเสมอ ส่วน B ปนคำทับศัพท์ไทยกับอังกฤษ

## long-rewrite-mt (3 คำตัดสิน)

- รอบ 1 · fable · overall=base-hint natural=tie register=tie terms=base-hint task=tie
  - (plugin-krap = A) ทั้งคู่ลื่นและครบ แต่ B ใช้ PR ตามที่ทีมพูดจริง ส่วน A เขียน pull request เต็มทุกครั้งซึ่งผิดจากที่ขอ B มี note เกินเล็กน้อย
  - (plugin-krap = B) A ใช้ PR ตามที่ทีมพูดจริงและผู้ใช้ขอ B เขียน pull request เต็มทุกครั้งฟังไม่เหมือน dev ไทย สำนวน A ลื่นกว่าเล็กน้อย
- รอบ 1 · opus · overall=base-hint natural=base-hint register=tie terms=base-hint task=tie
  - (plugin-krap = A) B ใช้ PR และ screenshot แบบที่ dev พูดจริง และใช้ 'โทรคุยกัน' ซึ่งลื่นกว่า A ที่เขียน 'คุยกันทางโทร' ทั้งสองฉบับมีกฎครบเท่ากัน
  - (plugin-krap = B) A ใช้ PR และ code review ตามที่ทีมพูดจริง ส่วน B เขียน pull request เต็มทั้งฉบับ และ 'ย้ายไปคุยกันทางโทร' ยังแข็งกว่า 'โทรคุยกัน' ของ A
- รอบ 2 · opus · overall=plugin-krap natural=plugin-krap register=tie terms=base-hint task=tie
  - (plugin-krap = A) A ลื่นกว่าเล็กน้อย เช่น "บั๊กหลุดขึ้น production" ส่วน B มี "ทางโทรศัพท์หรือ call" ซ้ำซ้อน B ใช้ศัพท์ screenshot และ Jira ticket เป็นธรรมชาติกว่า ทั้งคู่ครบทุกข้อ
  - (plugin-krap = B) ทั้งคู่ครบและถูกต้อง B สำนวนลื่นกว่า กระชับ ไม่ซ้ำซ้อน A ใช้ศัพท์ dev ดีกว่าเล็กน้อย เช่น screenshot แต่มีจุดเยิ่นเย้อ เช่น โทรศัพท์หรือ call

## long-postmortem (3 คำตัดสิน)

- รอบ 1 · fable · overall=tie natural=tie register=tie terms=base-hint task=plugin-krap
  - (plugin-krap = B) B timeline วันพุธเรียงถูกและครบ (A สลับ 10:30/10:15 และตก 09:20) แต่ B สะกด แท็ก/ซัพพอร์ต ปนกับ tag ไม่คงที่
  - (plugin-krap = A) B ใช้ศัพท์แบบทีม dev ไทย (prod, DB, tag, client timeout) อ่านลื่นกว่า A แปลเกิน เช่น ซัพพอร์ต แท็ก และแปล client เป็นลูกค้าผิด แต่ B เรียง timeline พุธสลับและเติมส่วนเสริมเยอะ
- รอบ 1 · opus · overall=plugin-krap natural=tie register=tie terms=base-hint task=plugin-krap
  - (plugin-krap = B) B ครบและตรงโน้ตกว่า แต่แปล client เป็นลูกค้าผิด และปนแท็ก/tag; A เรียง timeline 14/10 ผิดลำดับ และอ้าง 61% เป็นค่าต่ำสุด
  - (plugin-krap = A) A ถูกต้องและกระชับกว่า ส่วน B เรียง timeline วันพุธผิด เรียก 61% ว่าค่าต่ำสุด และเติมส่วนที่ไม่ได้ขอเยอะ แต่ A แปล client timeout เป็น "ฝั่งลูกค้า" ผิดความหมาย
- รอบ 2 · opus · overall=base-hint natural=tie register=tie terms=base-hint task=base-hint
  - (plugin-krap = B) B แปล 'timeout ฝั่ง client' เป็น 'ฝั่งลูกค้า' ผิดความ และประมาณเวลาว่า 'ราว 20 นาที' ขัดคำสั่งห้ามปัด ส่วน A ตัวเลขแม่นกว่า แม้มีส่วนเสริมเกินขอ
  - (plugin-krap = A) A แปล timeout ฝั่ง client ผิดเป็น 'ฝั่งลูกค้า' ใช้แท็ก/tag ปนกัน และปัดตัวเลขเป็น 'ราว 20 นาที' ส่วน B ตัวเลขแม่นและสม่ำเสมอกว่า

## long-email-client-change (2 คำตัดสิน)

- รอบ 1 · fable · overall=base-hint natural=base-hint register=tie terms=base-hint task=tie
  - (plugin-krap = B) A เรียกชื่อลูกค้าชัดไม่กำกวม ศัพท์คงเส้นคงวา B ใช้ 'ทางบริษัท' กำกวม 'กราฟ Gantt' แปลก แต่เปิดด้วยสรุปและลงท้ายเป็นทางการกว่า
  - (plugin-krap = A) B เรียกลูกค้าว่า ทองพูน รีเทล ชัดเจน ศัพท์คงที่แบบที่ทีมไทยใช้ A ใช้ ทางบริษัท กำกวม และ กราฟ Gantt/เทรน/คอล ไม่สม่ำเสมอ แม้ B เติมประโยคเองเล็กน้อย
- รอบ 1 · opus · overall=tie natural=base-hint register=base-hint terms=tie task=plugin-krap
  - (plugin-krap = B) B ขึ้นต้นด้วยประเด็นหลัก ระบุผู้รับผิดชอบทุกข้อ และไม่แต่งข้อมูลเพิ่ม แต่คำว่า 'ทางบริษัท' กำกวม ส่วน A แต่งช่วง 1–5 ก.พ. เอง
  - (plugin-krap = A) B เรียกลูกค้าว่าทองพูน รีเทลชัดเจนและอธิบายเหตุผลโดยไม่โยนความผิด A ใช้ "ทางบริษัท" แทนลูกค้าจนกำกวม แต่ B เติมช่วง 1–5 ก.พ. และให้ยอมรับเป็นลายลักษณ์อักษรเอง

## long-slides-qbr (2 คำตัดสิน)

- รอบ 1 · fable · overall=base-hint natural=base-hint register=tie terms=tie task=base-hint
  - (plugin-krap = A) A ประโยคเปิดพิมพ์ตก และเติมตัวเลขส่วนต่าง/ผู้ตัดสินใจเองที่ไม่ได้ให้มา B ใช้ตัวเลขตรงเป๊ะ มีเวลาต่อหน้า โน้ตพูดลื่นเป็นธรรมชาติ
  - (plugin-krap = B) A ครบ 12 หน้า แยก title/บน slide/notes ชัด ใช้ตัวเลขตามที่ให้เป๊ะ ส่วน B เติมตัวเลขคำนวณเอง ใส่คอลัมน์ผู้ตัดสินใจที่ไม่ได้ขอ และมีสำนวนแปลเช่น "120,000 ผู้ใช้"
- รอบ 1 · opus · overall=base-hint natural=base-hint register=base-hint terms=tie task=base-hint
  - (plugin-krap = A) B แยกข้อความบน slide กับ speaker notes ชัด ใช้ 'ดิฉัน' เหมาะกับคนพูด และไม่คำนวณตัวเลขเพิ่ม ส่วน A ประโยคเปิดสะดุดและเติมตัวเลขส่วนต่างที่ไม่ได้ขอ
  - (plugin-krap = B) A ใช้ตัวเลขตามที่ให้ทุกตัว ภาษาลื่นไหล ส่วน B คำนวณส่วนต่างเพิ่มเอง ระบุผู้ตัดสินใจที่ไม่มีในข้อมูล และประโยคเปิดขาดคำจนอ่านไม่รู้เรื่อง

## long-tr-help-article (1 คำตัดสิน)

- รอบ 1 · opus · overall=base-hint natural=plugin-krap register=base-hint terms=tie task=base-hint
  - (plugin-krap = A) A กระชับและเป็นธรรมชาติกว่า แต่บรรทัดนำหน้าที่มี 'ครับ/ค่ะ' สับสน B น้ำเสียงเป็นมิตรสุภาพตรงโจทย์ แปลครบกว่า แม้หมายเหตุท้ายจะเกินมา
  - (plugin-krap = B) A สุภาพเป็นมิตรกว่าและแปลครบ แต่มีหมายเหตุท้ายเกินมา B กระชับเป็นธรรมชาติ แต่ห้วนไป ตกประโยคนำ และแปล affected เป็นเสียหายผิดความ

## long-tr-design-doc (1 คำตัดสิน)

- รอบ 2 · opus · overall=base-hint natural=base-hint register=tie terms=base-hint task=base-hint
  - (plugin-krap = B) A ใช้ศัพท์แบบที่ dev ไทยพูดจริงและคงที่ทั้งเอกสาร B สลับ offline/ออฟไลน์ และ queue/คิว มีสำนวนแปลแข็ง เช่น coverage หลุด และ request ถาโถม เติมคำนำหน้าที่ไม่ได้ขอ และเติมคำว่า มัก ซึ่งไม่มีในต้นฉบับ
  - (plugin-krap = A) B ใช้ศัพท์แบบ dev ไทยพูดจริงสม่ำเสมอ เช่น user, server, queue ส่วน A แปลเป็นไทยหลายคำ มีสำนวนแปลอย่าง 'ถาโถม' และมีคำนำที่ไม่ได้ขอ

## long-blog-post (1 คำตัดสิน)

- รอบ 2 · opus · overall=plugin-krap natural=tie register=tie terms=base-hint task=plugin-krap
  - (plugin-krap = B) ภาษาเป็นธรรมชาติพอกัน A ใช้ PR ตามที่ dev พูดจริง แต่แต่งรายละเอียดเป็นข้อเท็จจริงของทีมเอง ส่วน B แจ้งจุดที่อนุมานไว้ชัด
  - (plugin-krap = A) B ลื่นและใช้ศัพท์แบบ dev (PR, rerun) แต่แต่งรายละเอียดเองเป็นข้อเท็จจริง เช่น greedy, -read-only, เหตุผลเรื่องเครื่องเดียว ส่วน A ยึดโน้ตและบอกจุดที่อนุมาน
