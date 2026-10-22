# Thai Native Plugin — build progress

Started: 2026-10-23 02:00 (Asia/Bangkok). User asleep; work runs unattended.
Workspace: /home/claude/thai-native → delivered to user's folder "Thai Native Plugin".

## Phases
- [x] 0. Plan + fallback scheduled messages (+5.5h, +11h)
- [ ] 1. Deep research (7 subagents → docs/research/01..07)
- [ ] 2. Synthesis → DESIGN.md
- [ ] 3. Core skill + references
- [ ] 4. Glossary, presets, lint rules, scripts + tests
- [ ] 5. Task skills, exports, README, CI
- [ ] 6. Blind A/B eval
- [ ] 7. Independent review + fixes
- [ ] 8. Deliver to user's folder + final summary

## Notes
- Research agents launched (7) → docs/research/01..07. Baseline eval responses agent launched → scratchpad/evalrun/baseline.json
- Built early: scripts/thai_native.py (context/terms/lint/config/hook/check-data), tests/, tools/check_skills.py, CI workflow, issue templates, evals/tasks.json (18 tasks)
- Decision: single model-invoked core skill `thai-writing` (all scripts+data inside it for portability); user-invoked thai-polish / thai-translate / thai-config / thai-term
- Lint rule IDs to finalize with category prefixes (TR/AI/CN/RG/TM/SP/MC); update tests accordingly
- Placeholders to tell user: YOUR_GITHUB_USER, YOUR_NAME (LICENSE)
- R7 (platform spec) DONE. Applied: data→assets/, project config .thai-native/config.json + glossary overlays (user+project), --project-dir, context never fails/never stderr. A/B tasks moved to bench/tasks.json (evals/ reserved for `claude plugin eval` cases).
- Baseline responses DONE: scratchpad/evalrun/baseline.json (Opus subagent; Thai already decent — expect modest gains; main gaps: calques like ตรวจสอบให้แน่ใจ, heavy markdown, meta lead-ins, คุณ/ได้รับการ in UX copy)
- R2, R3, R4, R6, R7 DONE. R1 (grammar) and R5 (tech vocab) still running.
- Content agents running: translation+ai-isms refs; context-register+chat+email+official; jira+code-review+slides+docs+ux; lint rules (patterns.json + builtins + tests + docs/lint-calibration.md)
- Done by me: SKILL.md core (~2.5k tok), 4 user-invoked skills, presets.json, plugin.json (userConfig), marketplace.json, hooks.json, icon.png, slang.csv (from R6), tools/package_skills.py, tools/bench.py, release workflow, docs/DESIGN.md, docs/CONTENT_GUIDE.md
- Bench smoke test OK: default -p model = claude-sonnet-5-5; skill auto-triggers ('thai-native:thai-writing').
- Backup tarball synced to user's folder: "Thai Native Plugin/thai-native-backup.tar.gz" (overwrite on each sync)
- TODO after agents: vocab agent (glossary.csv final + vocabulary.md) after R5; grammar-cohesion.md + mechanics.md after R1; exports (tools/build_exports.py + sources); README.md/README.en.md/CONTRIBUTING/CHANGELOG; evals/ cases for claude plugin eval; bench run+judge+report; independent reviews; deliver.
- R1 DONE → grammar/mechanics content agent launched; lint agent informed. Only R5 (tech vocab) research still running.
- Written: evals/ (9 cases for claude plugin eval), tools/build_exports.py + tools/export_src/{rules.md,chatgpt-1500.txt}, README.md draft, CONTRIBUTING.md, CHANGELOG.md
- TODO README: replace before/after with a VERBATIM bench example (current one trimmed the plugin output — don't ship trimmed); fill BENCH section; write README.en.md; bench/README.md (human rating protocol)
- ALL research + content DONE (03:5x). 69 lint rules, 375 glossary terms (50 core), 344 slang, 14 references. 47 tests OK, check-data OK, plugin validate OK. Commit d189a6f.
- Bench run #1 started (bench/results/2026-10-23, jobs 6) — will RE-RUN plugin arm after review fixes (delete plugin entries in outputs.json), then judge + report.
- Reviewers running: Thai-language (edits references/SKILL.md), technical (scripts/CI/spec). After: docs/README reviewer, then deliver.
- BENCH R1 (archived bench/results/2026-10-23-r1): judge(opus) plugin 11 / base 2 / tie 5; natural 14-0; register 6-6; skill fired 18/18; tokens 121k vs 44k per single-shot task (extra API round trips: Skill call + genre Read), cost $1.68 vs $0.99.
- R2 fixes planned (after reviewers finish): particle auto → ask once via AskUserQuestion + save config, else neutral-polite; never "ครับ/ค่ะ" slash (checklist); no-invention clarified (examples/general knowledge OK, don't leave too many blanks); พ.ศ.=ค.ศ.+543; non-tech readers → explain/translate jargon; client delay → short apology; inline genre briefs in SKILL.md + read genre file only for docs/decks/tickets/external emails (cut round trips). Then rerun plugin arm only + judge + report.
- `claude` CLI v2.1.308 is available + authenticated in container → can run `claude plugin validate --strict`, real with/without runs (`claude -p --plugin-dir`?), `claude plugin eval`.
