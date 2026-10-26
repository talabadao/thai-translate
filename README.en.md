<p align="center"><img src=".claude-plugin/icon.png" width="96" alt="thai-native"></p>

<h1 align="center">thai-native</h1>

<p align="center"><b>Make AI write Thai the way Thai people actually write, at work, in school and in everyday life.</b><br>
Strongest for tech teams: Jira · PR reviews · Slack/LINE · email · slides · docs · English→Thai translation<br>
Also: office reports and HR documents · theses · social posts and press releases · messages to family, invitations · resumes</p>

<p align="center"><a href="README.md">ภาษาไทย</a></p>

Claude's Thai is grammatical, but Thai readers can often tell it was translated or machine-written: neutral passives with `ถูก…โดย`, calques like `ตรวจสอบให้แน่ใจว่า` ("make sure that"), calling teammates `คุณ`, polite particles on slides, translating `deploy` as `การปรับใช้`, a LINE message to mum that opens like an official letter, condolences calqued from "my thoughts are with you". thai-native is a Claude Code plugin and an Agent Skill that fixes this at three levels: sentence structure, register, and vocabulary.

## What it does

**What one request goes through**

```mermaid
flowchart TD
    U["You ask for Thai writing"] --> H["Hook before Claude reads the message<br/>asks for missing settings · glossary terms"]
    H --> S["thai-writing skill<br/>read context → pick register and particle<br/>→ plan the points → write Thai directly"]
    S <--> K["Knowledge loaded on demand<br/>14 genres · 232 cards · 646-term glossary"]
    S --> L["Script checks<br/>96 lint rules · translation vs source"]
    L --> G{"Final-reply gate<br/>a certain error?"}
    G -- "yes: one corrected reply" --> S
    G -- "no" --> R["Draft ready to paste"]
    R -. "thai-learn, opt-in" .-> T["Learn from your edits<br/>local, rules you approve"]
```

- **Context first.** Before writing, it decides who reads, through which channel, what kind of text it is and what the reader should do next, then picks register, pronouns and particles to match.
- **Five registers.** `formal`, `business`, `team`, `casual`, `social`, mapped from the five register levels taught in Thai schools. Chosen per genre by default, or set by you.
- **Genre know-how.** Reference files for 14 kinds of writing, researched from Thai sources: Jira, PR review, chat, email, slides, docs, UX copy, official letters, office documents (reports, proposals, HR and finance, following Thai labour and debt-collection law), academic writing (theses, abstracts, Thai APA), social posts and ad copy (within consumer-protection rules), articles and press releases, personal and ceremonial writing (words used with monks, wreath ribbons, invitations), and job applications.
- **Per-term vocabulary policy.** A glossary of 644 terms (tech, office, academic, marketing, job hunting) says, for each term, whether to keep English, transliterate (Royal Institute spelling), write Thai (English), or translate. Teams can add their own `.thai-native/glossary.csv`.
- **Research-backed rules.** Thai grammar and connectors, translation theory (Skopos, Interpretive Theory, translationese universals), Thai register and workplace pragmatics, and how LLMs drift into English-shaped Thai. See `docs/research/`.
- **Terms pushed, knowledge indexed.** Whenever a message is about Thai writing, a hook tells Claude how the glossary writes the tech terms in it. The rest of the knowledge is split into 230 cards with IDs, searchable by ID, genre or keyword (`card`, `search`, `prep`), and attached to lint findings where they apply.
- **A Thai lint.** 94 rules for translationese, AI-isms, register and particle errors, mechanics and spelling, in standard-library Python. Runs on demand, as a hook after Claude writes Markdown or other text files (with a ❌/✅ example of each flagged rule), and (opt-in) before Thai text is posted through MCP tools like Jira or Slack.
- **Checks a script can decide.** Translations are checked against the source (numbers, negation, might/should/must, terms); polishing restores paragraphs that got worse; and if Claude's final reply has a certain error (ครับ/ค่ะ written with a slash, a misspelled particle), a Stop hook asks for one corrected reply.
- **Learns from your edits** (`thai-learn`, opt-in). Keeps local copies of Claude's Thai drafts, compares them with your edited versions and proposes your own terms and lint rules; you approve each one.
- **Up-to-date language.** A slang and modern-usage list with `trending` / `stable` / `dated` status and risk flags, updated through community issues.
- **Low token overhead.** One model-invoked skill; `claude plugin details` puts the always-on cost at ~790 tokens (thai-writing ~280, five user-invoked commands ~80–120 each). Genre details load only when needed; the glossary never enters context in full.

## Install

**Claude Code**

```text
/plugin marketplace add Sophon-Kr/thai-native
/plugin install thai-native@thai-native
```

Lint, hooks and the glossary need `python3` (3.8+, standard library only); without it the skill still works and the hooks stay silent (on Windows, make Python available as `python3`, or every hook is silently off).

Four settings: your particle, register, term policy and lint after writing files.
- Set them at install, or later with `/plugin configure thai-native@thai-native` or `/thai-native:thai-config`.
- Until they are set, the first Thai task in a session makes Claude ask for them and save them (once per session).
- `/thai-native:thai-config set setup_prompt off` stops the question; in `claude -p` or CI with nobody to answer, set `THAI_NATIVE_SETUP_PROMPT=off`.

**claude.ai / Cowork**: Customize → Plugins → Add marketplace with this repo's URL, or upload `thai-writing.zip` from [Releases](../../releases) under Customize → Skills (`thai-native-plugin.zip` on the same page is the whole plugin).

**Codex, Cursor, Gemini CLI, Copilot and other Agent Skills clients**

```bash
npx skills add Sophon-Kr/thai-native
```

Install only `thai-writing`; the other skills rely on Claude Code features.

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

These commands run from a clone of this repo (`comment.md` is your own file). Plugin users get the same checks through the hooks and `/thai-native:…` commands.

```bash
python3 skills/thai-writing/scripts/thai_native.py lint --genre jira --file comment.md
python3 skills/thai-writing/scripts/thai_native.py lint --register team "ระบบถูกพัฒนาโดยทีมงานของเรา"
```

In Claude Code, a hook lints Markdown and other text files Claude just wrote (turn off with `/thai-native:thai-config set file_hook off`). A second hook lints Thai text before it is posted to Jira, Confluence, Slack, Linear or Notion through MCP. It is off by default: `/thai-native:thai-config set post_hook block-once` makes Claude fix clear problems once before posting, and `warn` only warns.

## Results

The bench has two task sets:
- **30 short tasks**: Jira, tickets, slides, email, code review, Slack, LINE, translation, meeting notes, postmortem, UX copy, a formal announcement, and term-heavy tasks.
- **16 tasks outside tech**: four each for office, academic, public content and personal life.
- **9 long tasks**: answers around 2,500 Thai characters.

Answers come from Claude Code + Sonnet 5.5. Three judges (Fable 5.1, Opus 5.5, Haiku 5.5) compare two answers blind, twice with A/B swapped, and a win counts only when both orders agree. Nine models from other vendors then judged the same pairs through GitHub Copilot. There are two baselines:
- plain Claude;
- Claude with a one-sentence system prompt ("write natural Thai the way Thai tech teams write"). This one separates the plugin's effect from simply asking for good Thai.

**0.2.2 clearly beats the one-sentence hint on short tasks** (30 tasks, polite particle set to ครับ)

| Judge | Wins | Losses | Ties | 0.2.1 (per run) |
|---|---|---|---|---|
| Fable | **26** | 0 | 4 | 16–5 |
| Opus | **25** | 2 | 3 | 12–11 |
| Haiku | **18** | 3 | 9 | 13–5 |
| Majority of 3 judges | **25** | 0 | 5 | 13–5 |

After widening the scope in 0.3.0, this set re-ran without regression: Opus 23–2, Haiku 17–4, glossary match 95%, lint 0.56.

**0.3.0 also wins outside tech, by a smaller margin** ([details](bench/results/general-2026-10-24/README.md))

| Judge | Wins | Losses | Ties |
|---|---|---|---|
| Opus | **10** | 2 | 4 |
| Fable | **10** | 4 | 2 |
| Haiku | **9** | 3 | 4 |
| Majority | **10** | 1 | 5 |

- **By script:** lint 0.24 vs 0.87; answers ending in a note or unasked offer: 2/16 vs 10/16.
- **Clear wins:** office, academic and personal (a LINE message to mum about a merit-making ceremony, condolences).
- **Still close:** social posts, product listings and press releases.

**Nine judges from other vendors agree** ([details](bench/results/copilot-judge/README.md))

All judges above are Claude, and the plugin was tuned with Claude's feedback, so models from other vendors in GitHub Copilot judged the same answers with the same criteria: five from OpenAI (Astra, Luna, Sol, Terra, GPT-5.3-Codex), two from Google (Gemini 4 Argon, Gemini 3.8 Flash) and two from xAI (Grok 4.6, Grok 4.7).

**How it was done**

```mermaid
flowchart TD
    T["46 tasks<br/>30 tech · 16 outside tech"] --> A["Answers from both arms<br/>plugin · Claude + one-sentence instruction"]
    A --> B["Arm names hidden, A/B swapped<br/>two orders in different packets"]
    B --> C1["3 Claude judges<br/>Opus · Fable · Haiku"]
    B --> C2["9 non-Claude judges in GitHub Copilot<br/>OpenAI 5 · Google 2 · xAI 2"]
    C2 --> I{"Orders independent?"}
    I -- "copied" --> RJ["Re-judge with Copilot CLI<br/>one session per packet"]
    RJ --> I
    I -- "independent" --> M["Combine<br/>majority · sign test · kappa"]
    C1 --> M
    M --> H["Write 12 held-out tasks<br/>before each round, never used to tune"]
    H --> F["Read the reasons for losses<br/>fix the skill in v5 and v6"]
    F --> V["Measure again: original + held-out<br/>3 Claude + 9 non-Claude judges"]
    V --> R["24 held-out tasks<br/>Claude judges 15–3 · non-Claude 17–1"]
```

1. The same answers Claude judged (plugin vs the one-sentence instruction) went to models from other vendors in GitHub Copilot, with the same criteria and prompt, blind: no arm names in the files, and the files sit outside the repo so an agent cannot open the raw answers or the key (`tools/bench_copilot.py export`).
2. Every task is judged twice with A/B swapped, and the two orders sit in different packets; a win counts only when both orders agree.
3. The two orders are checked for independence (the second reason must not be the first with A and B swapped). In the first round 6 of the 9 copied, because they judged several packets in one chat, so they re-judged through Copilot CLI with one session per packet (`cli`); all are independent now.
4. Results are combined as a strict majority (more than half of the judges), with a sign test, Cohen's kappa and the rate of picking the shorter answer (`import`, `report`).
5. The reasons behind the losses drove two rounds of fixes, then all 9 judged held-out tasks written before the fixes (next section).

**Scores per judge** (wins–losses–ties; a win needs both orders to agree)

| Vendor | Judge | 0.3.0 outside tech (16) | 0.3.0 tech (30) | v6 held-out set 1 (12) | v6 held-out set 2 (12) | Orders agree 0.3.0 / v6 |
|---|---|---|---|---|---|---|
| OpenAI | Astra | 14–2–0 | 22–4–4 | 8–3–1 | 10–0–2 | 91% / 88% |
| OpenAI | Luna | 11–1–4 | 19–3–8 | 5–2–5 | 8–1–3 | 74% / 67% |
| OpenAI | Sol | 11–2–3 | 24–2–4 | 9–1–2 | 10–0–2 | 85% / 83% |
| OpenAI | Terra | 7–3–6 | 16–1–13 | 7–1–4 | 10–0–2 | 59% / 75% |
| OpenAI | GPT-5.3-Codex | 10–6–0 | 16–9–5 | 8–3–1 | 11–0–1 | 89% / 92% |
| Google | Gemini 4 Argon | 15–0–1 | 30–0–0 | 7–4–1 | 8–0–4 | 98% / 79% |
| Google | Gemini 3.8 Flash | 3–7–6 | 8–7–15 | 5–7–0 | 7–3–2 | 54% / 92% |
| xAI | Grok 4.6 | 15–0–1 | 23–2–5 | 10–1–1 | 10–0–2 | 87% / 88% |
| xAI | Grok 4.7 | 10–1–5 | 18–2–10 | 8–1–3 | 10–0–2 | 67% / 79% |
| | **Majority of the 9** | **13–1–2** | **23–1–6** | **7–1–4** | **10–0–2** | |
| Anthropic | Opus 5.5 | 10–2–4 | 23–2–5 | 9–1–2 | 8–2–2 | 80% / 89% |
| Anthropic | Fable 5.1 | 10–4–2 | – | 8–3–1 | 7–2–3 | 88% / 80% |
| Anthropic | Haiku 5.5 | 9–3–4 | 17–4–9 | 5–1–6 | 7–1–4 | 72% / 63% |
| | **Claude majority** | **10–1–5** | Opus **23–2** | **8–1–3** | **7–2–3** | |

Copilot CLI model ids: `gpt-6-astra`, `gpt-6-luna`, `gpt-6-sol`, `gpt-5.6-terra`, `gpt-5.3-codex`, `gemini-4-argon`, `gemini-3.8-flash`, `grok-4.6`, `grok-4.7` · v6 per-judge details: [report](bench/results/copilot-judge/v6/README.md)

- **0.3.0: 8 of 9 favour the plugin.** The exception, Gemini 3.8 Flash (3–7, 6 ties outside tech; 8–7, 15 ties on tech), agreed with itself across the two orders only 54% of the time, so it judged by position more than content.
- **0.3.0 tasks the majority gave to the baseline:** a literature-review translation (academic terms and register) and a PR description (a Claude Code signature leaked in). No majority on a sales report, a page post, a maintenance announcement and a LINE invite to a team dinner.
- **The plugin's answer is shorter in 45 of 46 tasks** (median 65% of the other), and almost every judge, Claude included, picked the shorter answer 60–98% of the time (Gemini 3.8 Flash is the exception). Part of the win is concise, note-free answers, which the criteria reward but which can't be separated from natural Thai.
- **Gemini 3.8 Flash agreed with itself 92% of the time in v6**, but is still the only judge that gave held-out set 1 more losses than wins (5–7).

**Fixing what the other vendors' judges flagged, then testing on unseen tasks** ([details](bench/results/rounds-v4-v6.md))

Two rounds of fixes after 0.3.0. The first followed the reasons the non-Claude judges gave for the losses (register in reports to executives, academic terms, poll options, naming the terms a user asks to have explained, user-facing release notes, tool signatures). The second targeted the line before a draft that explained the particle, the settings or placeholders. Before each round, 12 held-out tasks were written and never used for tuning; the first set was read while analysing round one, so a second set replaced it before round two.

| Task set | 3 Claude judges (Opus, Fable, Haiku) | 9 non-Claude judges |
|---|---|---|
| 16 outside tech | **12**–1, 3 ties (0.3.0: 10–1) | not judged this round |
| 30 tech | **22**–2, 6 ties | not judged this round |
| Held-out set 1 (12) | **8**–1, 3 ties | **7**–1, 4 ties |
| Held-out set 2 (12, answers never read while fixing) | **7**–2, 3 ties | **10**–0, 2 ties |

Majority, wins–losses; a win counts only when both orders agree ([non-Claude results](bench/results/copilot-judge/v6/README.md)).

- **Unseen tasks are won too:** on the 24 held-out tasks Claude judges give 15–3 (p = 0.008) and the non-Claude judges 17–1 (p < 0.001), close to the original tasks, so the plugin is not only good at the tasks it was tuned on. On held-out set 2, 8 of the 9 non-Claude judges gave the plugin no loss at all (Gemini 3.8 Flash: 7–3).
- **Held-out tasks not yet won:** meeting minutes for executives (a loss: notes added beyond the minutes) and a client email about a tentative delivery date (no majority: it pressed the client to reply).
- **Claude judges see no significant change from 0.3.0:** task by task with the same judges, 8 better and 10 worse (p = 0.82). Each round draws new plugin answers while the baseline answers stay fixed, so single tasks flip on their own.
- **What a script measures exactly:** answers with a lead line before the draft fell from 27 to 12 of 46, but trailing notes rose from 5 to 10; some notes moved from the top to the bottom, which still needs work.
- **Claude Code signature:** the attribution setting beat the skill's rule in 3 PR descriptions, so the final-reply gate now catches that line.

0.2.1 lost on register and terms. Fable traced the causes in the raw answers ([decisions](docs/review/fable-decisions-2026-10-23.md)):
- the hook's formal renderings leaked into team documents;
- the model copied reference examples verbatim;
- particle notes were trailing the drafts.

0.2.2 fixes the 25 items on that list.

**Long text: no drift from start to end, but no clear edge either** ([details](bench/results/long-2026-10-23/README.md))

| | thai-native | one-sentence hint |
|---|---|---|
| Lint per 1,000 chars, first → last third | 0.36 → 0.13 | 0.96 → 1.14 |
| AI-isms, first → last third | 0.36 → 0.12 | 0.63 → 1.22 |
| Answers with more AI-isms at the end than the start | 1/14 | 9/16 |

- **Judged:** Opus scored the long tasks 7–5–6 over two runs.
- **Where it lost:** terms. One term was written two ways in one document, and the hook suggested renderings for ambiguous words (*client timeout* became "customer side").
- **After the fix:** the three affected tasks re-ran 4–1–1, up from 2–2–2. That's a small sample.

**Measured by script**

| | Plain Claude | + one-sentence hint | thai-native 0.2.2 |
|---|---|---|---|
| Task terms written as the glossary says | 87% | 87–88% | **92%** |
| Lint errors+warnings per 1,000 Thai chars (single-shot) | 1.56 | 1.15–1.52 | **0.70** (0.49 without correct date warnings) |
| Lint errors+warnings per 1,000 Thai chars (multi-turn sessions) | 1.58 | 1.30 | **0.81** |
| Answers ending in a note or an unasked offer | – | 16/30 | **6/30** |

**Cost and time**

| | Plain Claude | + one-sentence hint | thai-native |
|---|---|---|---|
| Per short task | $0.057 | $0.054–0.083 | $0.098 |
| Per task outside tech | – | $0.055 | $0.111 |
| Per long task | – | $0.088 | $0.172 |
| Per 4–6 turn session | $0.133 | $0.115 | $0.159 (+20%) |
| Wall-clock per session | 44 s | 45 s | 47 s (+7%) |

**Read with care:**
- **The judges are not fully independent.** Fable chose the fixes and Opus made them. Haiku and the non-Claude judges did neither and agree on direction, but any two judges agree only weakly (most kappas below 0.4).
- **0.2.2 was measured in one run.** The gap is larger than the run-to-run swings seen before.
- **Some earlier numbers were off.**
  - The 0.2.0 numbers first published as "judged by Opus" were judged by Sonnet 5.5.
  - Earlier lint numbers skipped drafts inside code blocks.
- **Earlier bench runs were not tool-isolated.** A few answers read a project status document. The ones that affect 0.2.2 were regenerated.

All answers, judge reasons and blind rating sheets are in [`bench/`](bench/) ([0.2.2 vs Fable's criteria](bench/results/v3-verification-2026-10-23.md)). 3–5 Thai developers rating blind will settle more than any model can.

## Design and research

Each rule has a source: ten research notes in [`docs/research/`](docs/research/) label every finding as backed by research or official sources, as common practice, or as the researcher's judgement, and the result is measured with blind A/B runs.

- **Write from meaning, not word by word:** translation theory (Skopos, Interpretive Theory) and research on translationese in LLMs.
- **Register, particles, apologies and refusals:** Thai textbooks, the government correspondence regulation, and Thai pragmatics research.
- **Grammar, connectors, spelling:** Royal Institute rules and Thai linguistics research.
- **Per-term vocabulary:** Royal Institute transliteration rules and the terms Thai dev teams actually use.
- **Index and knowledge cards:** BM25 over Thai character 3-grams (no word segmentation) with reciprocal rank fusion.
- **Lint and gates:** lessons from LanguageTool and Vale, and research on LLM self-refinement.
- **Evaluation:** research on LLM-as-judge bias, Error Span Annotation, and statistics for evals.

[`docs/TECHNIQUES.md`](docs/TECHNIQUES.md) (Thai) maps each technique to its research, the code that implements it, how strong the evidence is, what was tried and dropped, and the key sources. [`docs/DESIGN.md`](docs/DESIGN.md) (Thai) explains the architecture. Measured on Claude: the same content costs about 2.1× more tokens in Thai than in English, so procedural instructions in the skill are English while voice, examples and checklists are Thai. The first Thai task in a session loads about 3,700 tokens by the Thai ratio measured on Claude (SKILL.md, settings, core terms; `claude plugin details` estimates ~5,600); a genre file adds about 1,000–2,100; the term note on a Thai message is ~140 tokens at the median and at most ~300 for a long message (40 terms max). Most of the extra cost in the bench comes from one or two extra tool round trips, which a long session pays only once.

## Privacy

Nothing leaves your machine. Scripts use only the Python standard library and read only the plugin's files, your config files and the files you ask them to check. `thai-learn` is off by default; when on, draft copies stay in the plugin's data folder on your machine for 30 days and draft/edited pairs for 60 days (`learn forget` deletes them). The Stop hook reads the tail of the session transcript (up to 400 KB) on your machine to find the last reply and your last message; nothing is stored or sent. This is not a tool for evading AI detectors.

## Contributing

Found stiff or translated Thai? Open a "เจอสำนวนแปลก / ภาษาแปล" (unnatural Thai) issue. To add or change a term, open a "เสนอคำศัพท์" (new term) issue or send a PR to `glossary.csv`. Details in [CONTRIBUTING.md](CONTRIBUTING.md) (Thai).

## Credits

[chakrit/kien-thai](https://github.com/chakrit/kien-thai) (the deepest work on natural Thai prose; pairs well with this plugin for long-form writing), [blader/humanizer](https://github.com/blader/humanizer), [Boom-Vitt/claude-thai-skills](https://github.com/Boom-Vitt/claude-thai-skills), the Royal Institute of Thailand, PyThaiNLP, and the researchers cited in `docs/research/`.

## For maintainers

Before publishing, replace the GitHub user and owner-name placeholders across the repo and rebuild the exports (then delete this section):

```bash
python3 tools/set_owner.py <github-user> "<Your Name>"
python3 tools/build_exports.py
```

Release zips are built when you push a tag that matches the version in `.claude-plugin/plugin.json` (e.g. `v0.3.0`).

## License

[MIT](LICENSE)
