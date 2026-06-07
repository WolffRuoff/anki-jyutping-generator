"""Cantonese Jyutping Generator -- Anki add-on entry point.

Adds a Browser action that converts Cantonese text in selected notes into
Jyutping (via pycantonese) and writes it into a chosen field.
"""

import os
import sys

# Make the vendored, pure-Python pycantonese (and its deps) importable.
_VENDOR = os.path.join(os.path.dirname(__file__), "vendor")
if _VENDOR not in sys.path:
    sys.path.insert(0, _VENDOR)

from anki.utils import strip_html  # noqa: E402
from aqt import gui_hooks, mw  # noqa: E402
from aqt.operations import CollectionOp  # noqa: E402
from aqt.qt import QAction  # noqa: E402
from aqt.utils import showInfo, showWarning, tooltip  # noqa: E402

from .dialog import MODE_EMPTY_ONLY, JyutpingDialog  # noqa: E402
from .jyutping import to_jyutping  # noqa: E402

_DEFAULT_CONFIG = {"mappings": [], "overwrite_mode": MODE_EMPTY_ONLY}


def _get_config():
    config = mw.addonManager.getConfig(__name__) or {}
    merged = dict(_DEFAULT_CONFIG)
    merged.update(config)
    return merged


def _save_config(mappings, overwrite_mode):
    mw.addonManager.writeConfig(
        __name__,
        {
            "mappings": [{"source": s, "dest": d} for s, d in mappings],
            "overwrite_mode": overwrite_mode,
        },
    )


def _run(browser):
    note_ids = browser.selectedNotes()
    if not note_ids:
        showInfo("Please select one or more notes first.")
        return

    notes = [mw.col.get_note(nid) for nid in note_ids]
    fields = sorted({name for note in notes for name in note.keys()})

    dialog = JyutpingDialog(browser, fields, len(notes), _get_config())
    if not dialog.exec():
        return

    mappings = dialog.mappings
    mode = dialog.overwrite_mode
    if not mappings:
        showWarning("No field mappings were specified, so nothing was changed.")
        return
    _save_config(mappings, mode)

    counts = {"updated": 0, "skipped": 0}

    def op(col):
        changed = []
        for note in notes:
            touched = False
            for source, dest in mappings:
                if source not in note or dest not in note:
                    continue
                if mode == MODE_EMPTY_ONLY and note[dest].strip():
                    continue
                text = strip_html(note[source]).strip()
                if not text:
                    continue
                note[dest] = to_jyutping(text)
                touched = True
            if touched:
                changed.append(note)
        counts["updated"] = len(changed)
        counts["skipped"] = len(notes) - len(changed)
        return col.update_notes(changed)

    def on_success(_):
        tooltip(
            f"Jyutping generated: {counts['updated']} note(s) updated, "
            f"{counts['skipped']} unchanged.",
            parent=browser,
        )

    CollectionOp(parent=browser, op=op).success(on_success).run_in_background()


def _on_browser_menus(browser):
    action = QAction("Generate Jyutping…", browser)
    action.triggered.connect(lambda: _run(browser))
    browser.form.menu_Notes.addAction(action)


gui_hooks.browser_menus_did_init.append(_on_browser_menus)
