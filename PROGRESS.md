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
- `claude` CLI v2.1.308 is available + authenticated in container → can run `claude plugin validate --strict`, real with/without runs (`claude -p --plugin-dir`?), `claude plugin eval`.
