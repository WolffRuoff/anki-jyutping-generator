"""Cantonese -> Jyutping conversion, backed by pycantonese.

The bundled pycantonese (3.4.0) returns each *word*'s Jyutping with its
syllables concatenated, e.g. ``[('香港人', 'hoeng1gong2jan4'), ('。', None)]``.
We re-insert a space after every tone digit so the output is canonical,
syllable-separated Jyutping (``hoeng1 gong2 jan4``). Segments with no Jyutping
(``None`` -- punctuation, English, rare characters) keep their original text.
"""

import re

# A Jyutping syllable ends in a tone digit (1-6). Split on the boundary between
# a tone digit and the next syllable's leading letter.
_SYLLABLE_BOUNDARY = re.compile(r"(?<=[1-6])(?=[a-z])", re.IGNORECASE)


def _space_syllables(jyutping: str) -> str:
    """Insert spaces between concatenated Jyutping syllables."""
    return _SYLLABLE_BOUNDARY.sub(" ", jyutping)


def to_jyutping(text: str) -> str:
    """Return space-separated Jyutping for ``text``.

    Recognized words become spaced Jyutping syllables; unrecognized segments
    (``None`` from pycantonese) keep their original characters verbatim.
    """
    # Imported lazily so sys.path (vendor/) is set up by __init__ first.
    import pycantonese

    parts = []
    for word, jp in pycantonese.characters_to_jyutping(text):
        parts.append(_space_syllables(jp) if jp else word)
    return " ".join(p for p in parts if p)
