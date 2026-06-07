# Cantonese Jyutping Generator — configuration

These values are managed automatically by the add-on; you normally don't need to
edit them by hand. They remember your last choices in the **Generate Jyutping**
dialog.

- **`mappings`**: list of `{ "source": <field>, "dest": <field> }` pairs. The
  `source` field holds Cantonese; the generated Jyutping is written to `dest`.
- **`overwrite_mode`**:
  - `"empty"` — only fill destination fields that are currently empty.
  - `"overwrite"` — always replace the destination field's contents.
