# Projects — Client Brand Guidelines (translation context)

Per-client brand and content guidelines used as **context for English → Thai translation**
with the `thai-translate` skill (see `../skills/thai-translate/`).

Before translating an article for one of these clients, read that client's
`brand-guidelines.md` and feed the relevant parts (voice, tone calibration,
off-limit topics, official Thai names, required disclaimers) into the
translation and review steps. Official names and verified facts in these files
override the translator's own wording.

## Clients

| Client | Website | Folder | Source |
| --- | --- | --- | --- |
| Ad Lib Hotels | adlibhotels.co | [`ad-lib-hotels/`](ad-lib-hotels/) | Brand Guidelines v1.0 (June 2026) |
| The Sukosol Hotel, Bangkok | thesukosol.com | [`the-sukosol/`](the-sukosol/) | Brand & Content Guidelines, 2026 Edition (Nov 2026) |

## How to use with `thai-translate`

1. Open the client's `brand-guidelines.md`.
2. Note the **tone calibration by content type**, **language & style rules**, and
   **off-limit topics / required disclaimers** for that client.
3. For The Sukosol, use the **Official Names (English / Thai)** table as the
   authoritative term policy — these Thai names must be used exactly, and must
   not be re-translated.
4. Run the normal workflow: `prep` → translate by meaning → `lint` →
   `check-source` → (for long or external pieces) one `compare` refinement pass.

> Thai strings in these files were transcribed from the source documents. For
> The Sukosol, verify exact Thai spelling and spacing against the included
> source PDF before publishing.
