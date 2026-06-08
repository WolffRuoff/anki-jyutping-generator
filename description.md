<!--
AnkiWeb listing description for the "Upload" page.
Copy everything BELOW this comment into the AnkiWeb description field.
AnkiWeb supports a limited subset of Markdown (bold, links, lists, headings, code).
-->

**Cantonese Jyutping Generator** adds Jyutping romanization to your cards
automatically, using the excellent [pycantonese](https://pycantonese.org/)
library.

Select a batch of notes in the Browser, choose which field holds Cantonese and
which field should receive the Jyutping, and the add-on fills them all in one
**undoable** step.

香港人講廣東話。 → `hoeng1 gong2 jan4 gong2 gwong2 dung1 waa2 。`

### Features

- Run on any number of selected notes from **Browse → Notes → Generate Jyutping…**
- Map **multiple** Cantonese → Jyutping field pairs at once
- Choose to **only fill empty** destination fields or **overwrite** existing ones
- Characters with no Jyutping (punctuation, English, rare characters) are kept
  unchanged in place
- Works fully **offline** — no internet connection or API key required
- Single, **undoable** bulk operation (Edit → Undo)

### How to use

1. Open **Browse** and select the notes you want to process.
2. **Notes → Generate Jyutping…**
3. Add one or more **Cantonese → Jyutping** field mappings.
4. Pick the overwrite behavior, then click **Generate**.

### Notes

- Bundles pycantonese 3.4.0 (pure Python) — works on macOS, Windows, and Linux
  with no extra setup.
- Developed and tested against Anki 25.09.

Source code and issues:
https://github.com/WolffRuoff/anki-jyutping-generator
