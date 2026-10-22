# 07 — Platform spec ที่ตรวจแล้ว + Prior art

> ตรวจเมื่อ 2026-10-23 โดยอ่านเอกสารทางการตรงด้วย WebFetch (code.claude.com, claude.com/docs, agentskills.io, cursor.com, learn.chatgpt.com, help.openai.com, geminicli.com, docs.github.com, agents.md, support.google.com) + clone repo จริงมาอ่าน + รัน `claude plugin validate` (Claude Code **v2.1.308**) กับ fixture ใน scratchpad
>
> ป้ายกำกับในเอกสารนี้:
> - **[DOC]** = ยืนยันจากเอกสารทางการ (ข้อความในเครื่องหมายคำพูดคือ quote ตรง)
> - **[CLI]** = ยืนยันด้วยการรัน `claude plugin validate` v2.1.308 จริง
> - **[REPO]** = อ่านจากไฟล์ใน repo จริง (clone แบบ `--depth 1`)
> - **[AMBIGUOUS]** = เอกสารไม่ชัด / ขัดกันเอง
> - **[UNVERIFIED]** = ยังยืนยันไม่ได้ (บอกเหตุผลไว้)
>
> ข้อจำกัดของรอบนี้: หน้า `hooks.md` ที่ WebFetch ดึงได้ถูกตัดที่ ~110K ตัวอักษร ส่วน event-specific ของ `PostToolUse` / `UserPromptSubmit` จึงอ่านไม่ถึงโดยตรง ข้อมูลสองส่วนนี้มาจากตาราง summary ในหน้าเดียวกัน + hooks-guide + agent-sdk/hooks แทน และ quota WebSearch ของ session หมด จึงยังไม่ได้ค้น GitHub หา Thai-writing skill อื่นเพิ่ม (ดู §G)

---

## 0. Verified spec cheat sheet (copy-paste ได้)

### 0.1 การตัดสินใจเรื่อง layout: plugin อยู่ที่ root ของ repo ร่วมกับ marketplace

ใช้ได้และเป็นรูปแบบที่เอกสารแนะนำเองสำหรับ repo ที่มี plugin เดียว **[DOC][CLI]**

> "To publish from the plugin's own repository, save the marketplace file beside `plugin.json` in `.claude-plugin/`, with one entry whose `source` is `"./"`, the repository root. Give the entry the same `name` as `plugin.json`" — plugins/publish

> Relative path: "Must start with `./`, unless you write a bare name under `metadata.pluginRoot`. `"."` on its own means the root itself" — plugins/marketplace-reference

ข้อดีเพิ่มเติมของการวาง plugin ที่ root: pre-submission checklist ของ directory จะ **hold** ไฟล์ที่ `` !`…` `` เรียก (non-shell file) เฉพาะกรณี "the plugin folder is a subfolder of the repository" — วางที่ root จึงเลี่ยง hold นี้ได้ **[DOC]**

```text
thai-native/                      # = marketplace root = plugin root
├── .claude-plugin/
│   ├── marketplace.json
│   ├── plugin.json
│   └── icon.png                  # 512–2048 px, < 2 MB (directory listing)
├── skills/
│   ├── thai-writing/             # core, model-invoked, portable (Agent Skills spec)
│   │   ├── SKILL.md
│   │   ├── references/*.md
│   │   ├── assets/ (glossary.csv, presets.json, lint-patterns.json)
│   │   ├── scripts/thai_native.py
│   │   └── agents/openai.yaml    # optional (Codex UI/policy)
│   ├── thai-translate/ thai-polish/ thai-config/ thai-term/
├── hooks/hooks.json              # Claude Code only (ignored ใน claude.ai chat)
├── evals/<case>/prompt.md + graders/*.md   # claude plugin eval
├── exports/ (AGENTS.md, cursor .mdc, copilot, chatgpt ...)   # ไม่ใช่ component
├── README.md (≥ 40 words นอก code block) + LICENSE
└── (ห้ามมี) CLAUDE.md ที่ root, bin/ ที่ root
```

ข้อห้ามที่ตรวจแล้ว:
- `CLAUDE.md` ที่ plugin root → `‼ root: CLAUDE.md at the plugin root is not loaded as project context` และ `--strict` จะ fail **[CLI]** (ทดสอบแล้ว `AGENTS.md` ที่ root ไม่ถูกเตือน) — ถ้าต้องการโน้ตสำหรับ contributor ให้ใช้ `AGENTS.md` หรือ `CONTRIBUTING.md`
- `bin/` ที่ root → "claude.ai and Cowork don't install a plugin that has a top-level `bin/` directory" **[DOC]**
- ชื่อขึ้นต้น `claude-` → error `Plugin name "claude-thai-skills" is reserved: it passes as one of Anthropic's own` **[CLI]** (เจอจริงกับ Boom-Vitt)

### 0.2 `marketplace.json` (minimal ที่ผ่าน validate) **[DOC][CLI]**

Required: `name`, `owner` (`owner.name` required), `plugins` (แต่ละ entry ต้องมี `name`, `source`) — `description` ไม่ required แต่ validator เตือนถ้าไม่มี

```json
{
  "$schema": "https://json.schemastore.org/claude-code-marketplace.json",
  "name": "thai-native",
  "description": "Natural Thai writing for Thai tech workplaces",
  "owner": { "name": "YOUR_NAME", "url": "https://github.com/YOUR_GITHUB_USER" },
  "plugins": [
    {
      "name": "thai-native",
      "source": "./",
      "description": "Make Claude write natural Thai for Thai tech teams",
      "category": "writing",
      "tags": ["thai", "writing", "localization"]
    }
  ]
}
```

- อย่าใส่ `version` ใน entry ถ้า `plugin.json` มีแล้ว ("When `plugin.json` also sets `version`, `plugin.json` takes precedence and `claude plugin validate` warns") **[DOC]**
- อย่าใส่ `skills` ใน entry: "When a marketplace entry whose `source` is the marketplace root lists specific `skills` subdirectories, only those subdirectories load, and the plugin's default `skills/` directory isn't scanned" **[DOC]**
- entry `name` ต้องเท่ากับ manifest `name` (ไม่งั้นติดตั้งด้วยชื่อ manifest จะเจอ `Plugin "<manifest-name>" not found in marketplace "<marketplace>"`) **[DOC]**

### 0.3 `plugin.json` **[DOC][CLI]**

`name` เป็น field เดียวที่ required ("`name` is the only required key") แต่ `--strict` จะ fail ถ้าขาด `version`, `description`, `author` (เป็น warning) และ directory ต้องมี `license` หรือไฟล์ `LICENSE`

```json
{
  "$schema": "https://json.schemastore.org/claude-code-plugin-manifest.json",
  "name": "thai-native",
  "displayName": "Thai Native",
  "version": "0.1.0",
  "description": "Make Claude write natural Thai for Thai tech workplaces: Slack/LINE messages, PRs, docs, incident reports.",
  "author": { "name": "YOUR_NAME", "url": "https://github.com/YOUR_GITHUB_USER" },
  "homepage": "https://github.com/YOUR_GITHUB_USER/thai-native",
  "repository": "https://github.com/YOUR_GITHUB_USER/thai-native",
  "license": "MIT",
  "keywords": ["thai", "writing", "localization", "agent-skills"],
  "userConfig": {
    "register": {
      "type": "string",
      "title": "Default register",
      "description": "Default Thai register for workplace writing",
      "options": ["casual", "neutral", "formal"],
      "default": "neutral"
    }
  }
}
```

ตาราง field (สรุปจาก manifest-reference) **[DOC]**:

| Field | Required | หมายเหตุ |
| :- | :- | :- |
| `name` | Yes | kebab-case; ห้ามมี space, `@`, `:`, path separator; ห้ามขึ้นต้น `claude-`/`anthropic-`/`anthropics-`/`cc-plugin-` |
| `displayName` | No | ชื่อแสดงผล มี space ได้ |
| `version` | No (warning) | "Setting it pins the plugin to that version until you change it"; ถ้าละไว้ใน git-hosted marketplace → ใช้ commit SHA |
| `description`, `author` (`name` required ภายใน object), `homepage` (ต้อง parse เป็น URL ได้ ไม่งั้น "the plugin fails to load"), `repository` (ไม่ validate), `license` (SPDX), `keywords` | No | display fields |
| `icon`, `documentationUrl`, `supportUrl`, `privacyPolicyUrl`, `termsOfServiceUrl` | No | อ่านโดย Anthropic directory เท่านั้น (ใส่ใน `plugin.json` เท่านั้น ห้ามใส่ใน marketplace entry) |
| `skills` | No | "Adds to the default `skills/` scan" — ไม่ต้องใส่ถ้าใช้ `skills/` |
| `commands`, `agents`, `outputStyles` | No | **Replaces** default scan |
| `hooks`, `mcpServers`, `lspServers` | No | **Merges** กับ `hooks/hooks.json` / `.mcp.json` / `.lsp.json` — ห้ามชี้ `hooks/hooks.json` ซ้ำ (directory เตือน) |
| `userConfig` | No | strict object — key ที่ไม่รู้จัก = plugin โหลดไม่ขึ้น |
| `experimental.evals` | No | path ของ eval dir ถ้าไม่ใช่ `evals/` |
| `dependencies`, `defaultEnabled`, `settings`, `metadata`, `channels` | No | ไม่จำเป็นสำหรับเรา |

กฎ path: "Every component path in a manifest is relative to the plugin root and must start with `./`. A path such as `commands/foo.md` fails validation." **[DOC][CLI]** (`skills` รับ `"."` ได้ตั้งแต่ v2.1.221)

### 0.4 SKILL.md frontmatter

**แบบ portable (core skill `thai-writing`)** — ใช้เฉพาะ 6 field ของ Agent Skills spec เพื่อให้ zip ไป claude.ai / Skills API ได้โดยไม่ error **[DOC]**

```yaml
---
name: thai-writing
description: >-
  Write, rewrite, and review natural Thai for Thai tech workplaces: Slack/LINE/Teams
  messages, PR descriptions, issues, incident reports, release notes, docs, emails.
  Use whenever the user asks for Thai output or to fix stiff/AI-sounding Thai
  (เขียนไทย, แปลเป็นไทย, ขัดภาษา, ภาษาไทยแข็ง, ข้อความแจ้งทีม).
license: MIT
compatibility: Agent Skills clients (Claude Code, claude.ai, Codex, Cursor, Gemini CLI, Copilot). Python 3 optional for scripts.
metadata:
  author: YOUR_NAME
  version: "0.1.0"
allowed-tools: Bash(python3:*) Read
---
```

**แบบ Claude Code-only (user-invoked `thai-config`, `thai-term`)** **[DOC]**

```yaml
---
name: thai-config
description: Show or change thai-native preferences (register, ครับ/ค่ะ particles, pronoun, glossary overrides).
disable-model-invocation: true
argument-hint: "[show | set <key> <value> | reset]"
allowed-tools: Bash(python3:*) Read
---
Run: python3 "${CLAUDE_PLUGIN_ROOT}/skills/thai-writing/scripts/thai_native.py" config $ARGUMENTS
```

(`${CLAUDE_PLUGIN_ROOT}` ถูกแทนเฉพาะ plugin skills — skill นี้เป็น Claude Code-only อยู่แล้ว ถ้าจะให้ทำงานหลัง `npx skills add` ด้วย ต้องมี script สำเนาใน skill ตัวเองหรือข้อความ fallback)

> คำเตือนสำคัญ: "If you include any field the spec doesn't allow, packaging or upload fails with a hard error instead of ignoring the field: `Unexpected key(s) in SKILL.md frontmatter: argument-hint. Allowed properties are: allowed-tools, compatibility, description, license, metadata, name`" **[DOC]** → export ไป claude.ai (skill zip) ต้อง strip `disable-model-invocation`, `argument-hint`, `user-invocable`, `when_to_use` ฯลฯ ออก (การอัปโหลดเป็น *plugin* ใน claude.ai ไม่มีเอกสารบอกว่าเข้มแบบเดียวกัน — **[AMBIGUOUS]**)

ขีดจำกัด:
- `name`: spec = "Max 64 characters. Lowercase letters, numbers, and hyphens only. Must not start or end with a hyphen", ห้าม `--`, "Must match the parent directory name" **[DOC]** (Claude Code เองไม่ระบุ max length — ใช้กฎ spec)
- `description`: spec และ claude.ai = 1–1024 chars **[DOC]**; Claude Code: "the combined `description` and `when_to_use` text is truncated at 1,536 characters in the skill listing" **[DOC]** → ใช้ ≤ 1024 และใส่ keyword ไทย+อังกฤษไว้ต้นประโยค
- `compatibility`: ≤ 500 chars **[DOC]**
- Skill listing budget: "The budget scales at 1% of the model's context window" ถ้าล้น จะตัด description ของ skill ที่ใช้น้อยก่อน **[DOC]** → มี skill ที่ model-invoked ให้น้อย (core 1 ตัว ตามที่ PROGRESS.md ตัดสินไว้แล้ว)
- Namespacing: `my-plugin/skills/review/SKILL.md` → `/my-plugin:review`; frontmatter `name` แทนเฉพาะ segment สุดท้าย; "The bare `/fancy` also invokes the skill unless another command already uses that name" **[DOC]** → เรา: `/thai-native:thai-config` (และ `/thai-config` ถ้าไม่ชน)

### 0.5 Dynamic context injection (`!` + backtick) **[DOC]**

```markdown
## Context (auto-loaded)
!`python3 "${CLAUDE_SKILL_DIR}/scripts/thai_native.py" context --data-dir "${CLAUDE_PLUGIN_DATA}" --project "${CLAUDE_PROJECT_DIR}"`

ถ้าบรรทัดด้านบนยังเป็นคำสั่งดิบ ว่างเปล่า หรือขึ้นว่า `[shell command execution disabled by policy]`
ให้รัน `python3 scripts/thai_native.py context` เอง (ถ้ามี shell) หรืออ่าน `assets/glossary.csv` + `references/core-rules.md` แทน
```

Multi-line form:

````markdown
```!
python3 "${CLAUDE_SKILL_DIR}/scripts/thai_native.py" context
```
````

กฎที่ต้องจำ (quote จาก skills.md):
- syntax: "The inline form only works when `!` starts a line or follows whitespace"; output ไม่ถูก re-scan หา placeholder
- **permission**: "Injected commands never prompt for permission while the skill renders… Outside auto mode, when a command's permission check returns anything other than allow, Claude Code aborts the invocation… To keep an unmatched command from aborting here, pre-approve it with `allowed-tools`." → ต้องมี `allowed-tools: Bash(python3:*)` (Claude Code ถือว่า `Bash(python3:*)` เท่ากับ `Bash(python3 *)` — "The `:*` suffix is an equivalent way to write a trailing wildcard")
- **failure aborts**: "A failed command (non-zero exit…) aborts the whole skill invocation" → script ต้อง `exit 0` เสมอ, จับ exception ทุกตัว, ห้ามพิมพ์ stderr ("with the default `bash` shell, Claude Code merges stderr into stdout")
- cwd = cwd ของ session shell (ขยับตาม `cd`) → ใช้ `${CLAUDE_SKILL_DIR}` เสมอ; timeout 2 นาที; output ยาวเกิน inline ceiling จะกลายเป็น file path + preview → เก็บ output ให้สั้น
- ปิดได้ด้วย setting `"disableSkillShellExecution": true` → แทนที่ด้วย `[shell command execution disabled by policy]`
- **Cowork**: "Claude Code replaces every `!` command line with the `disableSkillShellExecution` placeholder, as it does for every skill you supply there"
- **claude.ai chat / API**: "Claude Code-only body features, such as dynamic context injection, don't function in claude.ai chat or through the API"
- ใน **skill ที่ sync จาก claude.ai** และรันบนเครื่อง (ไม่ใช่ cloud): ไม่รัน `!`, ไม่แทน `${CLAUDE_PROJECT_DIR}` / `${CLAUDE_SESSION_ID}`
- ในเครื่องมืออื่น (Codex, Cursor, Gemini CLI) `!` ไม่ใช่ spec → เป็น literal text **[UNVERIFIED แต่ spec ไม่มี feature นี้]**

### 0.6 `hooks/hooks.json` — PostToolUse lint หลัง Write/Edit **[DOC][CLI]**

ไฟล์ต้องมี wrapper `"hooks"` ("A file that contains only the event map, without that wrapper, fails to load")

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "python3",
            "args": ["${CLAUDE_PLUGIN_ROOT}/skills/thai-writing/scripts/thai_native.py", "hook", "post-tool-use"],
            "timeout": 15
          }
        ]
      }
    ]
  }
}
```

- ใช้ **exec form** (`args`) เพราะ "Set `args` whenever the hook references a path placeholder, since each element is passed as one argument with no quoting" (ถ้าใช้ shell form ต้องใส่ `"\"${CLAUDE_PLUGIN_ROOT}\"/..."` ไม่งั้น validator เตือน)
- matcher กรองได้แค่ชื่อ tool → script ต้องกรอง `.md`/`.mdx` เองจาก `tool_input.file_path` ("Matchers only match tool names, not file paths or other arguments")
- input (stdin JSON): common = `session_id`, `transcript_path`, `cwd`, `permission_mode`, `hook_event_name`; tool events เพิ่ม `tool_name`, `tool_input`, `tool_use_id`; PostToolUse มี `tool_response` (ชื่อ field ยืนยันจาก SDK types/เอกสารเก่า แต่ JSON ตัวอย่างของ PostToolUse เองอ่านไม่ถึง — **[UNVERIFIED-partial]**). `Write.tool_input` = `file_path`, `content`; `Edit.tool_input` = `file_path`, `old_string`, `new_string` (ตัวอย่างใน hooks-guide ใช้ `.tool_input.file_path`)

วิธีส่ง feedback กลับให้ Claude (เลือกอย่างใดอย่างหนึ่ง "Choose one approach per hook"):

```jsonc
// A) แนะนำสำหรับ lint แบบ advisory: exit 0 + stdout เป็น JSON อย่างเดียว
{
  "hookSpecificOutput": {
    "hookEventName": "PostToolUse",
    "additionalContext": "thai-native lint docs/x.md: L12 TR-003 'อย่างไรก็ตาม' → 'แต่'; L20 AI-001 'ในยุคปัจจุบัน' (ตัดทิ้ง)"
  }
}
```
```text
B) exit 2 + เขียนเหตุผลลง stderr  → PostToolUse: "Shows stderr to Claude; the tool already ran"
C) exit 0 + {"decision": "block", "reason": "..."}  → อยู่ในตาราง decision control ของ PostToolUse
```

- `additionalContext` ถูกห่อเป็น system reminder วาง "next to the tool result"; cap 10,000 ตัวอักษร (เกินจะถูกเขียนเป็นไฟล์ + preview 2,000 ตัวอักษร); ต้องอยู่ใน `hookSpecificOutput` ("if you place it at the top level of the JSON, Claude Code silently ignores it"); เขียนเป็นข้อเท็จจริง ไม่ใช่คำสั่ง ("Text framed as out-of-band system commands can trigger Claude's prompt-injection defenses")
- stdout ต้องมี JSON อย่างเดียว ("Print nothing but the JSON object to stdout")
- ความหมายของ C) สำหรับ *command* hook บน PostToolUse (turn จบหรือป้อน reason ให้ Claude?) เอกสารส่วนนั้นอ่านไม่ถึง — สำหรับ *prompt* hook ระบุว่า "by default the turn ends and the `reason` appears in the chat as a warning line. Set `continueOnBlock: true` to feed the `reason` back" → **[AMBIGUOUS]** จึงแนะนำ A)

### 0.7 `UserPromptSubmit` (ถ้าจะใช้) **[DOC]**

```json
{
  "hookSpecificOutput": {
    "hookEventName": "UserPromptSubmit",
    "additionalContext": "thai-native: ผู้ใช้ตั้ง register=neutral, particle=none, pronoun=เรา"
  }
}
```

- หรือพิมพ์ plain text ออก stdout ก็ได้ ("`UserPromptSubmit`… Claude Code adds plain-text stdout as context")
- ไม่รองรับ matcher (fire ทุก prompt, รวม "turns Claude Code starts on its own"); default timeout 30 วินาที; timeout แล้ว "Claude Code blocks the prompt" (ใน SDK) → script ต้องเร็วมาก
- exit 2 = block prompt — ห้ามใช้; ข้อยกเว้น: plugin UserPromptSubmit hook ที่ exit 2 พร้อม stderr ว่าไฟล์หาย (`No such file or directory`) ถือเป็น non-blocking error
- input มี `prompt`

### 0.8 ตัวแปร: อะไรใช้ได้ที่ไหน **[DOC]**

| ตัวแปร | SKILL.md body (Claude Code) | hook `command`/`args` | hook process env | Bash tool env |
| :- | :- | :- | :- | :- |
| `$ARGUMENTS`, `$ARGUMENTS[N]`, `$N`, `$name` | Yes | – | – | – |
| `${CLAUDE_SKILL_DIR}` | Yes ("For plugin skills, this is the skill's subdirectory within the plugin, not the plugin root") | – | – | No |
| `${CLAUDE_PLUGIN_ROOT}` | Yes (plugin skills only) | Yes | `CLAUDE_PLUGIN_ROOT` | **No** |
| `${CLAUDE_PLUGIN_DATA}` | Yes (plugin skills only) | Yes | `CLAUDE_PLUGIN_DATA` | **No** |
| `${CLAUDE_PROJECT_DIR}` | Yes | Yes | `CLAUDE_PROJECT_DIR` | No |
| `${CLAUDE_SESSION_ID}`, `${CLAUDE_EFFORT}` | Yes | – | – | – |
| `${user_config.KEY}` | Yes (non-sensitive only; sensitive → placeholder) | exec-form `args` only (**shell-form command ถูก reject**) | `CLAUDE_PLUGIN_OPTION_<KEY>` (uppercased) | No |

> "The variables aren't present in the environment of commands Claude runs through the Bash tool… In skill, command, and agent content, write the `${...}` reference in the Markdown body instead" → script ที่ Claude เรียกผ่าน Bash ต้องรับ path เป็น argument
>
> นอก Claude Code plugin (npx skills, claude.ai, Codex) `${CLAUDE_PLUGIN_DATA}` / `${user_config.*}` จะเหลือเป็น literal → script ต้องตรวจว่า argument ขึ้นต้น `${` แล้ว fallback; claude.ai chat: "`${CLAUDE_SKILL_DIR}`… Claude Code and Cowork replace… In chat on claude.ai, the skill's whole folder, scripts included, is copied into the code execution sandbox, so also keep the path readable relative to `SKILL.md`"

### 0.9 ที่เก็บข้อมูลถาวร / user preference **[DOC]**

- `${CLAUDE_PLUGIN_DATA}` → `~/.claude/plugins/data/<id>/` (`<id>` = plugin id ที่แทนอักขระอื่นด้วย `-` เช่น `thai-native@thai-native` → `thai-native-thai-native`), "created on first reference and kept across plugin updates"; **ถูกลบเมื่อ uninstall จาก scope สุดท้าย** (เว้น `--keep-data`); เอกสารแนะนำใช้กับ "`node_modules`, virtual environments, and caches"
- ห้ามเขียน state ลง `${CLAUDE_PLUGIN_ROOT}` ("the path changes when the plugin updates. Don't write state there")
- `userConfig` (non-sensitive) เก็บใน `~/.claude/settings.json` ใต้ `pluginConfigs` รูปแบบ `{"pluginConfigs": {"<plugin>@<marketplace>": {"options": {...}}}}` (shape ดูจากตัวอย่าง `cc-plugin-agents-md@builtin` ในหน้า memory); แสดงเป็นแถวใน `/config` (v2.1.269+); dialog เด้งเฉพาะใน `/plugin` แบบ interactive; `claude plugin install` จาก shell ไม่ถาม (ใช้ `--config KEY=VALUE`); เปิดใหม่ได้ด้วย `/plugin configure <plugin>@<marketplace>`; CLI มี `claude plugin configure … --values-stdin` **[CLI help]**
- Cowork: "Cowork doesn't prompt for values" → ทุก option ต้องมี `default`
- `options` ใน userConfig ต้อง Claude Code ≥ v2.1.271 ("users on Claude Code versions before v2.1.271 can't load the plugin")

ข้อเสนอสำหรับ thai-native (layered, portable):
1. defaults: `skills/thai-writing/assets/presets.json` (อยู่ใน plugin)
2. Claude Code user-level enum prefs: `userConfig` (register / particle / pronoun) → อ่านใน skill ผ่าน `${user_config.register}`, ใน hook ผ่าน `CLAUDE_PLUGIN_OPTION_REGISTER`
3. user overrides ที่เป็นไฟล์ (glossary เพิ่มเติม): `~/.config/thai-native/` (XDG, ใช้ร่วมกันข้าม agent และไม่หายตอน uninstall) — ใช้ `${CLAUDE_PLUGIN_DATA}` เฉพาะ cache
4. project/team: `.thai-native/config.json` + `.thai-native/glossary.csv` ใน repo ของผู้ใช้ (commit ร่วมทีมได้)
5. precedence: คำสั่งใน prompt > project > user file > userConfig > preset

### 0.10 คำสั่งติดตั้งที่ผู้ใช้จะเห็น **[DOC]**

```text
# Claude Code (in session)
/plugin marketplace add YOUR_GITHUB_USER/thai-native
/plugin install thai-native@thai-native
# หรือ one-step (v2.1.275+)
/plugin install thai-native --marketplace YOUR_GITHUB_USER/thai-native

# Claude Code (shell)
claude plugin marketplace add YOUR_GITHUB_USER/thai-native
claude plugin install thai-native@thai-native

# Agent Skills CLI (Codex, Cursor, Gemini CLI, Copilot, OpenCode, …)
npx skills add YOUR_GITHUB_USER/thai-native            # project
npx skills add YOUR_GITHUB_USER/thai-native -g -a codex # global, one agent

# claude.ai / Cowork: Customize > Plugins > Add > Add marketplace (GitHub URL)
#                     หรือ Upload plugin (zip) / Customize > Skills (skill zip)
```

### 0.11 Version floor ที่ควรระบุใน README **[DOC]**

| Feature | Claude Code ขั้นต่ำ |
| :- | :- |
| `options` ใน userConfig | v2.1.271 |
| `/config` rows ของ userConfig | v2.1.269 |
| `claude plugin eval` | v2.1.269 (+ Git ≥ 2.31 ถ้ามี git) |
| `/plugin install … --marketplace` | v2.1.275 |
| อ่าน `AGENTS.md` โดยตรง | v2.1.277 |
| `skills: "."` | v2.1.221 |
| `metadata` ใน plugin.json | v2.1.222 |
| `claude plugin validate` ตรวจ MCP | v2.1.281 |

(เครื่องที่ใช้ตรวจ = v2.1.308)

---

## A. Claude Code plugin & marketplace (รายละเอียด)

### A1. Marketplace

- ไฟล์ต้องอยู่ที่ `.claude-plugin/marketplace.json`; "The directory that contains `.claude-plugin/` is called the marketplace root, and every relative plugin source resolves from it, not from `.claude-plugin/`" **[DOC]**
- Top-level fields: `name`, `owner`, `plugins` (required); `$schema`, `description`, `version`, `metadata.description`, `metadata.version`, `metadata.pluginRoot` (v2.1.239+), `forceRemoveDeletedPlugins`, `allowCrossMarketplaceDependenciesOn`, `renames` (v2.1.193+) **[DOC]**
- Plugin entry fields: `name`, `source` (required); `description`, `version`, `category`, `tags`, `strict` (default `true`), `relevance`, `dependencies`, `defaultEnabled`, `displayName`, `metadata`, `headers`, `headersHelper` + ทุก field ของ `plugin.json` ยกเว้น directory listing fields **[DOC]**
- Source types: relative path, `github` (`repo`,`ref`,`sha`), `url`, `git-subdir` (`url`,`path`,…), `npm` (`package`,`version`,`registry`), `archive` (`url`,`sha256`; v2.1.224+), `command` (v2.1.229+) **[DOC]**
- Strict mode: เมื่อมี `plugin.json` และ `strict` = `true` (default) ฟิลด์ component ใน entry จะถูก append; `strict: false` + entry มี component → `Plugin <name> has conflicting manifests…` **[DOC]** — เราไม่ใส่ component ใน entry เลย จึงไม่มีปัญหา
- Reserved marketplace names (บางส่วน): `claude-code-marketplace`, `claude-plugins-official`, `anthropic-plugins`, `agent-skills`, `anthropic-agent-skills`, `claude-community`, `inline`, `builtin`, `skills-dir`, `synced`, `npm`, `github`, ชื่อขึ้นต้น `claudeai-`, ชื่อที่มีอักขระ non-ASCII **[DOC]** → `thai-native` ปลอดภัย; Claude Desktop รับชื่อเฉพาะ "letters, digits, ".", "_", "-"; must start alphanumeric; max 128 chars"
- Validation: `claude plugin validate .` ที่ root จะตรวจทั้ง marketplace และ `plugin.json` ของ relative-path plugin; `--strict` ทำให้ warning เป็น failure; `--profile directory` บังคับเช็คแบบ directory (README/icon) **[CLI]**
- ผลจริงจาก fixture ของเรา (layout ตาม 0.1–0.6): `√ Validation passed` ทั้งแบบปกติและ `--strict` (มีแค่ directory check แจ้ง README_MISSING / ICON_MISSING เพราะ fixture ไม่มีไฟล์ README/icon) **[CLI]**
- ข้อควรรู้: validator v2.1.308 **ไม่** จับ YAML frontmatter ที่ผิด (ทดสอบ `description: test: with colon space` แล้วผ่าน) ทั้งที่ `npx skills`/strict YAML parser อาจ reject (kien-thai เคยโดน issue #1 เรื่องนี้) **[CLI][REPO]** → ควรมี CI test strict-YAML + spec check (`name` ตรง dir, ≤64, description ≤1024, เฉพาะ field ที่ spec อนุญาตสำหรับ skill ที่จะ export)
- Versioning: "If you set `version` in `plugin.json` and later push commits without changing it, `claude plugin update` prints `<name> is already at the latest version (1.0.0).`" → bump ทุก release หรือไม่ใส่เลย (ใช้ commit SHA) **[DOC]**; auto-update ของ marketplace ภายนอก default = off
- Community marketplace: ส่งผ่าน Console form `platform.claude.com/plugins/submit` (บุคคลทั่วไป) หรือ claude.ai form (Team/Enterprise); ผู้ใช้ติดตั้งด้วย `/plugin marketplace add anthropics/claude-plugins-community` → `@claude-community` **[DOC]**

### A2. Skills ใน Claude Code (ตาราง frontmatter เต็ม) **[DOC]**

| Field | ความหมายโดยย่อ (Claude Code) |
| :- | :- |
| `name` | command name; default = ชื่อ directory |
| `description` | Recommended; ใช้ตัดสินใจ auto-load; ถ้าไม่มีใช้บรรทัดแรกของ body; รวมกับ `when_to_use` ตัดที่ 1,536 ตัวอักษร |
| `when_to_use` | trigger phrases เพิ่มเติม (CC-only) |
| `argument-hint` | hint ตอน autocomplete เช่น `[issue-number]` |
| `arguments` | named positional args สำหรับ `$name` |
| `disable-model-invocation` | `true` = เรียกได้เฉพาะ `/name`; default `false` |
| `user-invocable` | `false` = ซ่อนจาก `/` menu (Claude เรียกได้อย่างเดียว); default `true` |
| `allowed-tools` | tools ที่ใช้ได้โดยไม่ถามระหว่าง turn ที่ invoke skill; "The grant clears when you send your next message"; ไม่ใช่การจำกัด tool; "Workspace trust doesn't gate this field" |
| `disallowed-tools` | เอา tool ออกระหว่าง skill active |
| `model`, `effort` | override ระหว่าง turn |
| `context: fork` + `agent` (+ `background`) | รันใน subagent (ไม่เห็นประวัติแชท) |
| `hooks` | hooks ที่ register ตอน skill ถูก invoke และอยู่ถึงจบ session |
| `paths` | glob จำกัดการ auto-load ตามไฟล์ |
| `shell` | `bash` (default) / `powershell` สำหรับ `!` |
| `metadata`, `license`, `compatibility` | ตาม Agent Skills spec; CC รับแต่ไม่ใช้ |

- Skill content lifecycle: เนื้อหาที่ render แล้ว "enters the conversation as a single message and stays there across later turns"; ไม่ re-read ไฟล์; หลัง compaction เก็บ "the first 5,000 tokens of each" รวมไม่เกิน 25,000 tokens → **กฎสำคัญต้องอยู่ต้นไฟล์ SKILL.md** **[DOC]**
- Supporting files: "Keep `SKILL.md` under 500 lines" และอ้างไฟล์ย่อยจาก SKILL.md **[DOC]**
- Troubleshooting ที่เกี่ยวข้อง: กฎที่ "must hold every time" ให้ย้ายไปเป็น hook (เช่น lint หลังแก้ไฟล์) **[DOC]** — สอดคล้องกับแนวคิด PostToolUse lint ของเรา
- Plugin root `SKILL.md` (single-skill plugin) มีได้ แต่เราใช้ `skills/` หลายตัว จึงไม่เกี่ยว

### A3. Hooks — ข้อมูลเพิ่มเติม

- Handler fields (command): `command` (required), `args`, `async`, `asyncRewake`, `shell`, `onFailure` (v2.1.295+); common: `timeout` (default 600s สำหรับ command; UserPromptSubmit 30s), `if`, `statusMessage`, `once` **[DOC]**
- `if` ใช้ permission-rule syntax เช่น `"Edit(*.ts)"`, ใช้ได้เฉพาะ tool events; แต่ file permission matching ใช้ `Edit(path)`/`Read(path)` เท่านั้น — การใช้ `if: "Write(*.md)"` จะ match หรือไม่ **[UNVERIFIED]** → กรองใน script ปลอดภัยกว่า
- Exit codes: 0 = success (อ่าน JSON); 2 = blocking error (stderr เป็นเหตุผล); อื่น ๆ = non-blocking error (ขึ้น `<hook name> hook error` + บรรทัดแรกของ stderr) **[DOC]**
- Plugin hooks "don't wait for one of the plugin's skills or commands to be used" — register ตั้งแต่โหลด plugin **[DOC]** → hook lint จะทำงานกับทุกการแก้ไฟล์ .md ของผู้ใช้ ต้องเงียบเมื่อไฟล์ไม่มีภาษาไทย และเปิด/ปิดได้ (เช่น userConfig `lint_hook: boolean` แล้วอ่าน `CLAUDE_PLUGIN_OPTION_LINT_HOOK`)
- `CLAUDE_ENV_FILE` ใช้ได้เฉพาะ SessionStart/Setup/CwdChanged/FileChanged **[DOC]**
- Hook ใน claude.ai chat = ignored; Cowork = loads **[DOC]**

### A4. Plugin evals (`claude plugin eval`) **[DOC][CLI help]**

- Layout (default `evals/` ที่ plugin root หรือกำหนดด้วย `"experimental": { "evals": "quality/evals" }`):

```text
evals/
├── <case>/
│   ├── prompt.md          # frontmatter: case fields; body: the prompt
│   ├── case.yaml          # optional: context.* (scaffold_script, history_file, add_dirs)
│   └── graders/<name>.md  # one grader per file
├── mocks/<server>/<tool>.md
└── results/<timestamp>/   # aggregate-result.json + report.html → .gitignore
```

- `prompt.md` frontmatter: `schema_version`, `name`, `description`, `tags`, `plugins`, `runs` (default 3, 1–50), `expected_outcome`, `model`, `max_turns` (default 10), `timeout_seconds` (default 300), `allowed_tools`, `append_system_prompt`, `env` (key ต้องเป็น `EVAL_[A-Z0-9_]*`); unknown key = error
- Grader frontmatter: `type` (required), `weight` (default 1), `arm` (`with-only` / `both`)
- Grader types: `regex` (`pattern`,`flags`,`match`: `not_contains` / `"count:N"`, `target`), `tool_used` (`tool`,`input_match`,`min`,`max`), `tool_order`, `file_exists`, `llm` (`criteria`,`focus`; ผ่านเมื่อ ≥2 ใน 3 votes), `baseline`. "There are no custom-code graders."
- `target`/`focus`: `last_message` (default), `trace`, `files`, `{ source: file, path: <path> }`, `mock_calls`
- Baseline: แต่ละ case รัน with-plugin และ without-plugin → `WITH`, `W/OUT`, `Δ`; `tool_used: Skill` ถูกนับเป็น indicator ไม่นับคะแนน
- CI: `claude plugin eval . --trust-plugin --json results.json --threshold 0.8 --model <pin> --judge-model <pin> --no-publish --max-cost-usd 20`; exit 0/1/2/130/143
- Isolation ที่กระทบเรา: run เริ่มใน workspace ว่าง, ไม่โหลด CLAUDE.md/settings ของผู้ใช้, tools ที่ไม่ใช่ read-only (Bash/Write/Edit) ถูกถอดออกจนกว่าจะ `--allow-tools`; เมื่อ grant Bash จะรันใต้ OS sandbox (Linux ต้องมี `bubblewrap`, `socat`) → **ต้องทดสอบว่า `!` context loader ทำงานใน eval run หรือไม่** เพราะ "The invocation still aborts… in a session where Claude doesn't have the shell tool that runs injected commands" (ประโยคนี้อยู่ในบริบท auto mode — กรณี non-auto ใน eval **[UNVERIFIED]**) ถ้า loader ทำ skill abort คะแนน Δ จะเพี้ยน → รันด้วย `--allow-tools "Bash(python3:*)"` และตรวจ trace
- ตัวอย่าง grader ที่เหมาะกับงานภาษาไทย:

```markdown
<!-- evals/slack-deploy-notice/graders/no-formal-connectives.md -->
---
type: regex
pattern: "อย่างไรก็ตาม|ในยุคปัจจุบัน|เป็นที่ทราบกันดีว่า|โดยสรุปแล้ว"
match: not_contains
target: last_message
---
```
```markdown
<!-- evals/slack-deploy-notice/graders/skill-fired.md -->
---
type: tool_used
tool: Skill
input_match: '"skill"\s*:\s*"(?:[\w-]+:)?thai-writing"'
---
```

- skill-creator format (แยกจาก plugin eval; "neither tool reads the other's case files"): `<skill>/evals/evals.json` **[REPO anthropics/skills]**

```json
{
  "skill_name": "thai-writing",
  "evals": [
    {
      "id": 1,
      "prompt": "...",
      "expected_output": "...",
      "files": ["evals/files/sample.md"],
      "expectations": ["The output uses แต่ instead of อย่างไรก็ตาม"]
    }
  ]
}
```

  **[AMBIGUOUS]** agentskills.io ใช้ key `assertions` แต่ skill-creator `references/schemas.md` ใช้ `expectations` (และ `grading.json` ของ skill-creator ใช้ `expectations[].{text,passed,evidence}` ขณะที่ agentskills.io ใช้ `assertion_results`) → ถ้าจะทำ ให้ตาม skill-creator เพราะเป็น tool ที่รันจริง
- Workspace ของ skill-creator: `<skill>-workspace/iteration-N/<eval>/{with_skill,without_skill}/{outputs,timing.json,grading.json}` + `benchmark.json` (`run_summary.with_skill.pass_rate.mean` ฯลฯ) **[DOC agentskills.io]**

### A5. claude.ai / Cowork / Directory **[DOC]**

ตารางรองรับ component (claude.com/docs/plugins/platform-support):

| Component | Chat | Cowork | Claude Code |
| :- | :- | :- | :- |
| Skills | Loads | Loads | Loads |
| Commands | Loads as a skill | Loads; `/plugin-name:command` | Loads |
| Agents | Ignored | Loads | Loads |
| Hooks (`hooks/hooks.json`) | Ignored | Loads | Loads |
| Local MCP | Ignored | Loads (Cowork บนเครื่อง) | Loads |
| MCP ที่อ้าง `${user_config.*}` | Ignored (ถ้าอยู่ใน URL) | Ignored ถ้า option ไม่มี default | Loads + prompt |
| Top-level `bin/` | Can't be installed | Can't be installed | Loads |
| LSP, output styles, themes, `settings` | Ignored | Ignored | Loads |

- Limits: เพิ่ม marketplace เองได้ ≤ 25; "Each plugin can contain up to 5,000 files and 200 MB, and 200 MB is also the largest file that **Upload plugin** accepts"; marketplace hosts ที่รับ: GitHub/GitHub Enterprise + public GitLab/Bitbucket
- Plugin zip: "The archive can hold the folder as its single top-level entry or the folder's contents directly"
- Skill zip (Customize > Skills): "The ZIP must contain the skill directory itself as its top level… a `SKILL.md` sitting at the root of the ZIP isn't recognized"; "The directory name must match the `name` field"; ขนาดสูงสุดของ skill zip **[UNVERIFIED]** (หน้าไม่ระบุ)
- Scripts ใน chat: "in chat on claude.ai it's what the code-execution environment provides" และ folder ทั้งหมดถูก copy เข้า sandbox → สคริปต์ Python stdlib รันได้ถ้าเปิด code execution
- Plugin install บน account จะ sync ไป Claude Code เป็น `<name>@synced` ด้วย
- Directory pre-submission (ที่กระทบเรา): README ≥ 40 คำ (ไม่นับ code block) = Blocks; LICENSE/`license` = Blocks; ไฟล์ที่ไม่ใช่รูป/ฟอนต์ต้อง < 256 KiB และ ≤ 512 ไฟล์ (เกิน = held) → **glossary CSV ต้อง < 256 KiB**; ห้าม `.DS_Store`/symlink/submodule/LFS; ชื่อที่เป็นคำ generic ล้วน (เช่น `test-plugin`) ถูก hold; fork ต้องใช้ชื่อของตัวเอง; security scan ดูการส่งข้อมูลที่ไม่ได้เปิดเผย → README ต้องบอกว่า "ไม่ส่งข้อมูลออกนอกเครื่อง"

---

## B. Agent Skills open standard + `npx skills`

### B1. Spec (agentskills.io/specification) **[DOC]**

| Field | Required | Constraints |
| :- | :- | :- |
| `name` | Yes | "Max 64 characters. Lowercase letters, numbers, and hyphens only. Must not start or end with a hyphen." + ห้าม `--` + "Must match the parent directory name" |
| `description` | Yes | "Max 1024 characters. Non-empty." |
| `license` | No | ชื่อ license หรือไฟล์ license ที่ bundle |
| `compatibility` | No | "Max 500 characters" |
| `metadata` | No | "a map from string keys to string values" → ใส่ version เป็น string (`"1.0"`) |
| `allowed-tools` | No | "Space-separated string… (Experimental)" ตัวอย่าง `Bash(git:*) Bash(jq:*) Read` |

- Directory: `SKILL.md` + optional `scripts/`, `references/`, `assets/`; "Keep file references one level deep from `SKILL.md`"; progressive disclosure: metadata ~100 tokens, body "< 5000 tokens recommended", "Keep your main `SKILL.md` under 500 lines"
- Validate: `skills-ref validate ./my-skill` (github.com/agentskills/agentskills/tree/main/skills-ref)
- anthropics/skills `quick_validate.py`: `ALLOWED_PROPERTIES = {'name', 'description', 'license', 'allowed-tools', 'metadata', 'compatibility'}`, name ≤ 64, description ≤ 1024 **[REPO]**

### B2. `npx skills` (vercel-labs/skills v1.7.4, MIT) **[REPO]**

- Discovery: root `SKILL.md`, `skills/`, `skills/.curated/`, `.agents/skills/`, `.claude/skills/` + agent dirs อีกหลายสิบ; walk ลึก 3 ระดับ (`skills/<name>/SKILL.md`, `skills/<category>/<name>/SKILL.md`, …); "A `SKILL.md` discovered at a shallower level shadows anything nested below it"
- **Plugin manifest discovery**: "If `.claude-plugin/marketplace.json` or `.claude-plugin/plugin.json` exists, skills declared in those files are also discovered" (รองรับ `metadata.pluginRoot` ด้วย) → layout 0.1 ของเราถูกค้นเจอทั้งทาง `skills/` และ manifest
- คำสั่ง: `npx skills add <owner/repo>` (Node ≥ 22.20); `-g` global, `-a <agent>`, `-s <skill>`, `--list`, `--copy` (default = symlink), `-y`, `--all`
- ปลายทางตาม agent (บางส่วน): Claude Code `.claude/skills/` / `~/.claude/skills/`; Codex `.agents/skills/` / `~/.agents/skills/`; Cursor `.agents/skills/` / `~/.cursor/skills/`; Gemini CLI `.agents/skills/` / `~/.gemini/skills/`; GitHub Copilot `.agents/skills/` / `~/.copilot/skills/`; OpenCode `.agents/skills/` / `~/.config/opencode/skills/`
- ตาราง compatibility ของ vercel: `allowed-tools` รองรับเกือบทุก agent; `context: fork` มีแค่ Claude Code; Hooks มีแค่ Claude Code, Cline, Kiro CLI
- ผลต่อการออกแบบ: เมื่อติดตั้งผ่าน `npx skills` แต่ละ skill ถูก copy/symlink **แยก directory** → skill ต้อง self-contained (อย่าอ้าง `${CLAUDE_PLUGIN_ROOT}` หรือ `../thai-writing/`) — skill ย่อย (thai-polish ฯลฯ) ถ้าใช้ script/data ของ core ต้องมี fallback หรือ build step copy ไฟล์ที่จำเป็นเข้าไป (หรือออกแบบให้ skill ย่อยสั่ง "invoke thai-writing" แทนการเรียก script ตรง)

---

## C. แพลตฟอร์มอื่น

| แพลตฟอร์ม | รูปแบบ / ตำแหน่ง | ขีดจำกัดที่ยืนยัน | หมายเหตุ |
| :- | :- | :- | :- |
| **claude.ai skill upload** | zip ที่มี `<skill-name>/SKILL.md` เป็น top-level | frontmatter เฉพาะ 6 field (hard error); `name` ≤ 64, `description` ≤ 1024 **[DOC]** | `!` ไม่ทำงาน; scripts รันใน code-execution sandbox; ขนาด zip สูงสุด **[UNVERIFIED]** |
| **claude.ai / Cowork plugin** | Customize > Plugins (marketplace จาก GitHub หรือ upload zip) | 5,000 ไฟล์ / 200 MB ต่อ plugin; ≤ 25 marketplaces **[DOC]** | chat ignore hooks/agents; Cowork โหลด hooks แต่ `!` ถูกแทนด้วย placeholder |
| **ChatGPT custom instructions** | ช่องเดียว "Custom Instructions" (Settings > Personalization) | "Free and Go users can save up to 1,500 characters… Plus, Pro, Enterprise, Business, and Education users can save up to 5,000 characters." **[DOC]** | export 2 ขนาด: ≤1,500 และ ≤5,000 ตัวอักษร (ภาษาไทยนับตามตัวอักษร Unicode — วิธีนับของ OpenAI **[UNVERIFIED]**) |
| **Custom GPT** | GPT editor | knowledge: "up to 20 files", "up to 512 MB in size and can contain 2,000,000 tokens" **[DOC]**; instructions 8,000 chars **[UNVERIFIED — ไม่มีในบทความ]** | "We're planning to retire custom GPTs… we recommend moving your workflows to Plugins"; "New GPT creation and publishing are not available on personal ChatGPT accounts, including Free, Go, Plus, and Pro"; Enterprise retirement "Dec 11, 2026" **[DOC]** → **ไม่ควรลงแรงทำ GPT** |
| **ChatGPT / Codex skills** | Codex: `.agents/skills` (ทุก dir จาก cwd ถึง repo root), `$HOME/.agents/skills`, `/etc/codex/skills`; ChatGPT: "type `@` to select a skill" **[DOC learn.chatgpt.com]** | frontmatter ต้องมี `name`, `description` | optional `agents/openai.yaml`: `interface` (`display_name`, `icon_small`, `brand_color`, `default_prompt`), `policy.allow_implicit_invocation` (default `true`; `false` ≈ `disable-model-invocation`), `dependencies.tools`; เรียกตรง `$skill-name` หรือ `/skills`; `~/.codex/skills` ไม่ถูกกล่าวถึงแล้ว (Aether ยังใช้) |
| **Gemini Gems** | Gemini app | instruction limit **[UNVERIFIED]** | "Starting in November 2026, Gems will go away on personal Google accounts and automatically transition to skills." **[DOC]** → ใช้ skill format ตัวเดียวกันได้ |
| **Gemini CLI** | skills: `.gemini/skills/` หรือ `.agents/skills/` (workspace), `~/.gemini/skills/` หรือ `~/.agents/skills/` (user); activate ผ่าน tool `activate_skill` + consent **[DOC]** | – | `gemini skills install <git-url or path>`; หมายเหตุจากเอกสาร: Gemini CLI ถูกแทนด้วย Antigravity CLI (18 Jun 2026) สำหรับ unpaid/Google One |
| **Gemini CLI extension** | `gemini-extension.json` (`name`, `version`, `description`, `contextFileName`, `mcpServers`, `excludeTools`, `settings`, `plan`, `migratedTo`) + `skills/` + `hooks/hooks.json` + `commands/*.toml` + `GEMINI.md`; ตัวแปร `${extensionPath}`, `${workspacePath}`, `${/}`; ติดตั้ง `gemini extensions install <source>` **[DOC]** | – | **ชนกัน**: ทั้ง Claude Code และ Gemini อ่าน `hooks/hooks.json` แต่ schema ของ Gemini **[UNVERIFIED]** → ถ้าจะทำ repo ให้เป็น Gemini extension ด้วย ให้ย้าย Claude hooks ไปไฟล์อื่นแล้วประกาศผ่าน `"hooks": "./hooks/claude-hooks.json"` ใน plugin.json |
| **Cursor rules** | `.cursor/rules/*.mdc` (ต้องเป็น `.mdc`; `.md` ถูก ignore) frontmatter `description`, `globs`, `alwaysApply` **[DOC]** | "Keep rules under 500 lines" | `alwaysApply: true` = ทุก chat; `globs` = auto-attach; `description` อย่างเดียว = agent ตัดสินใจ; ไม่มีทั้งคู่ = `@`-mention |
| **Cursor skills** | `.agents/skills/`, `.cursor/skills/`, `~/.agents/skills/`, `~/.cursor/skills/` + โหลด `.claude/skills/`, `.codex/skills/` เพื่อ compat **[DOC]** | – | frontmatter: `name`, `description`, `paths`, `disable-model-invocation`, `icon`, `color`, `metadata`; scripts รันได้; humanizer มี `.cursor-plugin/plugin.json` (Cursor plugin format **[UNVERIFIED spec]**) |
| **AGENTS.md** | root (+ nested; ไฟล์ใกล้ที่สุดชนะ) "just standard Markdown" **[DOC agents.md]** | – | รองรับโดย Codex, Jules, Cursor, Gemini CLI, Copilot coding agent, Windsurf, Zed, Warp, opencode ฯลฯ; Claude Code อ่าน AGENTS.md ตั้งแต่ v2.1.277 เมื่อไม่มี CLAUDE.md (ปรับได้ที่ setting "Project instructions") |
| **GitHub Copilot** | `.github/copilot-instructions.md` (repo-wide); `.github/instructions/NAME.instructions.md` + `applyTo: "**/*.md"` (path-specific; บน github.com ใช้ได้เฉพาะ cloud agent + code review); `AGENTS.md` ที่ไหนก็ได้ (ใกล้สุดชนะ) หรือ `CLAUDE.md`/`GEMINI.md` ที่ root **[DOC]** | ไม่มี hard limit (แนะนำ "no longer than 2 pages" ใน prompt ตัวอย่าง) | `excludeAgent: "code-review"` / `"cloud-agent"`; Copilot skills: `~/.copilot/skills` (จาก vercel table **[REPO]**) |

ข้อสรุปเชิงกลยุทธ์: ทั้ง OpenAI (GPT → Plugins/skills) และ Google (Gems → skills) กำลังย้ายมาใช้ "skills" → **Agent Skills `SKILL.md` คือ source of truth เดียว** ส่วน AGENTS.md / `.mdc` / copilot-instructions / ChatGPT custom-instructions เป็น "export แบบย่อ" (rules-only, ไม่มี script)

---

## D. Prior art

### D1. ตารางเทียบ (stars/forks ณ 2026-10-23 จากหน้า GitHub; commit ล่าสุดจาก clone)

| Repo | ★ / forks | License | Commit ล่าสุด | ขอบเขต | Packaging (ผล validate v2.1.308) |
| :- | :- | :- | :- | :- | :- |
| chakrit/kien-thai | 79 / 6 | MIT (© 2026 Chakrit Wichian) | 2026-07-27 | ความเป็นธรรมชาติของร้อยแก้วไทยทั่วไป | `skills/` เท่านั้น ไม่มี manifest (ติดตั้งด้วย copy/ACE) |
| Boom-Vitt/claude-thai-skills | 43 / 3 | MIT (© 2026 Vittawat) | 2026-10-22 | 12 domain skills (แปล, แคปชั่น, CS, resume, การ์ดอวยพร, หนังสือราชการ, PDPA, text processing, เลขบัตร/PromptPay, วันที่ พ.ศ., ที่อยู่, ใบกำกับภาษี) | marketplace 13 entries (`"source": "."` + ราย skill) — **fail**: ชื่อ `claude-thai-skills` ถูก reserve + `skills` paths ไม่ขึ้นต้น `./` (13 errors) |
| Aether-GenesiZ/thai-agent-skills | 1 / 0 | MIT (derivative; เก็บ LICENSE ของ upstream ไว้) | 2026-10-12 | รวม 2 repo ข้างบน + core `thai-language` (เข้าใจคำขอไทย + เขียนไทย) | root plugin `"source": "./"` — **pass**; มี installer Python สำหรับ Claude/Codex/Hermes/agy |
| PiNocPie/thai-claude-skills | 15 / 1 | MIT (repo) + credit ราย skill | 2026-08-06 | 67 template แปล/ดัดแปลงตามอาชีพ (marketing, HR, นักศึกษา) + reel-editor | 1 plugin `"skills": ["./skills"]` |
| blader/humanizer | **59.1k / 4.7k** | MIT (© 2025 Siqi Chen) | 2026-10-16 | ลบ AI tells ภาษาอังกฤษ | single `SKILL.md` ที่ root + `.claude-plugin` (`"skills": ["./"]`) + `.cursor-plugin` + `agents/openai.yaml` — **pass** |
| jzOcb/writing-style-skill | 271 / 27 | README บอก MIT แต่ **ไม่มีไฟล์ LICENSE** ใน repo | 2026-03-24 | template สไตล์การเขียน + auto-learn จาก diff | single skill; frontmatter นอก spec (`version`, `dependencies`, tool `exec`) |

ทั้งหมดเป็น MIT → เรียนรู้ไอเดีย/โครงสร้างได้เต็มที่ (ตามนโยบายเรา: ไม่ copy ข้อความ) และควรให้เครดิตใน README ส่วน "Prior art & thanks" โดยเฉพาะ kien-thai

### D2. chakrit/kien-thai — คู่เทียบที่แข็งที่สุดด้านเนื้อหา **[REPO]**

- โครง: `skills/kien-thai/SKILL.md` (363 บรรทัด) + 8 references (~2,000 บรรทัด: `ai-tells.md`, `grammar.md`, `craft.md`, `style-rules.md`, `register.md`, `examples.md`, `exemplars.md`, `forbidden-phrases.md`) + `skills/kode-thai` (audit loop "แก้ไปเรื่อยๆ จนกว่าจะไม่เจอที่ผิด") + scripts route ไป Typhoon (ollama) + pytest harness (claude/codex bare mode, with/without) + `evals/evals.json` (prompt ตาม register: tech-doc, marketing, news, personal essay)
- จุดเด่น: "กรอบการเรียบเรียง 7 ข้อ" (topic-comment, เงื่อนไขขึ้นก่อน, เว้นวรรคแทนจุด, คำลงท้ายปิดประโยค, ละประธาน/คำชี้เฉพาะ, ก็ คุมจังหวะ, เปลี่ยนหัวข้อด้วยคำถาม/แต่) — อธิบาย *สาเหตุเชิงโครงสร้าง* ไม่ใช่แค่ blocklist; rule ID แบบ slug (`chueung-stacking`, `dummy-man`, `mid-paragraph-period`); person deixis; 6 register; ทับศัพท์ 4-bucket; ทุกกฎอ้างที่มาจาก corpus จริง (Blognone, Krungsri, The Standard ฯลฯ); มีวินัย iteration + decision log; ตัดสินใจ "no LLM judge" (ให้มนุษย์ตัดสิน)
- ช่องว่าง: (1) ไม่มี manifest → ติดตั้งผ่าน `/plugin` ไม่ได้, ไม่มี one-liner; (2) หนักมาก ("SKILL.md + 8 reference รวมหลายหมื่น token" ตาม README ของเขาเอง); (3) ไม่โฟกัส genre ที่ทำงานสาย tech (Slack/LINE, PR, ticket, incident, standup); (4) ไม่มี glossary แบบข้อมูล/ปรับแต่งได้ต่อทีม; (5) ไม่มี lint แบบ deterministic ตอนใช้งานจริง (forbidden list ใช้ใน test); (6) ถามเพศ/สรรพนามทุกครั้ง ไม่มี preference ถาวร; (7) ไม่มีตัวเลข with/without ใน README; (8) frontmatter description ยาว ~750 ตัวอักษร (ยังอยู่ในเกณฑ์)

### D3. Boom-Vitt/claude-thai-skills **[REPO]**

- จุดเด่น: ครอบคลุม "ยูทิลิตีไทย" ที่ใช้จริง (PromptPay checksum, พ.ศ.↔ค.ศ., ที่อยู่/รหัสไปรษณีย์ + `provinces.json`, VAT/WHT); มีทั้ง `.py` และ `.ts`; topics ครบ; issue templates (`content_correction.yml`), CI `test.yml`, SECURITY.md, CHANGELOG, banner SVG, AGENTS.md
- ช่องว่าง: packaging พังกับ Claude Code ปัจจุบัน (ชื่อ `claude-` + path ไม่มี `./`); `thai-translate` เป็นคำแนะนำทั่วไป ไม่ลงลึกเรื่องความเป็นธรรมชาติ; ไม่มี eval
- ไม่ใช่คู่แข่งตรง — เป็นส่วนเติมเต็ม (เราไม่ควรทำ PDPA/invoice/address)

### D4. Aether-GenesiZ/thai-agent-skills **[REPO]**

- จุดเด่น: core `thai-language` เขียนคำสั่งเป็นอังกฤษ + ตัวอย่างไทย "so models with weaker Thai can follow them" (ข้อสังเกตที่ดีสำหรับ portability); ครอบคลุม *การเข้าใจ* คำขอภาษาไทย (เช่น `ช่วยดูให้หน่อย` = review), รักษา may/must/should, UI string (`บันทึกไม่ได้`); installer ข้าม harness; `evals/verification.json` บันทึกผล smoke test ต่อ harness; `sources.json` pin commit ของ upstream
- ช่องว่าง: 1 ดาว, เนื้อหา core สั้น (~250 บรรทัดรวม refs), smoke test ไม่ใช่ eval เชิงคุณภาพ, derivative ของ 2 repo

### D5. PiNocPie/thai-claude-skills **[REPO]**

- จุดเด่น: จำนวนเยอะ จัดหมวดตามอาชีพ; README ภาษาไทยเป็นกันเอง ("เริ่มใช้ใน 30 วินาที"); attribution ต่อ skill
- ช่องว่าง: เป็น template แปลจากอังกฤษ ไม่มีกฎภาษา; description บางตัวถูกตัดกลางคำ (`…อยากทำงานเร็วข.`); เลขไม่ตรงกัน (README 67 vs plugin.json "115")

### D6. blader/humanizer — ต้นแบบด้าน "repo ที่ดาวเยอะ" **[REPO]**

- โครง pattern list: กลุ่ม A–F (Staging, Rhythm by rule, Inflation, Formatting, Leftovers, Wrong reader) → 26 pattern **มีเลขกำกับ เรียงจากแรงสุด** ("§1 to §5 justify an edit on one sighting", บางข้อ *weak alone*) แต่ละข้อมี **Watch for / Problem / Before / After**; มีส่วน "How to work" (mark → draft → check → final) + "When not to act" + กฎ "Do not add a fact…"
- README: before/after อยู่บนสุด, ผล blind test ("judges preferred Humanizer's rewrite… 16 times out of 16" ลิงก์ issue), badge stars + skills.sh installs, "The five strongest tells", install แยกตามแพลตฟอร์ม (plugin, `npx skills … --agent codex`, claude.ai zip, `--agent '*'`), บอกตรง ๆ ว่า "Getting past AI detectors is not a goal"
- issue templates `new-pattern.yml`, `rewrite-problem.yml` + `scripts/validate-package.py` ใน CI

### D7. jzOcb/writing-style-skill **[REPO]**

- ไอเดียที่น่ายืม: วงจร "AI ร่าง → คนแก้ → diff → สกัดกฎ → อัปเดต SKILL.md" (`observe.py record-original/record-final`, `improve.py`), ให้ความมั่นใจ P0/P1/P2 (P0 auto-apply), backup + rollback, "Voice Dimensions" ให้คะแนน 1–10 (formal_casual ฯลฯ) เพราะ "AI 比'写得自然一点'这种话更容易理解数字"
- ช่องว่าง: ไม่มีไฟล์ LICENSE จริง, frontmatter นอก spec, ผูก log dir กับ OpenClaw

### D8. Repo ไทยอื่น ๆ — **[UNVERIFIED]**

ยังไม่ได้ค้น GitHub ทั้งระบบเพราะ quota WebSearch ของ session หมด query ที่ควรรันรอบหน้า: `"SKILL.md" thai`, `topic:thai-language claude`, `ภาษาไทย prompt style guide llm`, `thai style guide ai writing`, `skills.sh thai`, `awesome-thai` + claude/agent

---

## E. Differentiation, positioning, README

### E1. ช่องว่างในตลาดที่ thai-native เติมได้

1. **Genre ที่ทำงานสาย tech** — ไม่มี repo ไหนโฟกัส Slack/LINE/Teams, PR description, commit/issue/Jira, incident/postmortem, release notes, standup, README/เอกสาร (kien-thai โฟกัส news/marketing/blog/academic/official; Boom-Vitt เป็นยูทิลิตี; PiNocPie เป็น template งานทั่วไป)
2. **Code-switching อย่างมีระบบ** — glossary ข้อมูลจริง (CSV) ว่าคำไหนทับศัพท์/แปล/คงอังกฤษ (deploy, merge, rollback, PR, sprint) + override ต่อทีมใน repo; kien-thai มีแค่หลักการ 4-bucket
3. **Tooling แบบ deterministic** — lint (Python stdlib) ที่มี rule ID + `PostToolUse` feedback อัตโนมัติ + `thai-polish` (lint → rewrite) — ไม่มี repo ไทยไหนมี runtime lint
4. **Preference ถาวร** — register / ครับ-ค่ะ-ไม่ใส่ / ผม-ดิฉัน-เรา / สัดส่วนคำอังกฤษ ตั้งครั้งเดียว (userConfig + config file) แทนการถามทุกครั้ง
5. **วัดผลได้และเปิดเผย** — `claude plugin eval` suite (regex graders ราคาถูก + `tool_used: Skill` + llm grader สั้น ๆ) + blind A/B ให้คนไทยตัดสิน → ใส่ตาราง `WITH / W/OUT / Δ` ใน README (ไม่มี repo ไทยไหนทำ)
6. **Packaging ที่ผ่านทุกด่าน** — `claude plugin validate --strict` + directory checks + `npx skills` + claude.ai zip + exports; degrade อย่างมีเหตุผลเมื่อ `!`/hooks ใช้ไม่ได้
7. **Positioning**: "kien-thai = นักภาษาศาสตร์, thai-native = toolchain สำหรับทีม dev ไทย" — วางตัวเป็นส่วนเติมเต็ม อ้างอิงงานเขาอย่างให้เกียรติ (เพิ่มโอกาสได้ดาว/แชร์จากชุมชนเดียวกัน)

### E2. ข้อควรเลี่ยง (บทเรียนจาก prior art)

- อย่าตั้งชื่อขึ้นต้น `claude-` (validator error, directory block)
- อย่าทำ core skill หนักหลายหมื่น token — ใช้ progressive disclosure + context loader ที่ดึงเฉพาะ term ที่ match
- อย่าให้ README ตัวเลขไม่ตรงกับ manifest (PiNocPie)
- อย่าลืมไฟล์ LICENSE จริง (jzOcb)
- อย่าใช้ frontmatter นอก spec ใน skill ที่จะ export
- อย่าพึ่ง `!` injection อย่างเดียว (Cowork/claude.ai/agent อื่นใช้ไม่ได้)

### E3. README ที่ดึงดาว (สังเคราะห์จาก humanizer 59.1k★ + kien-thai + Boom-Vitt)

1. **บรรทัดแรก = ประโยคเดียวบอกคุณค่า** + badge (license, version, CI validate, skills.sh installs, stars)
2. **Before/After ภาษาไทยทันที** (เช่น ข้อความ Slack แจ้ง deploy ที่ AI เขียนแข็ง ๆ vs ฉบับธรรมชาติ) — ภาพเดียวที่คนไทยอ่านแล้ว "ใช่เลย"
3. **ตัวเลขพิสูจน์**: ตาราง eval `WITH / W/OUT / Δ` + ผล blind test คนไทย (เช่น "x/y ครั้งเลือกฉบับ thai-native") ลิงก์ issue/report
4. **Install one-liner ต่อแพลตฟอร์ม** (Claude Code plugin, `npx skills`, claude.ai zip จาก Releases, Cursor/Copilot/ChatGPT exports)
5. **Pattern catalog มีเลข/ID** แบบ humanizer ("ข้อผิดที่เจอบ่อยที่สุด 5 ข้อ" + ลิงก์ไปรายการเต็ม)
6. **"เมื่อไหร่ไม่ควรใช้" + ความเป็นส่วนตัว** ("ไม่ส่งข้อมูลออกนอกเครื่อง", ไม่ใช่เครื่องมือหลบ AI detector)
7. **สองภาษา**: README.md ภาษาไทยเป็นหลัก (กลุ่มเป้าหมาย) + สรุปอังกฤษช่วงต้น หรือแยก `README.en.md` (ดึง global dev + search)
8. **Topics**: `agent-skills`, `claude-code`, `claude-skills`, `claude-plugin`, `thai`, `thai-language`, `thai-nlp`, `localization`, `writing`, `ai-writing`, `codex`, `cursor`
9. **Contribution path**: issue templates "เพิ่มคำศัพท์", "รายงานประโยคแข็ง", "เสนอ lint rule" + CI ที่ validate glossary/patterns
10. ส่งเข้า `claude-plugins-community` (Console form) และให้ติดตั้งผ่าน `npx skills` เพื่อขึ้นบน skills.sh

---

## F. ผลต่อการออกแบบ thai-native (checklist ส่งต่อ DESIGN.md)

1. Layout ตาม 0.1; ไม่มี `CLAUDE.md`/`bin/` ที่ root; ไม่ใส่ `skills` ใน marketplace entry
2. Core `thai-writing` frontmatter = 6 field ของ spec เท่านั้น, description ≤ 1024 (ไทย+อังกฤษ), กฎสำคัญอยู่ต้น SKILL.md (compaction เก็บ 5,000 tokens แรก)
3. User-invoked skills ใช้ `disable-model-invocation: true` (+ `agents/openai.yaml` `policy.allow_implicit_invocation: false` สำหรับ Codex); build step strip field เหล่านี้ตอน export zip ไป claude.ai
4. `!` context loader: `python3 "${CLAUDE_SKILL_DIR}/scripts/thai_native.py" context …` + `allowed-tools: Bash(python3:*)`; script **exit 0 เสมอ**, ไม่มี stderr, output สั้น, ตรวจ argument ที่เป็น literal `${...}`; SKILL.md มี fallback text เมื่อ injection ไม่ทำงาน
5. Hook: exec form + `${CLAUDE_PLUGIN_ROOT}`; กรอง `.md` ใน script; ตอบด้วย `hookSpecificOutput.additionalContext` (ข้อความเชิงข้อเท็จจริง < 10,000 chars); ปิดได้ผ่าน userConfig (`CLAUDE_PLUGIN_OPTION_*`); เงียบเมื่อไม่มีภาษาไทย; Windows อาจไม่มี `python3` (hook จะเป็น non-blocking error)
6. UserPromptSubmit: ถ้าทำ ต้อง < 30s, ไม่มี matcher (fire ทุก prompt) → แนะนำ **ไม่ทำใน v0.1** หรือทำแบบ opt-in เพราะเพิ่ม context ทุก prompt
7. Config: userConfig (มี `default` ทุกตัว) + ไฟล์ XDG user + `.thai-native/` project; `${CLAUDE_PLUGIN_DATA}` ใช้เป็น cache
8. ข้อมูล (glossary/patterns) แต่ละไฟล์ < 256 KiB; plugin ≤ 512 ไฟล์
9. Evals: `evals/` ที่ root ตาม `claude plugin eval` (regex not_contains สำหรับ AI tells, `tool_used: Skill`, llm grader สั้น) + `--allow-tools "Bash(python3:*)"` เพื่อให้ loader รัน; pin `--model` ใน CI; `evals/results/` ใส่ `.gitignore`
10. Exports: `exports/AGENTS.md`, `exports/cursor/thai-native.mdc` (`description` + `globs: "**/*.md"` หรือ `alwaysApply`), `exports/copilot/copilot-instructions.md` + `thai.instructions.md` (`applyTo`), `exports/chatgpt/custom-instructions-1500.txt` และ `-5000.txt`; ไม่ทำ Custom GPT/Gem
11. CI: `claude plugin validate --strict .` + strict-YAML/spec check ของทุก SKILL.md + ขนาดไฟล์ + test ของ scripts

---

## G. รายการที่ยังไม่ยืนยัน / กำกวม

| เรื่อง | สถานะ | วิธีปิด |
| :- | :- | :- |
| ผลของ `{"decision":"block","reason":…}` สำหรับ *command* hook บน PostToolUse (turn จบ vs ป้อนให้ Claude) | AMBIGUOUS | ทดสอบใน session จริง หรืออ่านหน้า hooks ส่วน "PostToolUse decision control" ด้วยวิธีอื่น |
| ตัวอย่าง JSON input ของ PostToolUse (ชื่อ `tool_response`) | UNVERIFIED-partial | log stdin จาก hook จริงหนึ่งครั้ง |
| `${user_config.KEY}` ถูกแทนในบรรทัด `!` ก่อนรันหรือไม่ | UNVERIFIED | ทดสอบ (เอกสารยืนยันเฉพาะ `${CLAUDE_SKILL_DIR}` ว่าใช้ใน injection ได้) |
| ตัวแปร `${...}` ถูกแทนใน `allowed-tools` หรือไม่ (เพื่อทำ rule แคบแบบ `Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/*)`) | UNVERIFIED | ทดสอบ |
| compound command ใน `!` เช่น `python3 … || true` ผ่าน permission check ด้วย `Bash(python3:*)` หรือไม่ | UNVERIFIED | ทดสอบ; ทางที่ปลอดภัยคือให้ script จัดการ error เองแล้ว exit 0 |
| `!` injection ใน `claude plugin eval` run (Bash ถูกถอด/sandbox) | UNVERIFIED | รัน eval 1 case ด้วย `--keep-temp` แล้วดู trace |
| `if: "Write(*.md)"` ใน hook | UNVERIFIED | กรองใน script แทน |
| การอัปโหลด *plugin* zip ใน claude.ai เข้มเรื่อง frontmatter เหมือน skill zip หรือไม่ | AMBIGUOUS | ทดลองอัปโหลด |
| ขนาดสูงสุดของ skill zip บน claude.ai | UNVERIFIED | – |
| Custom GPT instructions 8,000 chars | UNVERIFIED (ไม่อยู่ในบทความ) | ไม่สำคัญเพราะ GPT กำลังถูก retire |
| ขีดจำกัด instructions ของ Gemini Gems | UNVERIFIED | ไม่สำคัญ (Gems → skills พ.ย. 2026) |
| วิธีนับตัวอักษรภาษาไทยของ ChatGPT custom instructions | UNVERIFIED | ทดสอบวาง 1,500 ตัวอักษรไทย |
| ChatGPT skill upload format | UNVERIFIED | learn.chatgpt.com ยืนยันแค่ `@` เลือก skill |
| Schema `hooks/hooks.json` ของ Gemini CLI | UNVERIFIED | อ่าน geminicli.com hooks docs ถ้าจะรองรับ extension |
| `.cursor-plugin/plugin.json` spec | UNVERIFIED | เห็นใน humanizer เท่านั้น |
| `agentskills.io` `assertions` vs skill-creator `expectations` | AMBIGUOUS | ใช้ `expectations` ตาม skill-creator |
| `claude plugin validate` ไม่จับ YAML frontmatter เสีย | CLI observed (v2.1.308) | เพิ่ม CI ของเราเอง |
| Thai-writing skill อื่นบน GitHub | UNVERIFIED | ค้นรอบหน้า (WebSearch quota หมด) |

---

## Sources

Claude Code docs: [plugins/publish](https://code.claude.com/docs/en/plugins/publish.md) · [plugins/marketplace-reference](https://code.claude.com/docs/en/plugins/marketplace-reference.md) · [plugins/create-marketplace](https://code.claude.com/docs/en/plugin-marketplaces) · [plugins/manifest-reference](https://code.claude.com/docs/en/plugins-reference) · [plugins/components](https://code.claude.com/docs/en/plugins/components.md) · [plugins/loading](https://code.claude.com/docs/en/plugins/loading.md) · [skills](https://code.claude.com/docs/en/skills.md) · [hooks](https://code.claude.com/docs/en/hooks.md) · [hooks-guide](https://code.claude.com/docs/en/hooks-guide.md) · [agent-sdk/hooks](https://code.claude.com/docs/en/agent-sdk/hooks.md) · [plugin-evals](https://code.claude.com/docs/en/plugin-evals.md) · [permissions](https://code.claude.com/docs/en/permissions.md) · [memory](https://code.claude.com/docs/en/memory.md) · [settings-reference](https://code.claude.com/docs/en/settings-reference.md) · [llms.txt](https://code.claude.com/docs/llms.txt)

claude.com docs: [plugins/platform-support](https://claude.com/docs/plugins/platform-support) · [plugins/build](https://claude.com/docs/plugins/build) · [skills/how-to](https://claude.com/docs/skills/how-to) · [plugins/pre-submission-checklist](https://claude.com/docs/plugins/pre-submission-checklist)

Agent Skills: [specification](https://agentskills.io/specification) · [evaluating-skills](https://agentskills.io/skill-creation/evaluating-skills) · [anthropics/skills](https://github.com/anthropics/skills) · [vercel-labs/skills](https://github.com/vercel-labs/skills)

Other platforms: [Cursor rules](https://cursor.com/docs/context/rules) · [Cursor skills](https://cursor.com/docs/context/skills) · [Codex/ChatGPT skills](https://learn.chatgpt.com/docs/build-skills) · [ChatGPT custom instructions](https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions) · [Creating a GPT](https://help.openai.com/en/articles/8554397-creating-a-gpt) · [Knowledge in GPTs](https://help.openai.com/en/articles/8843948-knowledge-in-gpts) · [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) · [Gemini CLI extension reference](https://geminicli.com/docs/extensions/reference/) · [Gemini Gems](https://support.google.com/gemini/answer/15146780) · [Copilot repository instructions](https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions) · [AGENTS.md](https://agents.md/)

Prior art: [chakrit/kien-thai](https://github.com/chakrit/kien-thai) · [Boom-Vitt/claude-thai-skills](https://github.com/Boom-Vitt/claude-thai-skills) · [Aether-GenesiZ/thai-agent-skills](https://github.com/Aether-GenesiZ/thai-agent-skills) · [PiNocPie/thai-claude-skills](https://github.com/PiNocPie/thai-claude-skills) · [blader/humanizer](https://github.com/blader/humanizer) · [jzOcb/writing-style-skill](https://github.com/jzOcb/writing-style-skill)
