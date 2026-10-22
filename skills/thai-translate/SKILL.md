---
name: thai-translate
description: Translate English (or another language) into natural Thai for a specific reader. Plans the meaning first, follows the team's tech-term policy, then checks accuracy against the source. Pass a file path or text, optionally with who will read it.
disable-model-invocation: true
argument-hint: "[file | text] [for: reader / genre / register]"
allowed-tools: Bash(python3:*) Read Write
---

# thai-translate

Source: $ARGUMENTS

Script: `python3 "${CLAUDE_SKILL_DIR}/../thai-writing/scripts/thai_native.py"`

1. Load the `thai-writing` skill if it is not loaded yet, then read `../thai-writing/references/translation.md`.
2. Purpose first: who reads the Thai version, through which channel, and what they should do after reading. Infer from the arguments and the text type (UI strings, release notes, README, email, contract). That decides register, pronouns, particles and how much English stays.
3. Terms: `… terms --file <source>` (or pass the text) to get the policy for every tech term in the source. Code, commands, product names, UI paths that stay English in the app, and placeholders like `{name}` stay untouched.
4. Translate by meaning units, not sentence by sentence: plan who does what and why, turn English noun phrases back into Thai verbs, then write the Thai.
5. Check: `… lint --genre <genre> --file <draft>`; fix real issues. For texts over ~150 words or for external readers, do one more pass comparing against the source: nothing added or dropped, numbers, negation, modality (must/should/may) and conditions intact.
6. Output: for a file, write `<name>.th.<ext>` next to the source unless told otherwise. For text, return the translation. Add a note only for real decisions (an ambiguous source sentence, a term kept in English on purpose).
