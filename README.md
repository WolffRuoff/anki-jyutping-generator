# Cantonese Jyutping Generator

An [Anki](https://apps.ankiweb.net/) add-on that turns Cantonese text in your
notes into [Jyutping](https://en.wikipedia.org/wiki/Jyutping) romanization,
powered by [pycantonese](https://pycantonese.org/)'s
[`characters_to_jyutping`](https://docs.pycantonese.org/stable/generated/pycantonese.characters_to_jyutping.html).

## What it does

Select a batch of notes in the **Browse** window, then map one or more fields
that contain Cantonese to the fields that should receive their Jyutping. The
add-on processes every selected note in a single, **undoable** operation.

- **香港人講廣東話。** → `hoeng1 gong2 jan4 gong2 gwong2 dung1 waa2 。`
- Multiple field mappings at once (e.g. `Front → FrontReading`, `Example → ExampleReading`).
- Characters with no Jyutping (punctuation, English, rare characters) are kept
  unchanged in place.
- Choose whether to **only fill empty** destination fields or **overwrite** them.

## Usage

1. Open **Browse**, select the notes you want to process.
2. **Notes → Generate Jyutping…**
3. Add one or more **Cantonese → Jyutping** field mappings.
4. Pick the overwrite behavior, then click **Generate**.
5. Use **Edit → Undo** if you want to revert.

## Requirements

- Anki **23.10+** (uses `gui_hooks.browser_menus_did_init` and `CollectionOp`).
  Developed and tested against Anki **25.09** (Python 3.13).
- Bundles **pycantonese 3.4.0** (pure Python) and its dependencies — no compiled
  extensions, works on macOS, Windows, and Linux. (pycantonese 4.0+ switched to
  a compiled Rust dependency, which is why this pins 3.4.0.)

## Building from source

Dependencies are **not** committed to the repository; they are reproduced from
`requirements.txt`. You need either [`uv`](https://docs.astral.sh/uv/) or a
Python 3.9+ with `pip`.

```bash
# Vendor dependencies into vendor/ and build dist/jyutping_generator.ankiaddon
./build.sh

# Or run the steps individually:
./build.sh vendor     # populate vendor/ only
./build.sh package     # build the .ankiaddon (requires vendor/)
```

`build.sh` also patches the vendored `wordseg` package, whose 0.0.2 release reads
its version via `pkg_resources` (removed from the Python runtime Anki ships).

## Installing

**From the built package:** double-click `dist/jyutping_generator.ankiaddon`, or
in Anki use **Tools → Add-ons → Install from file…**.

**For local development:** populate `vendor/` (`./build.sh vendor`), then copy or
symlink this folder into your Anki add-ons directory and restart Anki:

```bash
# macOS
ln -s "$PWD" "$HOME/Library/Application Support/Anki2/addons21/jyutping_generator"
```

The add-ons directory is `Anki2/addons21/` under your Anki data folder
(macOS: `~/Library/Application Support/Anki2`,
Windows: `%APPDATA%\Anki2`,
Linux: `~/.local/share/Anki2`).

> The `vendor/` folder must be present for the add-on to import pycantonese. If
> you symlink the source folder, run `./build.sh vendor` first.

## Releasing

`./build.sh` produces `dist/jyutping_generator.ankiaddon`, which can be shared
directly or uploaded to AnkiWeb.

## License

See [LICENSE](LICENSE) if present; otherwise all rights reserved by the author.
