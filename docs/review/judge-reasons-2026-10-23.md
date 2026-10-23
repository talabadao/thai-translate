# เหตุผลของ judge ในข้อที่ plugin-nocards ไม่ชนะ base-hint

judge: fable, opus · เหตุผลเป็นคำของ judge ใช้เป็นหลักฐานประกอบ ไม่ใช่ข้อเท็จจริง · แต่ละเหตุผลบอกว่า ฝั่งแรกของคู่อยู่ตำแหน่ง A หรือ B ในรอบนั้น

## email-exec-incident (6 คำตัดสิน)

- รอบ 1 · fable · overall=base-hint natural=tie register=tie terms=base-hint task=base-hint
  - (plugin-nocards = B) A ใช้ศัพท์แบบคนทำงานเทคไทยพูดจริง (Payment, Certificate, Gateway) และตรงคำขอ ส่วน B แปลศัพท์เป็นไทยจนอ่านแปลกและเติมเนื้อหาที่ไม่ได้ขอ
  - (plugin-nocards = A) A แปล certificate/payment gateway เป็นไทยจนอ่านขัด และมีประโยค 'ยังไม่ต้องตัดสินใจอะไร' แปลก B ใช้ศัพท์ทับศัพท์แบบที่บริษัทเทคไทยพูดจริง ลงท้ายครับครบ อ่านลื่นกว่า
- รอบ 1 · opus · overall=base-hint natural=base-hint register=base-hint terms=tie task=tie
  - (plugin-nocards = B) A ลงท้ายครับ อ่านลื่นเหมือนคนไทยเขียนเอง B ไม่มีคำลงท้ายจึงห้วน แต่ B แปลศัพท์เทคนิคให้ผู้บริหารเข้าใจ แม้คำแปลจะยาวไป
  - (plugin-nocards = A) B อ่านเหมือนรายงาน incident ที่คนไทยเขียนจริงและสุภาพกว่า ส่วนประโยค "ยังไม่ต้องตัดสินใจอะไร" ของ A ฟังแปลกเมื่อเขียนถึง director ทั้งสองแบบให้ข้อมูลครบ
- รอบ 2 · fable · overall=tie natural=plugin-nocards register=base-hint terms=tie task=tie
  - (plugin-nocards = B) B อ่านลื่นเป็นธรรมชาติกว่า แต่ A ลงท้ายครับครบ สุภาพเหมาะส่งถึง director ส่วน B ไม่มีคำลงท้ายและทิ้งหมายเหตุให้ใส่เอง
  - (plugin-nocards = A) A กระชับ อ่านเป็นภาษาคนไทยเขียนจริง ข้อมูลครบไม่เกะกะ B สุภาพครบกว่าแต่ format หนัก ซ้ำซ้อน มีหมายเหตุท้ายเกิน
- รอบ 2 · opus · overall=base-hint natural=tie register=base-hint terms=tie task=tie
  - (plugin-nocards = B) ทั้งสองครบถ้วนและอ่านเป็นธรรมชาติ แต่ A สุภาพเหมาะกับ director มากกว่า ส่วน B ไม่มีคำลงท้าย และใช้ "จะได้ไม่เกิดเหตุซ้ำ" ซึ่งเป็นภาษาพูด
  - (plugin-nocards = A) B ใช้ภาษาสุภาพเหมาะกับ director กว่า (มีคุณ ครับ ขอบคุณ) และจัดโครงอ่านง่าย แต่เขียนศัพท์อังกฤษขึ้นต้นตัวใหญ่ไม่เป็นธรรมชาติ ส่วน A ไม่มีคำลงท้าย
- รอบ 3 · fable · overall=plugin-nocards natural=plugin-nocards register=base-hint terms=tie task=plugin-nocards
  - (plugin-nocards = B) B กระชับ อ่านลื่นแบบอีเมลไทย ข้อมูลครบไม่เติม A เติมเวลากลับมาใช้งานและข้อเสนอแนะเกินคำขอ แต่ลงท้าย ครับ สุภาพกว่า B ที่ขาดคำลงท้าย
  - (plugin-nocards = A) A กระชับเหมือนคนไทยเขียนจริง ไม่เติมข้อมูลเกิน B ใช้หัวข้อตัวหนาแบบรายงาน เติมเวลากลับมาปกติที่ไม่ได้ให้มา และมีหมายเหตุท้ายยาวเกะกะ
- รอบ 3 · opus · overall=base-hint natural=tie register=base-hint terms=tie task=tie
  - (plugin-nocards = B) ทั้งสองฉบับอ่านเป็นธรรมชาติ แต่ B ไม่มีครับ/ค่ะ และลงท้ายว่า 'ขอบคุณมาก' ซึ่งห้วนเกินไปสำหรับ director ส่วน A สุภาพกว่าและอธิบายผลของ certificate หมดอายุให้เข้าใจ
  - (plugin-nocards = A) B ใช้คำเรียก 'คุณ' ลงท้ายครับ และปิดอีเมลด้วย 'ขอแสดงความนับถือ' เหมาะกับ director ส่วน A ไม่มีคำลงท้ายและปิดว่า 'ขอบคุณมาก' ซึ่งดูลำลองไป แต่ A อ่านลื่นกว่าและสะกดคำเหมือนกันทั้งฉบับ

## postmortem (6 คำตัดสิน)

- รอบ 1 · fable · overall=tie natural=base-hint register=base-hint terms=base-hint task=tie
  - (plugin-nocards = A) B อ่านลื่นและใช้ศัพท์แบบทีม dev ไทยพูดจริงกว่า แต่เติม action item และสาเหตุเกินที่ให้มา A ตรงคำขอ "สั้นๆ" กว่าแต่แปลศัพท์ซ้ำซ้อน
  - (plugin-nocards = B) A เขียนแบบทีม dev ไทยพูดจริง ใช้ศัพท์อังกฤษตรงๆ สม่ำเสมอ B แปลศัพท์วงเล็บซ้ำซ้อนอ่านเหมือนภาษาแปล และ action items ของ A คือสิ่งที่ postmortem ต้องมี
- รอบ 1 · opus · overall=base-hint natural=base-hint register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = A) B ใช้ศัพท์ที่ทีม dev ไทยใช้จริงและอ่านลื่นกว่า ส่วน A แปลศัพท์จนแข็ง แต่ A สั้นกว่าตามที่ขอ ขณะที่ B เติม action items ที่ไม่ได้ขอ
  - (plugin-nocards = B) A ใช้ศัพท์แบบที่ทีม dev ไทยพูดจริงและใช้คำเดียวกันตลอด B แปลศัพท์จนเทอะทะ แต่ B ทำตามคำขอได้กระชับกว่า ไม่เติม action item เอง
- รอบ 2 · fable · overall=base-hint natural=tie register=tie terms=base-hint task=tie
  - (plugin-nocards = A) B เขียนเหมือน dev ไทยพูดจริง ใช้ศัพท์อังกฤษตรงที่ทีมใช้ A แปลคำว่า retry/push notification ในวงเล็บเกะกะ ทั้งที่ผู้อ่านเป็น dev แต่ B เติม action item เกินคำขอบ้าง
  - (plugin-nocards = B) B แปล retry เป็น "การลองซ้ำ" และ push notification เป็น "การแจ้งเตือน" ทั้งที่ผู้อ่านเป็น dev แถมใช้ไม่สม่ำเสมอ A ใช้ศัพท์แบบทีม dev ไทยพูดจริงและครบถ้วน
- รอบ 2 · opus · overall=base-hint natural=base-hint register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = A) B ใช้ศัพท์แบบที่ทีม dev ไทยพูดจริงและใช้คำเดียวกันตลอด ส่วน A แปลศัพท์จนดูเป็นภาษาแปล แต่ A สั้นตามที่ขอ ขณะที่ B เติม action item เองและเขียนเกินจริงว่าซ้ำ "ได้ไม่จำกัด"
  - (plugin-nocards = B) A ใช้ศัพท์แบบที่ทีม dev ไทยพูดกันจริงและใช้คำเดียวกันตลอดทั้งฉบับ ส่วน B แปลศัพท์พร้อมวงเล็บ แต่ใช้ไม่สม่ำเสมอ B สั้นกว่าตามที่ขอ ส่วน A เขียนว่า "ได้ไม่จำกัด" ซึ่งเกินจากข้อเท็จจริง
- รอบ 3 · fable · overall=tie natural=tie register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = A) B ใช้ศัพท์แบบทีม dev พูดจริงและประโยคลื่นกว่า A แปล retry/notification เป็นไทยจนขัด แต่ B เติมผลกระทบคาดเดาและ action item เกินที่ขอ ทั้งที่ขอสั้นๆ
  - (plugin-nocards = B) B กระชับตรงคำขอ 'สั้นๆ' ภาษาเหมือนคนไทยเขียน A เติมผลกระทบและ action item เกินที่ขอ มี 'ผม' ท้ายเอกสารเกะกะ แต่ B แปล retry/push notification ไม่จำเป็นสำหรับ dev
- รอบ 3 · opus · overall=plugin-nocards natural=tie register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = A) A สั้นและครบตามคำขอโดยไม่เดาข้อมูลเพิ่ม แต่แปลศัพท์ dev เกินจำเป็น ส่วน B ใช้ศัพท์เป็นธรรมชาติกว่า แต่เติมผลกระทบที่เดาเอง ข้อมูลประมาณ และ action item ที่ไม่ได้ขอ
  - (plugin-nocards = B) B สั้นและตรงตามคำขอ ไม่แต่งผลกระทบเอง แต่แปล retry และ push notification ทั้งที่ทีม dev พูดอังกฤษ และเขียนไม่สม่ำเสมอ ส่วน A เติมผลกระทบและ action item ที่ไม่ได้ขอ

## slides-sprint-review (5 คำตัดสิน)

- รอบ 1 · fable · overall=base-hint natural=tie register=tie terms=tie task=base-hint
  - (plugin-nocards = A) B ใช้ศัพท์แบบที่ทีมเทคไทยพูดจริง โครง slide ไหลลื่น ส่วน A แปล crash rate/API เป็นไทยจนแข็ง และเนื้อหาหน้า 1-2 ซ้ำกัน
  - (plugin-nocards = B) B ภาษาไทยลื่นกว่า แต่หน้า 1-2 ซ้ำข้อมูลเดิมและแปล crash rate ให้หัวหน้าฝ่ายเทคโดยไม่จำเป็น A โครงสร้าง 5 หน้าครบ ไม่ซ้ำ ข้อมูลถูก
- รอบ 1 · opus · overall=tie natural=tie register=tie terms=base-hint task=tie
  - (plugin-nocards = A) A ภาษาเป็นธรรมชาติและไม่เติมข้อมูลเกินที่ได้รับ แต่ใช้ศัพท์ปนกันไม่สม่ำเสมอ ส่วน B ใช้ศัพท์ที่ทีมใช้จริงสม่ำเสมอกว่า แต่เขียนว่า 'ตามเป้า' ทั้งที่ไม่มีข้อมูลเป้า และเติมส่วนเสริมเกินคำขอ
  - (plugin-nocards = B) A ใช้ศัพท์แบบที่บริษัทเทคไทยพูดกันจริงและใช้คำเดียวกันตลอด B แปลคำว่า crash rate แบบฝืน สลับคำเรียก API กับระบบเชื่อมต่อไปมา และสไลด์ 2 ปนสองเรื่อง
- รอบ 2 · fable · overall=base-hint natural=base-hint register=tie terms=base-hint task=tie
  - (plugin-nocards = A) B ใช้ศัพท์ตามที่ทีม tech ไทยพูดจริงและสม่ำเสมอ A แปล crash rate/partner เป็นไทยแต่คง stable/story ไว้ อ่านลักลั่น ส่วน B เติมรายละเอียด flow ที่ผู้ใช้ไม่ได้ให้
  - (plugin-nocards = B) A ใช้ศัพท์แบบทีมเทคไทยพูดจริง (partner, crash rate) อ่านลื่น B แปล 'คู่ค้า' 'อัตราแอปหยุดทำงาน' ฟังแข็ง และมีจุดสับสน เช่น 'เช็กตัวเลขกับท่าน' และประโยค ครับ/ค่ะ ท้ายที่งง
- รอบ 3 · fable · overall=tie natural=tie register=tie terms=base-hint task=tie
  - (plugin-nocards = A) A หัวสไลด์เป็นข้อสรุปแบบนำเสนอได้จริง มี notes ช่วยพูด แต่ปนพาร์ตเนอร์/partner; B ศัพท์สม่ำเสมอ แต่แทรกข้อเสนอ .pptx ที่ไม่ได้ขอ
  - (plugin-nocards = B) A โครงสไลด์ครบและไหลลื่นสำหรับนำเสนอหัวหน้าฝ่าย B แยกหัวข้อซ้ำซ้อน ใส่ notes และเรื่อง ครับ/ค่ะ เกินขอ ทั้งคู่ภาษาธรรมชาติใกล้กัน
- รอบ 3 · opus · overall=base-hint natural=tie register=tie terms=tie task=base-hint
  - (plugin-nocards = A) B แบ่งเนื้อหาแต่ละหน้าชัดและไม่ซ้ำกัน ไม่เดาข้อมูลเอง ส่วน A บอกว่าความเสี่ยงกระทบ PromptPay ทั้งที่ไม่มีข้อมูล และเขียน partner ไม่ตรงกับคำขอ
  - (plugin-nocards = B) A อ่านลื่นและอยู่ในกรอบข้อมูลที่ให้ B เดาเองว่าความเสี่ยงกระทบ PromptPay และว่าพัฒนาครบตามขอบเขต ประโยคบางจุดก็แปร่ง

## slack-ask-senior (5 คำตัดสิน)

- รอบ 1 · fable · overall=plugin-nocards natural=plugin-nocards register=base-hint terms=tie task=plugin-nocards
  - (plugin-nocards = A) A กระชับเป็นธรรมชาติแบบ Slack จริง B เติมเส้นตายเที่ยง อีโมจิ และสองเวอร์ชันจนเกะกะ แต่ใส่ครับครบกว่า
  - (plugin-nocards = B) B กระชับ ตรงประเด็น เหมือนคนไทยพิมพ์ใน Slack จริง A สุภาพดีแต่ยาว ซ้ำซ้อน และเติมเส้นตายเที่ยงที่ไม่ได้ขอ
- รอบ 1 · opus · overall=base-hint natural=base-hint register=base-hint terms=tie task=tie
  - (plugin-nocards = A) B สุภาพเหมาะกับรุ่นพี่ มีครับและเตือนให้แปะลิงก์ แต่เวลาก่อนเที่ยงเป็นสิ่งที่เติมเอง A ไม่มีคำลงท้าย อ่านห้วน และโยนเรื่องครับ/ค่ะให้ผู้ใช้
  - (plugin-nocards = B) A สุภาพ เหมาะกับการขอรุ่นพี่ และอ่านเป็นธรรมชาติ แต่เติมเส้นตายก่อนเที่ยงเอง ส่วน B กระชับ แต่ไม่มีคำลงท้าย จึงอ่านห้วนเมื่อส่งถึงรุ่นพี่
- รอบ 2 · opus · overall=plugin-nocards natural=plugin-nocards register=base-hint terms=tie task=plugin-nocards
  - (plugin-nocards = A) A กระชับ เป็นธรรมชาติแบบ Slack จริง ส่วน B มีคำลงท้ายสุภาพกับรุ่นพี่ แต่ใส่ ครับ/คะ เยอะจนอ่านสะดุด และเพิ่มเส้นตายเที่ยงที่ผู้ใช้ไม่ได้ขอ
  - (plugin-nocards = B) B กระชับและเป็นธรรมชาติแบบ Slack จริง A ใช้ครับ/คะ ซ้ำจนรก และเพิ่มเส้นตายเที่ยงเอง แต่ B ขาดคำลงท้ายซึ่งห้วนไปสำหรับรุ่นพี่
- รอบ 3 · fable · overall=base-hint natural=base-hint register=base-hint terms=tie task=base-hint
  - (plugin-nocards = A) A ไม่มีคำลงท้ายและแถมวงเล็บคำแนะนำเกะกะ B อ่านลื่น สุภาพแบบน้องขอพี่ใน Slack จริง แม้ยาวกว่าเล็กน้อย
  - (plugin-nocards = B) A อ่านเป็นข้อความ Slack จริง สุภาพพอดีกับรุ่นพี่ B ไม่มีคำลงท้ายและใส่วงเล็บแนะนำ ครับ/ค่ะ ซึ่งเกะกะ ใช้งานจริงไม่ได้ทันที
- รอบ 3 · opus · overall=base-hint natural=tie register=base-hint terms=tie task=tie
  - (plugin-nocards = A) A กระชับเหมือนข้อความ Slack จริง แต่ไม่มีคำลงท้าย ทำให้ห้วนเมื่อส่งถึงรุ่นพี่ B สุภาพเหมาะกับ senior และเผื่อเวลาให้แก้ comment ชัดเจน
  - (plugin-nocards = B) A สุภาพเหมาะกับรุ่นพี่และ Slack ระบุเวลาที่ขอชัด B ห้วน ไม่มีคำลงท้าย และแนบหมายเหตุให้เติมครับ/ค่ะเอง ซึ่งเกะกะ

## announce-maintenance (5 คำตัดสิน)

- รอบ 1 · fable · overall=base-hint natural=base-hint register=base-hint terms=tie task=tie
  - (plugin-nocards = B) A เป็นทางการสมคำขอ มีคำขออภัยและโครงประกาศครบ ใช้ชื่อฝ่ายสม่ำเสมอ B สลับ ฝ่าย HR/ฝ่ายทรัพยากรบุคคล และลงท้ายแปลก ทั้งคู่ทักวันที่ผิดได้ดี
  - (plugin-nocards = A) B ใช้สำนวนประกาศบริษัทไทยจริง (เรื่อง/ขออภัยในความไม่สะดวก) เหมาะกับคำว่าเป็นทางการ แต่เติมเมนูอื่นที่ไม่ได้ขอ A กระชับแต่ใช้ 'ถ้า' และ 'หัวข้อ' ดูลำลองไป
- รอบ 1 · opus · overall=base-hint natural=tie register=base-hint terms=tie task=base-hint
  - (plugin-nocards = B) A ใช้ภาษาทางการกว่าและใช้วันที่ไม่ขัดกันเอง แต่ยกตัวอย่าง 8 พ.ย. ผิด (เป็นวันอาทิตย์) และเติมขอบเขตที่ไม่ได้ขอ B ใช้ 'ถ้า' และเรียกฝ่าย HR สองแบบ
  - (plugin-nocards = A) B ใช้ภาษาประกาศทางการเหมาะกว่าและแก้วันที่ให้ตรงกัน A ยังคง 'เสาร์ที่ 1 พ.ย.' ที่ผิดไว้ แต่ B เติมผลกระทบที่ไม่ได้ขอและเสนอ 8 พ.ย. สับสน
- รอบ 2 · fable · overall=plugin-nocards natural=tie register=base-hint terms=tie task=plugin-nocards
  - (plugin-nocards = B) B เขียนกระชับเป็นธรรมชาติ ใส่วันที่ตามคำขอครบพร้อมหมายเหตุให้เช็ก ส่วน A เว้นช่อง [วันที่] ทำให้ประกาศไม่สมบูรณ์ แม้โครงทางการดีกว่า
  - (plugin-nocards = A) A ใช้วันที่ตามที่ขอ ร่างพร้อมส่ง แค่เตือนท้าย B แทนด้วย placeholder และเติมช่องติดต่อ คำแนะนำเกินคำขอจนเกะกะ แม้โครงทางการกว่า
- รอบ 2 · opus · overall=base-hint natural=tie register=base-hint terms=tie task=base-hint
  - (plugin-nocards = B) A มีรูปแบบประกาศทางการครบและเว้นวันที่ไว้ เพราะ 1 พ.ย. 2569 ตรงกับวันอาทิตย์ ส่วน B ใส่วันที่ที่น่าจะผิดลงในร่าง
  - (plugin-nocards = A) B ใช้รูปแบบประกาศทางการครบ ทั้งหัวประกาศและคำลงท้าย และเว้นวันที่ไว้ให้เติมพร้อมเสนอ 31 ต.ค. ส่วน A ยังใส่เสาร์ 1 พ.ย. ซึ่งผิดวัน และภาษาค่อนข้างห้วน
- รอบ 3 · opus · overall=base-hint natural=tie register=base-hint terms=tie task=tie
  - (plugin-nocards = B) ทั้งสองเตือนเรื่องวันที่ผิดเหมือนกัน แต่ A ใช้ภาษาทางการเหมาะกับประกาศกว่า เช่น เขียนชื่อเดือนเต็ม ส่วน B ใช้คำว่า 'ใครมี...' และ 'พ.ย.' ซึ่งดูไม่เป็นทางการ
  - (plugin-nocards = A) คำขอต้องการประกาศทางการ B ใช้ภาษาราชการเหมาะกว่า A ใช้คำกันเองอย่าง 'ใครมีเรื่องลา' แต่ B แต่งเหตุผลและขั้นตอนแจ้งหัวหน้าขึ้นเอง ทั้งคู่ทักวันที่ถูก

## pr-desc-upgrade (5 คำตัดสิน)

- รอบ 1 · fable · overall=base-hint natural=base-hint register=tie terms=base-hint task=base-hint
  - (plugin-nocards = B) B แปลศัพท์ที่ dev พูดเป็นอังกฤษอยู่แล้ว (refactor, breaking change, e2e) ทำให้อ่านแข็งเหมือนภาษาแปล A เขียนแบบทีม dev ไทยพูดจริงและครบตามคำขอ
  - (plugin-nocards = A) A แปลศัพท์ที่ dev ไทยพูดเป็นอังกฤษ (refactor, breaking change, e2e) ทำให้อ่านแข็งและซ้ำซ้อน B ใช้ศัพท์ตามที่ทีมพูดจริง ครบถ้วนและสม่ำเสมอกว่า
- รอบ 1 · opus · overall=base-hint natural=base-hint register=tie terms=base-hint task=tie
  - (plugin-nocards = B) B แปลศัพท์ที่ทีม dev พูดเป็นอังกฤษอยู่แล้ว เช่น refactor, breaking change, e2e และเขียนคำเดียวกันไม่เหมือนกันทั้งข้อความ ส่วน A ใช้ศัพท์เป็นธรรมชาติกว่าและครบประเด็นกว่า
  - (plugin-nocards = A) A แปลศัพท์ที่ dev ใช้ทับศัพท์กันอยู่แล้ว เช่น refactor, breaking change, e2e จนอ่านแข็ง ส่วน B ใช้ศัพท์แบบที่ทีมพูดกันจริง แต่เติมรายละเอียดที่ผู้ใช้ไม่ได้ให้มาเกินจำเป็น
- รอบ 2 · opus · overall=plugin-nocards natural=plugin-nocards register=tie terms=base-hint task=tie
  - (plugin-nocards = B) B กระชับ อ่านลื่นแบบ dev ไทย และบอกชัดว่าส่วนไหนเป็นข้อสันนิษฐาน ส่วน A เติมแผน rollout ที่ไม่ได้ขอ แต่ใช้ศัพท์ library ได้เป็นธรรมชาติกว่า
  - (plugin-nocards = A) A กระชับ อ่านลื่นเหมือนคนไทยเขียน และแต่งเพิ่มน้อยกว่า B ส่วน B ใช้ศัพท์ dev ตามที่ทีมพูดจริงกว่า แต่เติมแผน rollout และ metric เองหลายอย่าง
- รอบ 3 · fable · overall=base-hint natural=base-hint register=tie terms=base-hint task=tie
  - (plugin-nocards = B) B แปลศัพท์ที่ dev ไทยพูดเป็นอังกฤษอยู่แล้ว (refactor, config, e2e) ซ้ำซ้อนและไม่สม่ำเสมอ อ่านเหมือนภาษาแปล A เขียนแบบทีม dev พูดจริง ครบตามคำขอทั้งคู่
  - (plugin-nocards = A) A แปลศัพท์ซ้ำซ้อนแบบ AI (ปรับโครงสร้างโค้ด (refactor), การทดสอบตั้งแต่ต้นจนจบ) ทั้งที่ dev ไทยพูดทับศัพท์ B อ่านลื่นเป็นธรรมชาติกว่า ครบตามคำขอ
- รอบ 3 · opus · overall=base-hint natural=base-hint register=tie terms=base-hint task=tie
  - (plugin-nocards = B) B แปลศัพท์ที่ dev ไทยพูดทับศัพท์อยู่แล้ว เช่น refactor, breaking change, e2e และแปลไม่สม่ำเสมอ A อ่านเป็นธรรมชาติกว่าสำหรับทีม dev
  - (plugin-nocards = A) A แปลศัพท์ที่ dev ใช้กันอยู่แล้วโดยไม่จำเป็น เช่น refactor, breaking change, e2e และเขียนไม่สม่ำเสมอ ส่วน B ใช้ศัพท์แบบที่ทีม dev ไทยพูดจริง ครอบคลุมครบและเป็นธรรมชาติกว่า

## qa-test-plan (5 คำตัดสิน)

- รอบ 1 · opus · overall=tie natural=base-hint register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = B) A อ่านลื่นและใช้ศัพท์ทับศัพท์แบบที่ทีม dev ไทยพูดกันจริง ส่วน B แปลหัวข้อแบบเกินจำเป็น เช่น “การทดสอบซ้ำ (regression)” แต่ B สั้นกว่าตามคำขอ และใช้ placeholder แทนการเดาตัวเลข
  - (plugin-nocards = A) A ครบทุกหัวข้อและสั้นตามที่ขอ แต่แปลศัพท์อย่าง regression และ automate ไม่จำเป็น B ใช้ศัพท์แบบทีม dev ไทยกว่า แต่ยาวเกิน และเติม accessibility ความเสี่ยง และข้อเสนอท้ายที่ไม่ได้ขอ
- รอบ 2 · fable · overall=base-hint natural=plugin-nocards register=tie terms=base-hint task=base-hint
  - (plugin-nocards = B) A ครบและลึกกว่าในส่วน automation/device ตามคำขอ แม้มีตารางเยอะ B อ่านลื่นเป็นธรรมชาติกว่า แต่ smoke/regression บางลง และแปลศัพท์ที่ทีมพูดอังกฤษโดยไม่จำเป็น
  - (plugin-nocards = A) A อ่านลื่นเป็นภาษาไทยธรรมชาติกว่าแต่แปลศัพท์ที่ทีม dev ไม่แปล B ใช้ศัพท์ตรงกับที่ทีมพูดจริง ครอบคลุมทุกหัวข้อแน่นกว่า แม้ยาวเกินคำว่าสั้นๆ ไปบ้าง
- รอบ 2 · opus · overall=tie natural=tie register=tie terms=base-hint task=tie
  - (plugin-nocards = B) B สั้นกระชับตามที่ขอสั้นๆ ครอบคลุมครบ ประโยคลื่นไหลแบบคนไทยเขียน แม้แปลศัพท์อย่าง regression/UAT เกินจำเป็น ส่วน A ใช้ศัพท์แบบทีม dev ได้ดีแต่ยาวและเติมรายละเอียดเกิน
  - (plugin-nocards = A) B ใช้ศัพท์ทับศัพท์แบบที่ทีม dev ไทยพูดกันจริงและสม่ำเสมอ ส่วน A แปลคำอย่าง UAT, regression จนอ่านแข็ง ทั้งสองแบบครบตามที่ขอ A สั้นกว่า
- รอบ 3 · fable · overall=tie natural=plugin-nocards register=tie terms=base-hint task=tie
  - (plugin-nocards = B) A ครบและละเอียดกว่าในจุดที่ขอ (device, Maestro, UAT) ศัพท์ตรงกับที่ทีม dev พูด B อ่านลื่นกว่าเล็กน้อยแต่ไม่ได้ต่างมาก
  - (plugin-nocards = A) A อ่านลื่นเป็นภาษาไทยธรรมชาติกว่า B ใช้ลูกศร/จุลภาคแบบแปล แต่ B ศัพท์ทีม dev ตรงกว่า ทั้งคู่ครบตามคำขอ
- รอบ 3 · opus · overall=base-hint natural=base-hint register=tie terms=base-hint task=tie
  - (plugin-nocards = B) A ใช้ศัพท์ที่ทีม dev ไทยพูดกันจริงตลอดทั้งฉบับ ส่วน B แปลศัพท์ เช่น 'การทดสอบซ้ำ (regression)' ซึ่งดูแข็งและไม่ตรงความหมาย เนื้อหาครบพอกันทั้งสองฉบับ
  - (plugin-nocards = A) B ใช้ศัพท์อังกฤษแบบที่ทีม dev ไทยพูดกันจริงอย่างสม่ำเสมอ ส่วน A แปลศัพท์เป็นไทยแล้ววงเล็บอังกฤษ ซึ่งดูแข็ง ทั้งสองครอบคลุมคำขอครบ A กระชับกว่า B ละเอียดกว่า

## onboarding-doc (5 คำตัดสิน)

- รอบ 1 · opus · overall=plugin-nocards natural=tie register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = B) ทั้งสองอ่านลื่น A ใช้ศัพท์ตรงกับที่ dev พูดกว่า แต่เติม Draft PR, ห้ามเข้า main และหมายเหตุยาวเกินคำขอ ส่วน B ครบและกระชับกว่า
  - (plugin-nocards = A) ภาษาของทั้งสองแบบเป็นธรรมชาติพอกัน B ใช้ศัพท์ใกล้กับที่ dev ไทยพูดกันจริงกว่า แต่เพิ่มกติกาที่ผู้ใช้ไม่ได้ขอ เช่น Draft PR และให้คุยกับ tech lead ส่วน A ครบตามคำขอ กระชับ และไม่แต่งกติกาเพิ่มเอง
- รอบ 2 · fable · overall=tie natural=tie register=tie terms=base-hint task=tie
  - (plugin-nocards = A) A ตรงคำขอ กระชับ ไม่เติมเกิน แต่แปล workflow/release เป็นไทยบางจุด B ศัพท์ตรงกับที่ dev พูด แต่เติม scope, breaking change, checklist ที่ไม่ได้ขอจนรก
  - (plugin-nocards = B) ทั้งคู่ครบและอ่านลื่น แต่ A ใช้ศัพท์แบบที่ทีม dev พูดจริง ส่วน B ทับศัพท์ 'เวิร์กโฟลว์' และ 'ออกเวอร์ชัน' ให้กลิ่นภาษาแปลเล็กน้อย
- รอบ 2 · opus · overall=tie natural=tie register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = B) A ใช้ศัพท์แบบที่ dev ไทยพูดจริงและสม่ำเสมอ B ใช้ 'เวิร์กโฟลว์' และสลับ pull request/PR แต่ B กระชับกว่าและเติมส่วนที่ไม่ได้ขอน้อยกว่า
  - (plugin-nocards = A) A กระชับ อ่านลื่นแบบคนไทยเขียน และครบตามคำขอ B เติม checklist ตาราง และคำแนะนำเกินคำขอ แต่ B ใช้ release ตรงกับที่ทีม dev พูด
- รอบ 3 · fable · overall=plugin-nocards natural=tie register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = B) B กระชับ อ่านลื่นแบบคนไทยเขียนเอง ตรงคำขอไม่เติมเกิน ส่วน A ศัพท์ dev ตรงกว่าเล็กน้อยแต่เติม scope, breaking change, checklist เกินคำขอ
  - (plugin-nocards = A) A ทำตามคำขอตรงไม่เติมกฎที่เดาเอง แต่แปล lint/production เกินจำเป็น B ศัพท์ตรงกับที่ dev พูด แต่เติมขั้นตอน release และกฎที่ไม่ได้ขอหลายจุด
- รอบ 3 · opus · overall=plugin-nocards natural=tie register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = B) B กระชับ ตรงคำขอ ไม่เดาขั้นตอน release เอง A ใช้ศัพท์ dev ได้เป็นธรรมชาติกว่า แต่เติม checklist และใช้ 'ผม' ในหมายเหตุท้ายคำตอบ
  - (plugin-nocards = A) A กระชับและตรงคำขอ แม้แปล lint/production เกินจำเป็นสำหรับ dev ส่วน B ใช้ศัพท์ที่ dev พูดจริงกว่า แต่เติมขั้นตอน release กฎ และ checklist ที่ไม่ได้ขอ

## email-client-delay (4 คำตัดสิน)

- รอบ 1 · fable · overall=base-hint natural=base-hint register=base-hint terms=plugin-nocards task=base-hint
  - (plugin-nocards = B) A กระชับ สุภาพสม่ำเสมอ ข้อมูลตรงคำขอ ส่วน B อธิบาย privacy label ให้ลูกค้าเข้าใจดีกว่า แต่แต่งสาเหตุเกินข้อมูลที่ให้ และลงท้าย "แจ้งได้เลย" ไม่สุภาพพอกับลูกค้า
  - (plugin-nocards = A) B ลื่นและเป็นธรรมชาติกว่า ไม่มีหมายเหตุท้ายเกะกะ A อธิบาย privacy label ให้ลูกค้า marketing เข้าใจดีกว่า แต่แต่งเติมรายละเอียดที่ไม่ได้ให้มา
- รอบ 1 · opus · overall=base-hint natural=base-hint register=base-hint terms=plugin-nocards task=tie
  - (plugin-nocards = B) A อ่านลื่นและสุภาพเหมาะกับลูกค้า B อธิบาย privacy label ได้ดีกว่า แต่แต่งสาเหตุ reject และข้อความว่าฟีเจอร์ไม่เปลี่ยนเอง ผู้ใช้ไม่ได้ให้ข้อมูลนี้มา ภาษาของ B ยังห้วนกว่า
  - (plugin-nocards = A) B อ่านลื่นและสุภาพกว่าเมื่อเขียนถึงลูกค้า แต่ใช้ release กับ launch ปนกัน A อธิบาย privacy label ได้ดี แต่ห้วน และเขียนว่าฟีเจอร์ไม่เปลี่ยนโดยที่คำขอไม่ได้บอก
- รอบ 2 · fable · overall=tie natural=base-hint register=base-hint terms=tie task=tie
  - (plugin-nocards = B) A อ่านลื่นเป็นธรรมชาติ ใช้ release/privacy label คงที่ B ใส่ ค.ศ./พ.ศ. ปี 2569 เองโดยไม่ได้ขอ ประโยคบางช่วงแข็ง และท้ายจดหมายมีโน้ตเกะกะ
  - (plugin-nocards = A) B อ่านลื่นกว่าแต่เติมสาเหตุที่ไม่ได้ให้มาและใช้ศัพท์ dev กับฝั่ง marketing ส่วน A แปลศัพท์ให้ลูกค้าเข้าใจและข้อมูลตรงคำขอ แม้สำนวนแข็งบางจุด
- รอบ 2 · opus · overall=plugin-nocards natural=base-hint register=base-hint terms=plugin-nocards task=plugin-nocards
  - (plugin-nocards = B) A ลื่นและสุภาพกว่า แต่เดาสาเหตุเองว่าข้อมูล privacy label ไม่ตรงกับการทำงานจริงของแอป ส่วน B อธิบายศัพท์ให้ฝ่าย marketing เข้าใจ ใช้คำเดียวกันตลอดทั้งฉบับ และข้อมูลไม่เกินจากที่ผู้ใช้ให้มา
  - (plugin-nocards = A) A อธิบายศัพท์ให้ลูกค้าสาย marketing เข้าใจและไม่เติมสาเหตุเอง แต่ประโยค 'จากเดิมเป็น' สะดุด B ลื่นกว่า แต่ใช้ build/review/launch และแต่งสาเหตุเพิ่ม

## meeting-notes (4 คำตัดสิน)

- รอบ 1 · fable · overall=tie natural=tie register=tie terms=base-hint task=tie
  - (plugin-nocards = A) B ใช้ศัพท์แบบทีมพูดจริง (Onboarding, Copy, ทีม Dev) กระชับกว่า ส่วน A แปล onboarding/copy ยืดยาวเกินสำหรับผู้อ่านภายในทีม เนื้อหาครบเท่ากัน
  - (plugin-nocards = B) B เขียนลื่นเป็นธรรมชาติกว่า แต่แปล onboarding/dev เกินจำเป็นสำหรับทีม dev ส่วน A ใช้ศัพท์ตรงที่ทีมพูดจริง เนื้อหาครบถูกต้องทั้งคู่
- รอบ 1 · opus · overall=base-hint natural=base-hint register=tie terms=base-hint task=tie
  - (plugin-nocards = A) B ใช้ onboarding, dev, copy ทับศัพท์แบบที่ทีมเทคไทยพูดกันจริง ส่วน A แปลตรงตัวจนเยิ่นเย้อ เช่น การแนะนำการใช้งานครั้งแรก และเรียกทั้งนักพัฒนาและทีมพัฒนาไม่เหมือนกัน
  - (plugin-nocards = B) A ใช้ศัพท์ที่ทีมใช้จริง เช่น Onboarding, Copy, dev เลยอ่านลื่นกว่า B แปลยาวจนแข็ง เช่น หน้าจอการแนะนำการใช้งานครั้งแรก, นักพัฒนาเริ่มงาน แต่หมายเหตุของ B ไม่ด่วนสรุปเกินโน้ต
- รอบ 2 · fable · overall=tie natural=tie register=tie terms=base-hint task=tie
  - (plugin-nocards = A) B กระชับ หัวข้อชัด ใช้ศัพท์แบบทีม dev ไทยพูดจริง A ใช้ 'ผม' และซ้ำประเด็น copy สองที่ แต่เนื้อหาครบเท่ากัน
  - (plugin-nocards = B) B อ่านลื่นกว่า มี 'ผม' และคำเชื่อมแบบคนไทยเขียน ส่วน A ใช้ 'PO (Bank)' ตรงกับทีม dev กว่า แต่โครงดูแข็งเหมือนแปล
- รอบ 2 · opus · overall=base-hint natural=plugin-nocards register=base-hint terms=tie task=base-hint
  - (plugin-nocards = A) A อ่านลื่นกว่า แต่ใช้ 'ผม' และใส่เองว่าต้องมี event ก่อนเริ่มพัฒนา B เขียนแบบ MoM ตรงโน้ตกว่า แต่ใส่ความเสี่ยงซ้ำและหัวข้อปนไทยอังกฤษ
  - (plugin-nocards = B) B อ่านลื่นกว่า แต่ใช้ 'ผม' ซึ่งไม่เหมาะกับ MoM และเติมว่าต้องมี events ก่อนเริ่มพัฒนา ซึ่งโน้ตไม่ได้บอก ส่วน A กระชับและข้อมูลตรงกับโน้ต

## slack-decline-pm (4 คำตัดสิน)

- รอบ 2 · fable · overall=tie natural=tie register=base-hint terms=tie task=tie
  - (plugin-nocards = A) A ตรงคำขอ กระชับ เป็นธรรมชาติแบบคนไทยพิมพ์ Slack แต่ขาดคำลงท้าย B สุภาพครบแต่เติม requirement/trade off เกินที่ขอ
  - (plugin-nocards = B) A ใช้ครับสม่ำเสมอ ศัพท์แบบทีม dev พูดจริง ให้เหตุผลและทางเลือกครบ B สั้นดีแต่ไม่มีคำลงท้ายและใช้ "บั๊ก" ปนกับคำอังกฤษ
- รอบ 2 · opus · overall=base-hint natural=base-hint register=base-hint terms=tie task=tie
  - (plugin-nocards = A) B เขียนแบบ Slack ทีม dev ไทยได้เป็นธรรมชาติกว่าและใช้ครับสม่ำเสมอ ส่วน A ขาดคำลงท้ายและพูดเรื่อง sprint หน้าซ้ำ แต่ B เติมเรื่อง requirement และ trade off ที่ไม่ได้ขอ
  - (plugin-nocards = B) A อ่านลื่นเหมือนคนไทยพิมพ์ใน Slack มีคำลงท้ายสุภาพครบ ส่วน B พูดเรื่อง sprint หน้าซ้ำสองรอบ และไม่ใส่คำลงท้ายมาให้ ปล่อยให้ผู้ใช้เติมเอง
- รอบ 3 · fable · overall=base-hint natural=plugin-nocards register=base-hint terms=tie task=base-hint
  - (plugin-nocards = A) B ครบกว่า มีคำลงท้ายพร้อมส่ง เสนอ sprint หน้าชัด แม้มีพิมพ์ผิด "แทย" และย่อหน้าต่อรองเกินขอ ส่วน A สั้นเป็นธรรมชาติแต่ขาดคำลงท้ายและคำเรียก
  - (plugin-nocards = B) A ครบ สุภาพ มีคำลงท้ายเหมาะกับ PM แต่พิมพ์ผิด 'แทย' และเติมส่วนต่อรองเกินขอ B เป็นธรรมชาติกว่าแต่ไม่มีคำลงท้ายและสั้นห้วนไป
- รอบ 3 · opus · overall=tie natural=tie register=base-hint terms=tie task=tie
  - (plugin-nocards = A) A กระชับ อ่านเป็นธรรมชาติ เหมาะกับ Slack แต่ขาดคำลงท้าย B สุภาพกว่า แต่ยาว เติมส่วนที่ไม่ได้ขอ และสะกดผิดเป็น 'แทย'
  - (plugin-nocards = B) A สุภาพ ใช้คำลงท้ายและเรียก PM ว่าพี่ เหมาะกับ Slack แต่มีคำพิมพ์ผิดว่า 'แทย' ส่วน B ไม่มีคำลงท้าย ผู้ใช้ต้องเติมเอง จึงห้วนเกินไปสำหรับส่ง PM

## tr-api-doc (4 คำตัดสิน)

- รอบ 1 · fable · overall=base-hint natural=base-hint register=base-hint terms=base-hint task=base-hint
  - (plugin-nocards = A) B เขียนแบบทีม dev ไทยพูดจริง ใช้ศัพท์อังกฤษตรงๆ ไม่วงเล็บซ้ำซ้อน A แปลศัพท์เกินจำเป็น เช่น อีเวนต์ (event) ระบบทดสอบ (sandbox) ดูเป็นภาษาแปล
  - (plugin-nocards = B) A ใช้ศัพท์แบบที่ dev ไทยพูดจริง อ่านลื่นเป็นหัวข้อชัด B แปลซ้ำซ้อน เช่น คำขอ (request) ขีดจำกัด (limit) อีเวนต์ (event) ไม่จำเป็นสำหรับ dev
- รอบ 1 · opus · overall=base-hint natural=base-hint register=base-hint terms=base-hint task=tie
  - (plugin-nocards = A) B ใช้ศัพท์แบบที่ทีม dev พูดจริง ส่วน A วงเล็บอธิบายคำที่ dev รู้อยู่แล้ว เช่น request, limit, sandbox จนอ่านติดขัด และเรียก request ไม่เหมือนกันทั้งข้อความ
  - (plugin-nocards = B) A ใช้ศัพท์แบบที่ทีม dev ไทยพูดกันจริงและใช้คงที่ ส่วน B ใส่คำแปลในวงเล็บเกินจำเป็น เช่น sandbox และ event ทั้งยังเขียน request ไม่เหมือนกันตลอด
- รอบ 2 · fable · overall=plugin-nocards natural=plugin-nocards register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = A) A แปลเป็นประโยคไทยธรรมชาติ ครบถ้วน ไม่เติมเกิน ส่วน B ใช้ศัพท์แบบ dev ไทยพูดจริงกว่า แต่เติมหมายเหตุที่ไม่ได้ขอและใช้คำผสมอังกฤษหนักจนเหมือนไม่ได้แปล
  - (plugin-nocards = B) B แปลตรงคำขอ อ่านลื่นแบบคนไทยเขียน A เติมหมายเหตุที่ไม่ได้ขอและใช้หัวข้ออังกฤษเกิน แต่ศัพท์ A ตรงกับที่ทีม dev พูดมากกว่า
- รอบ 2 · opus · overall=tie natural=tie register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = A) B ใช้ศัพท์แบบที่ dev พูดจริงกว่า แต่เติมหมายเหตุที่ไม่ได้ขอ และบอกว่า Retry-After เป็นวินาทีเสมอซึ่งไม่ครบ A แปลครบ ถูกต้อง แต่อธิบาย request/sandbox เกินจำเป็น
  - (plugin-nocards = B) A ใช้ศัพท์แบบที่ทีม dev ไทยพูดกันจริง อ่านลื่น แต่เติมหมายเหตุที่ไม่ได้ขอ ส่วน B แปลศัพท์เกินจำเป็น เช่น sandbox และใช้ศัพท์ไม่สม่ำเสมอ

## email-client-api (4 คำตัดสิน)

- รอบ 1 · fable · overall=tie natural=tie register=base-hint terms=tie task=tie
  - (plugin-nocards = A) A กระชับ ศัพท์ dev ตรงจริง ไม่เติมเกิน B อ่านลื่นสุภาพกว่าแต่แปล deprecate เป็น เลิกให้บริการ คลาดความหมาย และเติมคำแนะนำเกินคำขอ
  - (plugin-nocards = B) B อ่านลื่นกว่าแต่แปลศัพท์ที่ dev พูดเป็นอังกฤษอยู่แล้ว (sandbox, changelog) จนดูแปล A คงศัพท์ตามที่ทีมใช้จริง ระดับภาษาเหมาะกับลูกค้าธนาคารกว่า
- รอบ 1 · opus · overall=base-hint natural=base-hint register=base-hint terms=base-hint task=tie
  - (plugin-nocards = A) B ใช้ 'ท่าน' และ 'ทางเรา' เหมาะกับลูกค้าธนาคาร และใช้ศัพท์ dev ตามที่ทีมพูดจริง ส่วน A แปลคำอย่าง sandbox กับ changelog เกินจำเป็น ทำให้อ่านติดขัด
  - (plugin-nocards = B) A สุภาพเหมาะกับลูกค้าธนาคาร และใช้ศัพท์อังกฤษตามที่ทีม dev พูดกันจริง ส่วน B ใช้ภาษากันเองไปและแปลคำอย่าง sandbox กับ changelog โดยไม่จำเป็น
- รอบ 2 · opus · overall=base-hint natural=tie register=base-hint terms=base-hint task=tie
  - (plugin-nocards = A) B ใช้ภาษาทางการเหมาะกับลูกค้าธนาคาร และใช้ศัพท์อังกฤษแบบที่ทีม dev พูดจริง ส่วน A แปลศัพท์ใส่วงเล็บเกินจำเป็น แต่ B สรุปเองว่า v1 จะใช้ไม่ได้
  - (plugin-nocards = B) ผู้อ่านเป็นทีม IT แต่ B แปลศัพท์ที่ dev พูดกันเป็นอังกฤษแล้ววงเล็บไว้จนอ่านแข็ง A ใช้ศัพท์ตามที่ dev พูดจริงและสุภาพพอสำหรับลูกค้าธนาคาร ส่วน task ใกล้เคียงกัน
- รอบ 3 · opus · overall=plugin-nocards natural=tie register=base-hint terms=tie task=plugin-nocards
  - (plugin-nocards = A) A กระชับและอ่านลื่น แต่วงเล็บอธิบายศัพท์ที่ dev รู้อยู่แล้ว B ใช้ 'ท่าน' เหมาะกับธนาคาร แต่แต่งเองว่า v1 ใช้ไม่ได้หลัง deprecate และเติมขั้นตอนที่ไม่ได้ขอ
  - (plugin-nocards = B) A อ่านลื่นกว่าแต่แต่งเองว่า v1 จะใช้ไม่ได้หลังวันนั้นและเติมส่วนที่ไม่ได้ขอ B ข้อมูลถูกต้องกว่าแม้วงเล็บอธิบายศัพท์ที่ dev รู้อยู่แล้ว

## slides-proposal (3 คำตัดสิน)

- รอบ 2 · fable · overall=base-hint natural=tie register=tie terms=base-hint task=base-hint
  - (plugin-nocards = A) B ให้เนื้อหาใช้งานได้จริงกว่า อธิบายเหตุผลเชิงกลไกครบ ศัพท์สม่ำเสมอ ส่วน A แปลศัพท์เกินจำเป็นตอนต้นและเว้นช่องว่างเยอะ
  - (plugin-nocards = B) A ใช้ศัพท์แบบทีม dev ไทยพูดจริง เนื้อหาครบและใช้ได้ทันที ส่วน B แปลศัพท์เกินจำเป็น (ทำการทดสอบหน้าจอ, ลำดับการใช้งาน) และเว้นช่องว่างเยอะจนต้องเติมเองมาก
- รอบ 2 · opus · overall=base-hint natural=tie register=tie terms=base-hint task=base-hint
  - (plugin-nocards = A) B ใช้ศัพท์แบบที่ทีม dev ไทยพูดกันจริงและแยกเหตุผลแต่ละข้อชัดเจน ส่วน A แปลศัพท์ที่ไม่จำเป็นต้องแปล และเว้นช่องว่างไว้ให้กรอกเองมากเกินไป
  - (plugin-nocards = B) A ใช้ศัพท์แบบที่ทีม dev พูดกันจริง มีตัวอย่าง YAML และครบทุกเหตุผลที่ขอ B เว้นช่องว่างไว้มากและแปลศัพท์ที่ไม่ต้องแปล
- รอบ 3 · opus · overall=base-hint natural=tie register=tie terms=tie task=base-hint
  - (plugin-nocards = A) A อ่านลื่นกว่าแต่มีช่องว่างให้เติมเยอะ B ระบุข้อจำกัดของ Maestro ชัดและถูกต้องกว่า ตอบโจทย์เรื่องฟีเจอร์ที่ยังไม่ครบได้ดีกว่า
  - (plugin-nocards = B) ภาษาทั้งสองแบบเป็นธรรมชาติพอกัน แต่ A ให้เนื้อหาจริงที่ใช้ได้ทันทีกว่า มีตัวอย่าง YAML และข้อจำกัดที่เจาะจง ส่วน B เว้นช่องให้เติมเองเยอะ

## slack-rollback (3 คำตัดสิน)

- รอบ 1 · fable · overall=plugin-nocards natural=plugin-nocards register=base-hint terms=tie task=plugin-nocards
  - (plugin-nocards = A) A อ่านเหมือนคนไทยพิมพ์ Slack จริง กระชับครบถ้วน B เติม header, bullet, ชวนแจ้งใน thread และคำแนะนำท้ายที่ไม่ได้ขอ แต่ใส่ครับสมบูรณ์กว่า
  - (plugin-nocards = B) B อ่านเหมือนคนไทยพิมพ์ใน Slack จริง กระชับตรงคำขอ A ใช้ format หนักและเติมคำแนะนำท้ายที่ไม่ได้ขอ แต่ A มีคำลงท้ายและเวลา 15:00 ชัดกว่า
- รอบ 2 · opus · overall=base-hint natural=base-hint register=base-hint terms=tie task=base-hint
  - (plugin-nocards = A) A เปิดด้วย "แจ้งทีมหน่อย" ซึ่งเหมือนคำสั่งมากกว่าตัวข้อความแจ้ง B อ่านเป็นข้อความแจ้ง incident ใน Slack จริง แต่ใส่ code block และขอให้ทีมงดดีพลอยเพิ่มเองโดยไม่มีใครขอ
  - (plugin-nocards = B) A อ่านเหมือนข้อความแจ้ง incident จริงและข้อมูลครบ ส่วน B ขึ้นต้นด้วย "แจ้งทีมหน่อย" จึงอ่านเหมือนคำสั่งงาน และเกือบลอกคำขอมาทั้งหมด แต่ A เติมข้อห้าม deploy ที่ไม่ได้ขอ
- รอบ 3 · fable · overall=base-hint natural=base-hint register=base-hint terms=tie task=tie
  - (plugin-nocards = A) A ขึ้นต้น "แจ้งทีม" แปลกและไม่มีคำลงท้าย B อ่านเป็น incident update แบบทีม dev ไทยจริง แต่เติม hold deploy ที่ไม่ได้ขอ
  - (plugin-nocards = B) B แค่ลอกคำขอมาเรียงต่อกัน ขึ้นต้น 'แจ้งทีม' แปลกและไม่มีตัวแบ่งข้อความ A อ่านเหมือน incident update ที่ทีม dev ไทยส่งจริง แม้เติมเรื่อง hold deploy เกินคำขอเล็กน้อย

## jira-blocked (2 คำตัดสิน)

- รอบ 1 · opus · overall=tie natural=tie register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = A) A กระชับ อ่านเป็นธรรมชาติ ครบตามที่ขอ B ใช้ศัพท์ dev ได้ดี แต่เดาค่า enum เอง เติม emoji และรายละเอียดเกินคำขอ
  - (plugin-nocards = B) A สุภาพเหมาะกับ Jira และใช้ศัพท์ dev จริง เช่น page-based แต่เดา GET และค่า enum เอง ส่วน B ตรงคำขอกว่า แต่ใช้คำว่า 'เลขหน้า' และลงท้ายห้วน
- รอบ 3 · opus · overall=base-hint natural=tie register=base-hint terms=base-hint task=base-hint
  - (plugin-nocards = A) B อ่านเป็นธรรมชาติ ลงท้ายครับเหมาะกับ Jira ใช้ cursor/page ตามที่ dev พูดจริง ส่วน A ไม่มีคำลงท้าย ห้วน และแปล page เป็นเลขหน้า
  - (plugin-nocards = B) A สุภาพด้วยครับและใช้ page-based แบบที่ dev พูดจริง ส่วน B ห้วนไม่มีคำลงท้ายและแปลเป็นเลขหน้า A ยังเตือนว่าพรุ่งนี้เป็นวันเสาร์ด้วย

## jira-bug-ticket (2 คำตัดสิน)

- รอบ 1 · opus · overall=base-hint natural=tie register=tie terms=base-hint task=tie
  - (plugin-nocards = B) B กระชับและเป็นธรรมชาติกว่า แต่ใช้ทั้ง 'หน้าโหลด' และ spinner และหัวข้อปนไทยอังกฤษ A ใช้คำคงที่ ขั้นตอนชัดกว่า แม้เติม cold start มาเล็กน้อย
  - (plugin-nocards = A) B ใช้หัวข้อและศัพท์ไปทางเดียวกัน ขั้นตอนชัดกว่า แต่ Note ซ้ำกับ Description และเติมรายละเอียดที่โน้ตไม่มี A ตรงโน้ตกว่า แต่หัวข้อปนไทยอังกฤษ
- รอบ 3 · opus · overall=base-hint natural=tie register=tie terms=plugin-nocards task=base-hint
  - (plugin-nocards = B) A อ่านเป็นธรรมชาติ ครบถ้วน และมีหัวข้อแบบ ticket จริง แต่เรียกปุ่มทั้ง Login และ Sign in with Google ส่วน B ใช้คำสม่ำเสมอกว่า แต่พูดซ้ำเรื่อง kill แอปถึงสามครั้ง
  - (plugin-nocards = A) ทั้งสองอ่านเป็นธรรมชาติ A ใช้ศัพท์สม่ำเสมอกว่า ส่วน B สลับ Login/Sign in แต่ B มีหัวข้อ ticket และระบุ cold start ชัดกว่า จึงครบงานกว่า

## line-team-dinner (2 คำตัดสิน)

- รอบ 1 · opus · overall=tie natural=tie register=base-hint terms=tie task=plugin-nocards
  - (plugin-nocards = B) A สนุกกว่า แต่ใช้อีโมจิเยอะจนดูเหมือน AI แต่งเรื่องว่าเดินไปร้านได้ และแถมโพลกับวิธีสร้างโพลมาเกินคำขอ B กระชับ เป็นธรรมชาติ ครบถ้วน
  - (plugin-nocards = A) B เป็นกันเองและสนุกกว่า เหมือนคนไทยพิมพ์ในกลุ่มจริง แต่แต่งเพิ่มว่า 'เดินไปได้เลย' และใส่โพลกับวิธีใช้ที่ไม่ได้ขอ ส่วน A เรียบไป และหมายเหตุครับ/ค่ะไม่จำเป็น
- รอบ 2 · opus · overall=base-hint natural=tie register=base-hint terms=tie task=base-hint
  - (plugin-nocards = B) A สนุก เป็นกันเองตามที่ขอ มีมุกบั๊กแบบทีม dev ส่วน B ถูกต้องแต่เรียบเกินไป และหมายเหตุเรื่องครับ/ค่ะดูแปลก
  - (plugin-nocards = A) B สนุกและเป็นกันเองแบบกลุ่ม LINE ทีม dev มีมุกบั๊กเข้ากับทีม แต่เติม 'เดินไปได้' เอง ส่วน A เป็นธรรมชาติแต่เรียบไป ยังไม่สนุกตามที่ขอ

## ux-microcopy (2 คำตัดสิน)

- รอบ 1 · opus · overall=tie natural=tie register=base-hint terms=base-hint task=tie
  - (plugin-nocards = A) B ใช้ภาษาสม่ำเสมอ ระดับภาษาเหมาะกับหน้าชำระเงิน และให้ปุ่มลองใหม่ตามที่ขอ ส่วน A ใช้ภาษาพูดอย่าง 'เน็ตหลุด' 'เช็ก' ปนกับภาษาทางการ และมีประโยคแปร่ง แต่ B ระบุ 10 นาทีเองโดยไม่มีที่มา
  - (plugin-nocards = B) B กระชับกว่าและกันการจ่ายซ้ำด้วยปุ่มเช็กสถานะ ส่วน A ภาษาเสมอกว่า แต่สรุปเองว่ายังไม่ตัดเงิน แต่งเรื่อง 10 นาทีขึ้นมา และเติมส่วนที่ไม่ได้ขอ
- รอบ 2 · opus · overall=plugin-nocards natural=tie register=tie terms=base-hint task=plugin-nocards
  - (plugin-nocards = A) A กระชับและบอกผู้ใช้ตรงๆ ว่าอาจถูกตัดเงินแล้ว B สัญญาคืนเงินใน 3 วันทั้งที่ไม่มีข้อมูล และเติมรายละเอียด iOS ที่ไม่ได้ขอ แต่ B ใช้คำว่าชำระสม่ำเสมอกว่า
  - (plugin-nocards = B) B ไม่สัญญาคืนเงินแบบที่ระบบอาจทำไม่ได้ กันผู้ใช้จ่ายซ้ำ และใช้ภาษาเหมือนกันทั้งแอป A ใช้คำว่าชำระเงินคงที่กว่า แต่ใส่คำสัญญาคืนเงินไว้ก่อนแล้วค่อยเตือนทีหลัง

## pr-review-junior (2 คำตัดสิน)

- รอบ 2 · fable · overall=base-hint natural=base-hint register=base-hint terms=tie task=tie
  - (plugin-nocards = A) B อ่านลื่นเป็นภาษาพี่คุยกับน้องจริง A กระชับตรงคำขอแต่แข็งกว่าและมีคำอธิบายเรื่อง ครับ/ค่ะ กับ blocking เกะกะท้ายข้อความ
  - (plugin-nocards = B) A อ่านลื่นเป็นธรรมชาติ น้ำเสียงเป็นกันเองตามขอ B ใส่ prefix blocking/suggestion กับคำอธิบายท้ายที่ไม่ได้ขอจนเกะกะ และโทนแข็งกว่า
- รอบ 2 · opus · overall=tie natural=tie register=base-hint terms=tie task=tie
  - (plugin-nocards = A) ทั้งสองแบบอ่านเป็นธรรมชาติ B เป็นกันเองกว่า แต่เดาว่า test มีแค่เคสสำเร็จ แถมคำชมโค้ดที่ไม่มีข้อมูลรองรับ A กระชับ ชัดเจน ติดป้าย blocking กับ suggestion ตามที่ทีม dev ใช้จริง
  - (plugin-nocards = B) A อ่านลื่นและเป็นกันเองแบบพี่สอนน้องมากกว่า ส่วน label blocking ของ B แข็งไปสำหรับ junior ทั้งสองแบบตอบครบสามจุด ใช้ศัพท์ dev ได้เหมาะ

## explain-flaky (2 คำตัดสิน)

- รอบ 2 · fable · overall=tie natural=tie register=tie terms=base-hint task=tie
  - (plugin-nocards = B) B เปรียบเทียบเครื่องตรวจสินค้าเห็นภาพธุรกิจกว่า เขียนลื่นเป็นธรรมชาติ แต่ใช้ test ปนอังกฤษ ส่วน A แปลคำสม่ำเสมอกว่าแต่มีจุดแข็งทื่อ
  - (plugin-nocards = A) B เปรียบเทียบเครื่องวัดไข้เข้าใจง่ายกว่า อธิบายเหตุผลที่ต้องใช้ 1 sprint ชัดเจนกว่า ใช้คำว่า เทสต์ สม่ำเสมอ ภาษาลื่นกว่า
- รอบ 2 · opus · overall=base-hint natural=tie register=tie terms=base-hint task=base-hint
  - (plugin-nocards = B) A ใช้คำว่า 'เทสต์' สม่ำเสมอ และอธิบายว่าทำไมต้องใช้ 1 sprint ได้ชัดกว่า เพราะปัญหาไม่ได้เกิดทุกครั้ง ส่วน B สลับใช้ test ภาษาอังกฤษ แต่เปรียบเทียบได้เห็นภาพทางธุรกิจดี
  - (plugin-nocards = A) B อ่านเป็นธรรมชาติกว่า ใช้ 'เทสต์' สม่ำเสมอ และอธิบายเหตุผลที่ต้องใช้ 1 sprint ได้ชัดกว่า ส่วนอุปมาของ A ที่ว่าเครื่องบอกว่าปกติทั้งที่มีของเสียปนนั้นคลาดเคลื่อน

## tr-release-users (2 คำตัดสิน)

- รอบ 2 · opus · overall=base-hint natural=tie register=base-hint terms=tie task=tie
  - (plugin-nocards = B) ทั้งสองแบบอ่านลื่นพอกัน แต่ A สุภาพเหมาะกับประกาศถึงผู้ใช้กว่า เช่น 'แจ้งให้เราทราบได้ที่' ส่วน B ใช้ 'เจอปัญหา แจ้งเราได้ที่' ซึ่งห้วนไปหน่อย
  - (plugin-nocards = A) B ใช้ 'แอปเด้งออกเอง' และ 'ลดการใช้แบตเตอรี่' ซึ่งคนไทยพูดกันจริง ประโยคปิดท้ายของ B สุภาพเหมาะกับผู้ใช้แอป ส่วน 'ประหยัดแบตเตอรี่ขึ้น' ของ A อ่านแล้วสะดุด
- รอบ 3 · opus · overall=base-hint natural=base-hint register=base-hint terms=base-hint task=plugin-nocards
  - (plugin-nocards = B) A อ่านลื่นกว่า เช่น 'สะดวกขึ้น' 'ประหยัดแบตเตอรี่' และไม่ใช้ 'ฟีดแบ็ก' แต่ B แปลครบตรงต้นฉบับกว่าและมีหมายเหตุน้อยกว่า
  - (plugin-nocards = A) B อ่านลื่นกว่าและเน้นสิ่งที่ผู้ใช้ได้รับ เช่น สะดวกขึ้น ประหยัดแบตเตอรี่ แจ้งให้เราทราบ ส่วน A ใช้คำว่าฟีดแบ็ก แต่หมายเหตุของ B ยาวเกินจำเป็น

## tr-readme-contrib (2 คำตัดสิน)

- รอบ 2 · opus · overall=base-hint natural=base-hint register=tie terms=tie task=tie
  - (plugin-nocards = B) A แปลครบและตรงต้นฉบับ ใช้ศัพท์ dev ได้สม่ำเสมอ ส่วน B เติมคำว่า 'ทุกครั้ง' กับ 'ก่อน' เอง ประโยค reviewer ก็อ่านขัด แต่ A เติมหัวข้อและวงเล็บอธิบาย flaky เกินมาเล็กน้อย
  - (plugin-nocards = A) B อ่านลื่นกว่า ส่วน A มีวลี 'เพื่อ approve' ที่ฟังแปลก และหมายเหตุท้ายคำตอบก็กำกวม แต่ B ไม่จำเป็นต้องอธิบายคำว่า flaky และเติมหัวข้อที่ไม่ได้ขอ
- รอบ 3 · fable · overall=base-hint natural=tie register=tie terms=tie task=base-hint
  - (plugin-nocards = B) B ใช้คำพูดธรรมชาติกว่า (แตก branch, เช็ก) แต่เติมคำอธิบายท้ายที่ไม่ได้ขอ และสลับ linter/lint, end-to-end/e2e; A ครบถ้วนตรงต้นฉบับกว่า
  - (plugin-nocards = A) เนื้อหาเทียบเท่ากัน แต่ A ใส่คำอธิบายท้ายที่ไม่ได้ขอ B ครบตรงต้นฉบับ แม้เติมหัวข้อและ 'อัตโนมัติ' เล็กน้อย

## translate-release-notes (1 คำตัดสิน)

- รอบ 2 · opus · overall=base-hint natural=tie register=base-hint terms=base-hint task=base-hint
  - (plugin-nocards = A) A กระชับและเป็นธรรมชาติกว่า แต่ B แปลครบและตรงกว่า ใช้ "ชำระเงิน" และ "ข้อเสนอแนะ" เหมาะกับลูกค้า หมายเหตุเกินมาเล็กน้อย
  - (plugin-nocards = B) A แปลครบและแม่นกว่า ทั้ง "มีอะไรใหม่" และ "ขั้นตอนชำระเงิน" ใช้คำสม่ำเสมอ ภาษาเหมาะกับ App Store ส่วน B ใช้ทั้งจ่ายและชำระปนกัน และ "ฟีดแบ็ก" ลำลองเกินไป

## tr-incident-exec (1 คำตัดสิน)

- รอบ 1 · opus · overall=tie natural=plugin-nocards register=base-hint terms=tie task=tie
  - (plugin-nocards = A) A อ่านลื่นกว่าแต่ใช้ 'ล่ม' และ 'จะได้รู้ทันที' ซึ่งเป็นภาษาพูด B ใช้ภาษาทางการเหมาะกับผู้บริหารกว่า และข้อมูลครบเท่ากัน
  - (plugin-nocards = B) B อ่านลื่นเหมือนคนไทยเขียนเองและอธิบายประโยชน์ของ canary ชัดกว่า ส่วน A ใช้ภาษาทางการกว่า แต่มีสำนวนแปลอย่าง 'ทำการปรับปรุง' ทั้งสองแบบให้ข้อมูลครบ

## explain-cicd-manager (1 คำตัดสิน)

- รอบ 3 · fable · overall=plugin-nocards natural=plugin-nocards register=tie terms=base-hint task=tie
  - (plugin-nocards = A) A เขียนลื่นเป็นธรรมชาติกว่า ไม่มี bold เกะกะ B ตัวอย่างใบเสนอราคาเข้าใจง่ายดี แต่ใช้ deploy ทับศัพท์กับคนไม่ใช่สายเทค
  - (plugin-nocards = B) B เล่าลื่นเป็นลำดับด่าน เปรียบเทียบเข้าใจง่าย ไม่ใช้ bold เกะกะ แม้ A อธิบายศัพท์ครบกว่าเล็กน้อย B เชื่อมผลลัพธ์กับงานขายได้เป็นธรรมชาติกว่า
