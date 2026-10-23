---
name: thai-config
description: Show or change thai-native settings, such as default register, your particle (ครับ/ค่ะ), tech-term policy, numerals, slang, lint hooks and per-term overrides. Saves to your user config or to the project's .thai-native/config.json for the whole team.
disable-model-invocation: true
argument-hint: "[show | set <key> <value> [--project] | set key=value … | unset <key> | reset]"
allowed-tools: Bash(python3:*)
---

# thai-config

Script: `python3 "${CLAUDE_SKILL_DIR}/../thai-writing/scripts/thai_native.py" --project-dir "${CLAUDE_PROJECT_DIR}" config`

- With arguments (`$ARGUMENTS`): run the script with them and report the result in one or two Thai lines.
- Without arguments: run `config show`, then offer a quick setup. Ask, in one round, (1) particle: ครับ / ค่ะ / ไม่ใช้คำลงท้าย / ดูจากข้อความ, (2) default register: auto / team / business / formal / casual / social, (3) tech terms: ตามคลังคำ (auto) / คงอังกฤษ / ทับศัพท์ / ไทย (อังกฤษ) / แปลไทย, (4) lint after writing files: warn / off. Save all answers with one command, `config set particle=… register=… term_policy=… file_hook=…`, and show the final config. Until these four are set, the plugin's prompt hook asks the same questions once per session before a Thai task (`setup_prompt off` stops it).

| key | values | meaning |
|---|---|---|
| `register` | auto, formal, business, team, casual, social | default register (auto = by genre) |
| `particle` | auto, krap, ka, none | ครับ / ค่ะ / none; auto mirrors the user |
| `term_policy` | auto, keep_en, translit, th_en, translate | override every glossary term at once |
| `numerals` | arabic, thai | digits |
| `year` | auto, be, ce | พ.ศ. or ค.ศ. in dates |
| `slang` | off, light, on | slang in casual/social registers |
| `emoji` | auto, off, on | emoji in chat |
| `self_check` | auto, lint, checklist | when to run the lint |
| `file_hook` | warn, off | lint Markdown/text files after Write/Edit |
| `prompt_hook` | auto, always, off | add how the glossary writes the tech terms in your message (auto = only when the message is about Thai) |
| `prompt_cards` | off, on | also push short reference cards for the task with the glossary note (genre rules once per session, register, translation patterns). Off by default: in the 0.2.0 A/B, answers with pushed cards lost more often than without |
| `stop_hook` | auto, off | if Claude's final reply has a certain Thai error (ครับ/ค่ะ with a slash, misspelled particle), ask once for a corrected reply |
| `setup_prompt` | auto, off | until particle, register, term_policy and file_hook are set, ask for them once per session before a Thai task |
| `post_hook` | off, warn, block-once | lint Thai text before Jira/Confluence/Slack/Linear/Notion MCP tools post it |
| `learn` | off, on | thai-learn: keep local copies of Thai files Claude writes so it can learn from your edits (user config only; a project file cannot turn it on) |
| `term` | `"<term> <policy> [thai]"` | personal override for one term |

Add `--project` to save in `.thai-native/config.json` at the project root (commit it to share with the team). Claude Code users can also set register, particle, term policy and the file hook in `/plugin configure thai-native@thai-native`; the config file wins when both are set.
