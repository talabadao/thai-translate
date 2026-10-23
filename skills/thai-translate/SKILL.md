---
name: thai-translate
description: Translate English (or another language) into natural Thai for a specific reader. Plans the meaning first, follows the team's tech-term policy, then checks accuracy against the source. Pass a file path or text, optionally with who will read it.
disable-model-invocation: true
argument-hint: "[file | text] [for: reader / genre / register]"
allowed-tools: Bash(python3:*) Read Write Edit
---

# thai-translate

Source: $ARGUMENTS

Script: `python3 "${CLAUDE_SKILL_DIR}/../thai-writing/scripts/thai_native.py"`

1. Load the `thai-writing` skill if it is not loaded yet, then run `… prep --file <source>` (or pass the text) before drafting. It prints `translate.core` (steps and meaning traps from `../thai-writing/references/translation.md`), the policy of every tech term in the source, and a card for each English construction in it that tends to come out as translationese (`, which`, passives, `make sure`…). Read the full `translation.md` when the source has constructions without a card or you are unsure.
2. Purpose first: who reads the Thai version, through which channel, and what they should do after reading. Infer from the arguments and the text type (UI strings, release notes, README, email, contract). That decides register, pronouns, particles and how much English stays.
3. Terms: use the policies `prep` printed (`… terms "<text>"` for anything else). Code, commands, product names, UI paths that stay English in the app, and placeholders like `{name}` stay untouched.
4. Translate by meaning units, not sentence by sentence: plan who does what and why, turn English noun phrases back into Thai verbs, then write the Thai.
5. Check: `… lint --genre <genre> --file <draft>` and `… check-source --source <source> --target <draft>` (numbers, code, links, placeholders, negation, must/should/might, terms; pasted source: save it to a temp file first). Fix the real issues; `info` is a judgment call.
6. Over ~150 words or for external readers, one refinement pass: `… compare --snapshot <draft>`, revise only the flagged spans (at most 2 per paragraph, source side by side, add or drop nothing), then `… compare --revised <draft> --source <source> --merged <draft>`. That restores every paragraph marked `revert`; recheck `review` ones against the source. Do not loop.
7. Output: for a file, write `<name>.th.<ext>` next to the source unless told otherwise. For text, return the translation. Add a note only for real decisions (an ambiguous source sentence, a term kept in English on purpose).
