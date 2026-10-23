<p align="center"><img src=".claude-plugin/icon.png" width="96" alt="thai-native"></p>

<h1 align="center">thai-native</h1>

<p align="center"><b>Make AI write Thai the way Thai tech teams actually write.</b><br>
Jira · PR reviews · Slack/LINE · email · slides · docs · English→Thai translation</p>

<p align="center"><a href="README.md">ภาษาไทย</a></p>

Claude's Thai is grammatical, but Thai readers can often tell it was translated or machine-written: neutral passives with `ถูก…โดย`, calques like `ตรวจสอบให้แน่ใจว่า` ("make sure that"), calling teammates `คุณ`, polite particles on slides, translating `deploy` as `การปรับใช้`. thai-native is a Claude Code plugin and an Agent Skill that fixes this at three levels: sentence structure, register, and technical vocabulary.

## What it does

- **Context first.** Before writing, it decides who reads, through which channel, what kind of text it is and what the reader should do next, then picks register, pronouns and particles to match.
- **Five registers.** `formal`, `business`, `team`, `casual`, `social`, mapped from the five register levels taught in Thai schools. Chosen per genre by default, or set by you.
- **Per-term vocabulary policy.** A glossary of 495 tech-workplace terms says, for each term, whether to keep English, transliterate (Royal Institute spelling), write Thai (English), or translate. Teams can add their own `.thai-native/glossary.csv`.
- **Research-backed rules.** Thai grammar and connectors, translation theory (Skopos, Interpretive Theory, translationese universals), Thai register and workplace pragmatics, and how LLMs drift into English-shaped Thai. See `docs/research/`.
- **Terms pushed, knowledge indexed.** Whenever a message is about Thai writing, a hook tells Claude how the glossary writes the tech terms in it. The rest of the knowledge is split into 183 cards with IDs, searchable by ID, genre or keyword (`card`, `search`, `prep`), and attached to lint findings where they apply.
- **A Thai lint.** 75 rules for translationese, AI-isms, register and particle errors, mechanics and spelling, in standard-library Python. Runs on demand, as a hook after Claude writes Markdown or other text files (with a ❌/✅ example of each flagged rule), and (opt-in) before Thai text is posted through MCP tools like Jira or Slack.
- **Checks a script can decide.** Translations are checked against the source (numbers, negation, might/should/must, terms); polishing restores paragraphs that got worse; and if Claude's final reply has a certain error (ครับ/ค่ะ written with a slash, a misspelled particle), a Stop hook asks for one corrected reply.
- **Learns from your edits** (`thai-learn`, opt-in). Keeps local copies of Claude's Thai drafts, compares them with your edited versions and proposes your own terms and lint rules; you approve each one.
- **Up-to-date language.** A slang and modern-usage list with `trending` / `stable` / `dated` status and risk flags, updated through community issues.
- **Low token overhead.** One model-invoked skill (~150 tokens when idle). Genre details load only when needed; the glossary never enters context in full.

## Install

**Claude Code**

```text
/plugin marketplace add YOUR_GITHUB_USER/thai-native
/plugin install thai-native@thai-native
```

Lint, hooks and the glossary need `python3` (3.8+, standard library only); without it the skill still works and the hooks stay silent. Install asks for four defaults (register, your particle, term policy, lint after writing files). Change them later with `/thai-native:thai-config`.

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
| `/thai-native:thai-learn` | Review what was learned from your edits and accept or reject each proposal (turn on `learn` first) |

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

30 real tasks (Jira, tickets, slides, email, code review, Slack, LINE, translation, meeting notes, postmortem, UX copy, formal announcement, and term-heavy tasks). Answers come from Claude Code + Sonnet 5.5; judges compare two answers blind, twice with A/B swapped, and a win counts only when both orders agree. Two baselines: plain Claude, and Claude with a one-sentence system prompt ("write natural Thai the way Thai tech teams write"), which separates the plugin's effect from simply asking for good Thai.

**Measured by script: clearly better**

| | Plain Claude | + one-sentence hint | thai-native |
|---|---|---|---|
| Task terms written as the glossary says | 87% | 88% | **93%** |
| Lint errors+warnings per 1,000 Thai chars (single-shot) | 1.40 | 1.14 | **0.50** |
| Lint errors+warnings per 1,000 Thai chars (multi-turn sessions) | 1.71 | 1.30 | **0.81** |
| Answers with "ครับ/ค่ะ" written with a slash | 5/30 (17%) | 4/90 (4%) | **0/90** |

**Judged by LLMs: beats plain Claude, not yet distinguishable from the one-sentence hint**

| thai-native vs | Judge | Wins | Losses | Ties |
|---|---|---|---|---|
| Plain Claude (1 run) | Opus | **17** | 8 | 5 |
| Plain Claude (1 run) | Haiku | **17** | 4 | 9 |
| Plain Claude (1 run) | Majority of 3 judges | **18** | 4 | 8 |
| One-sentence hint (3 runs) | Opus | 37 | 33 | 20 |
| One-sentence hint (3 runs) | Haiku | **38** | 16 | 36 |

**Cost and time**

| | Plain Claude | + one-sentence hint | thai-native |
|---|---|---|---|
| Per task, single-shot | $0.057 | $0.083 | $0.092 |
| Per 4–6 turn session | $0.133 | $0.115 | $0.156 (+18%) |
| Wall-clock per session | 44 s | 45 s | 56 s (+30%) |

Read with care: judges disagree with each other (Opus and Haiku agree on 44% of verdicts, kappa 0.17), and 14 of 30 tasks flip between a win and a loss across three runs, so the judged gap to the one-sentence hint is within noise. Opus's reasons point to two fixable causes, both fixed after this run and not yet re-measured: no polite particle when the user hasn't set one (installation asks for it), and translating team terms in documents for developers. The 0.2.0 numbers first published here (21–2, "judged by Opus") were in fact judged by Sonnet 5.5, because the bench didn't pin the judge model; it does now. All answers, judge reasons and blind rating sheets are in [`bench/`](bench/). With judges this inconsistent, 3–5 Thai developers rating blind will settle more than any model can.

## Design

[`docs/DESIGN.md`](docs/DESIGN.md) (Thai) explains the architecture. Measured on Claude: the same content costs about 2.1× more tokens in Thai than in English, so procedural instructions in the skill are English while voice, examples and checklists are Thai. The first Thai task in a session loads about 3,300 tokens (SKILL.md, settings, core terms); a genre file adds about 1,000–1,600; the term note on a Thai message is at most ~250 tokens. Most of the extra cost in the bench comes from one or two extra tool round trips, which a long session pays only once.

## Privacy

Nothing leaves your machine. Scripts use only the Python standard library and read only the plugin's files, your config files and the files you ask them to check. `thai-learn` is off by default; when on, draft copies stay in the plugin's data folder on your machine for 30 days (`learn forget` deletes them). This is not a tool for evading AI detectors.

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

Release zips are built when you push a tag that matches the version in `.claude-plugin/plugin.json` (e.g. `v0.2.1`).

## License

[MIT](LICENSE)
