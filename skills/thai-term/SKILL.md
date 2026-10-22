---
name: thai-term
description: Look up how thai-native writes a tech term (keep English, transliterate, Thai, or Thai with English in brackets), or add your own terms and overrides for yourself or your team's .thai-native/glossary.csv.
disable-model-invocation: true
argument-hint: "<term…> | add <term> <keep_en|translit|th_en|translate> [thai] [--project]"
allowed-tools: Bash(python3:*) Read Write Edit
---

# thai-term

Arguments: $ARGUMENTS
Script: `python3 "${CLAUDE_SKILL_DIR}/../thai-writing/scripts/thai_native.py" --project-dir "${CLAUDE_PROJECT_DIR}"`

**Look up** (default): run `… terms "<terms>"` and show, in Thai, how each term is written in each register, plus what to avoid. If a term is not in the glossary, say so and suggest a policy using `../thai-writing/references/vocabulary.md`.

**Add or override** (`add …`):
- Personal (default): `… config set term "<term> <policy> [thai]"`.
- Team (`--project`): add a row to `.thai-native/glossary.csv` in the project. Create it with the header line of `../thai-writing/assets/glossary.csv` if missing. Fill `term`, `domain`, `policy`, and `th` or `translit` as the policy needs; blank fields inherit from the main glossary.
- Then run `… terms "<term>"` to confirm and `… check-data` if you edited the main glossary.
- Transliterate with Royal Institute spelling (`../thai-writing/references/mechanics.md`).
- If the term is generally useful, suggest opening a "เสนอคำศัพท์" issue on the thai-native repo.
