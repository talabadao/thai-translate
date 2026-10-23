# exports

ไฟล์ในโฟลเดอร์นี้สร้างอัตโนมัติจาก `tools/export_src/` และคลังคำ (`python3 tools/build_exports.py`) สำหรับเครื่องมือที่โหลด Agent Skills หรือรัน script ไม่ได้ ได้เฉพาะกฎแบบย่อ ไม่มี lint และคลังคำเต็ม

| ใช้กับ | ไฟล์ | วิธีใช้ |
|---|---|---|
| Codex, Gemini CLI, Jules, Zed และ agent อื่นที่อ่าน `AGENTS.md` | `AGENTS.md` | คัดลอกเนื้อหาไปต่อท้าย `AGENTS.md` ของ repo |
| GitHub Copilot | `copilot/copilot-instructions.md` | วางที่ `.github/copilot-instructions.md` |
| Cursor (rules) | `cursor/thai-native.mdc` | วางที่ `.cursor/rules/thai-native.mdc` |
| ChatGPT Free/Go | `chatgpt/custom-instructions-1500.txt` | Settings → Personalization → Custom instructions |
| ChatGPT Plus ขึ้นไป | `chatgpt/custom-instructions-5000.txt` | เหมือนข้างบน (มีรายการศัพท์เทคนิคด้วย) |

agent ที่รองรับ Agent Skills (Codex, Cursor, Gemini CLI, Copilot) ใช้ `npx skills add YOUR_GITHUB_USER/thai-native` ดีกว่า เพราะได้ทั้ง reference, คลังคำ และ lint
