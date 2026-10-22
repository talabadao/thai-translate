<p align="center"><img src=".claude-plugin/icon.png" width="96" alt="thai-native"></p>

<h1 align="center">thai-native</h1>

<p align="center"><b>Make AI write Thai the way Thai tech teams actually write.</b><br>
Jira · PR reviews · Slack/LINE · email · slides · docs · English→Thai translation</p>

<p align="center"><a href="README.md">ภาษาไทย</a></p>

Claude's Thai is grammatical, but Thai readers can often tell it was translated or machine-written: neutral passives with `ถูก…โดย`, calques like `ตรวจสอบให้แน่ใจว่า` ("make sure that"), calling teammates `คุณ`, polite particles on slides, translating `deploy` as `การปรับใช้`. thai-native is a Claude Code plugin and an Agent Skill that fixes this at three levels: sentence structure, register, and technical vocabulary.

## What it does

- **Context first.** Before writing, it decides who reads, through which channel, what kind of text it is and what the reader should do next, then picks register, pronouns and particles to match.
- **Five registers.** `formal`, `business`, `team`, `casual`, `social`, mapped from the five register levels taught in Thai schools. Chosen per genre by default, or set by you.
- **Per-term vocabulary policy.** A glossary of 375 tech-workplace terms says, for each term, whether to keep English, transliterate (Royal Institute spelling), write Thai (English), or translate. Teams can add their own `.thai-native/glossary.csv`.
- **Research-backed rules.** Thai grammar and connectors, translation theory (Skopos, Interpretive Theory, translationese universals), Thai register and workplace pragmatics, and how LLMs drift into English-shaped Thai. See `docs/research/`.
- **A Thai lint.** 69 rules for translationese, AI-isms, register and particle errors, mechanics and spelling, in standard-library Python. Runs on demand, as a hook after Claude writes Markdown files, and (opt-in) before Thai text is posted through MCP tools like Jira or Slack.
- **Up-to-date language.** A slang and modern-usage list with `trending` / `stable` / `dated` status and risk flags, updated through community issues.
- **Low token overhead.** One model-invoked skill (~150 tokens when idle). Genre details load only when needed; the glossary never enters context in full.

## Install

**Claude Code**

```text
/plugin marketplace add YOUR_GITHUB_USER/thai-native
/plugin install thai-native@thai-native
```

**claude.ai / Cowork**: Customize → Plugins → Add marketplace with this repo's URL, or upload `thai-writing.zip` from [Releases](../../releases) under Customize → Skills.

**Codex, Cursor, Gemini CLI, Copilot and other Agent Skills clients**

```bash
npx skills add YOUR_GITHUB_USER/thai-native
```

**ChatGPT, Cursor rules, Copilot instructions, AGENTS.md**: see [`exports/`](exports/) (condensed rules, no lint).

## Use

The `thai-writing` skill loads by itself whenever Claude writes Thai. User commands:

| Command | What it does |
|---|---|
| `/thai-native:thai-polish [file or text]` | Polish Thai text: lint, then fix only the flagged spans |
| `/thai-native:thai-translate [file or text] [for whom]` | Meaning-first translation into Thai, checked against the source |
| `/thai-native:thai-config` | Register, particle (ครับ/ค่ะ), term policy, slang, hooks |
| `/thai-native:thai-term deploy` | How a term is written per register; add team terms |

## Results

See [`bench/`](bench/) for the blind A/B setup (Claude Code with vs. without the plugin on 18 real tasks) and the latest report. Human Thai raters are the real benchmark; the LLM judge is a smoke test.

## Design

[`docs/DESIGN.md`](docs/DESIGN.md) (Thai) explains the architecture. Measured on Claude: the same content costs about 2.1× more tokens in Thai than in English, so procedural instructions in the skill are English while voice, examples and checklists are Thai.

## Privacy

Nothing leaves your machine. Scripts use only the Python standard library and read only the plugin's files and your config files. This is not a tool for evading AI detectors.

## Credits

[chakrit/kien-thai](https://github.com/chakrit/kien-thai) (the deepest work on natural Thai prose; pairs well with this plugin for long-form writing), [blader/humanizer](https://github.com/blader/humanizer), [Boom-Vitt/claude-thai-skills](https://github.com/Boom-Vitt/claude-thai-skills), the Royal Institute of Thailand, PyThaiNLP, and the researchers cited in `docs/research/`.

## License

[MIT](LICENSE)
