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
- **A Thai lint.** 69 rules for translationese, AI-isms, register and particle errors, mechanics and spelling, in standard-library Python. Runs on demand, as a hook after Claude writes Markdown or other text files, and (opt-in) before Thai text is posted through MCP tools like Jira or Slack.
- **Up-to-date language.** A slang and modern-usage list with `trending` / `stable` / `dated` status and risk flags, updated through community issues.
- **Low token overhead.** One model-invoked skill (~150 tokens when idle). Genre details load only when needed; the glossary never enters context in full.

## Install

**Claude Code**

```text
/plugin marketplace add YOUR_GITHUB_USER/thai-native
/plugin install thai-native@thai-native
```

Install asks for four defaults (register, your particle, term policy, lint after writing files). Change them later with `/thai-native:thai-config`.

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
| `/thai-native:thai-polish [file or text]` | Polish Thai text: lint, then fix only the flagged spans. With no argument, polishes Claude's latest Thai output |
| `/thai-native:thai-translate [file or text] [for whom]` | Meaning-first translation into Thai, checked against the source |
| `/thai-native:thai-config` | Register, particle (ครับ/ค่ะ), term policy, slang, hooks |
| `/thai-native:thai-term deploy` | How a term is written per register; add team terms |

You can also just say it in chat ("write formally", "use Thai words for everything"). A chat instruction always beats saved settings.

## Team settings

Commit a `.thai-native/` folder to your team's repo:

```text
.thai-native/
├── config.json      # {"register": "team", "term_policy": "auto"}
└── glossary.csv     # team terms, same header as skills/thai-writing/assets/glossary.csv
```

Precedence: chat instruction → the repo's `.thai-native/` → your `~/.config/thai-native/` → `/plugin configure` values → defaults.

## Lint

```bash
python3 skills/thai-writing/scripts/thai_native.py lint --genre jira --file comment.md
python3 skills/thai-writing/scripts/thai_native.py lint --register team "ระบบถูกพัฒนาโดยทีมงานของเรา"
```

In Claude Code, a hook lints Markdown and other text files Claude just wrote (turn off with `/thai-native:thai-config set file_hook off`). A second hook lints Thai text before it is posted to Jira, Confluence, Slack, Linear or Notion through MCP. It is off by default: `/thai-native:thai-config set post_hook block-once` makes Claude fix clear problems once before posting, and `warn` only warns.

## Results

18 real tasks (Jira, tickets, slides, email, code review, Slack, LINE, translation, meeting notes, postmortem, UX copy, formal announcement), run in Claude Code + Sonnet 5.5 without and with the plugin. Claude Opus judged blind, twice with A/B swapped; a win counts only when both orders agree.

| | Without plugin | With thai-native |
|---|---|---|
| Judge's pick | 0 | **10** (8 ties) |
| Wins on "reads naturally" | 0 | **11** (7 ties) |
| Skill fired without being asked | – | 18/18 |
| Cost per task (single-shot) | $0.055 | $0.087 |

The judge is also Claude, so treat this as a smoke test; human Thai raters are the real benchmark. Verbatim before/after examples are in the [Thai README](README.md); all answers, judge reasons and the rating protocol are in [`bench/`](bench/).

## Design

[`docs/DESIGN.md`](docs/DESIGN.md) (Thai) explains the architecture. Measured on Claude: the same content costs about 2.1× more tokens in Thai than in English, so procedural instructions in the skill are English while voice, examples and checklists are Thai. The first Thai task in a session loads about 3,300 tokens (SKILL.md, settings, core terms); a genre file adds about 1,000–1,600. Most of the extra cost in the bench comes from one or two extra tool round trips, which a long session pays only once.

## Privacy

Nothing leaves your machine. Scripts use only the Python standard library and read only the plugin's files, your config files and the files you ask them to check. This is not a tool for evading AI detectors.

## Contributing

Found stiff or translated Thai? Open an "unnatural Thai" issue. To add or change a term, open a "new term" issue or send a PR to `glossary.csv`. Details in [CONTRIBUTING.md](CONTRIBUTING.md) (Thai).

## Credits

[chakrit/kien-thai](https://github.com/chakrit/kien-thai) (the deepest work on natural Thai prose; pairs well with this plugin for long-form writing), [blader/humanizer](https://github.com/blader/humanizer), [Boom-Vitt/claude-thai-skills](https://github.com/Boom-Vitt/claude-thai-skills), the Royal Institute of Thailand, PyThaiNLP, and the researchers cited in `docs/research/`.

## For maintainers

Before publishing, replace the GitHub user and owner-name placeholders across the repo and rebuild the exports (then delete this section):

```bash
python3 tools/set_owner.py <github-user> "<Your Name>"
python3 tools/build_exports.py
```

Release zips are built when you push a tag that matches the version in `.claude-plugin/plugin.json` (e.g. `v0.1.0`).

## License

[MIT](LICENSE)
