"""Dialog for mapping Cantonese source fields to Jyutping destination fields."""

from aqt.qt import (
    QButtonGroup,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
    Qt,
)

# Overwrite modes (also persisted in config.json).
MODE_EMPTY_ONLY = "empty"
MODE_OVERWRITE = "overwrite"


class _MappingRow:
    """A single source -> destination field mapping row."""

    def __init__(self, fields, on_remove, source="", dest=""):
        self.widget = QWidget()
        layout = QHBoxLayout(self.widget)
        layout.setContentsMargins(0, 0, 0, 0)

        self.source = QComboBox()
        self.source.addItems(fields)
        self.dest = QComboBox()
        self.dest.addItems(fields)
        if source in fields:
            self.source.setCurrentText(source)
        if dest in fields:
            self.dest.setCurrentText(dest)

        self.remove_button = QPushButton("Remove")
        self.remove_button.clicked.connect(lambda: on_remove(self))

        layout.addWidget(QLabel("Cantonese:"))
        layout.addWidget(self.source, 1)
        layout.addWidget(QLabel("→ Jyutping:"))
        layout.addWidget(self.dest, 1)
        layout.addWidget(self.remove_button)

    def values(self):
        return self.source.currentText(), self.dest.currentText()


class JyutpingDialog(QDialog):
    """Lets the user pick source->destination field pairs and an overwrite mode.

    On ``accept()``, ``self.mappings`` holds a list of (source, dest) tuples and
    ``self.overwrite_mode`` holds one of the ``MODE_*`` constants.
    """

    def __init__(self, parent, fields, note_count, config):
        super().__init__(parent)
        self.setWindowTitle("Generate Jyutping")
        self.fields = fields
        self.mappings = []
        self.overwrite_mode = MODE_EMPTY_ONLY
        self._rows = []

        layout = QVBoxLayout(self)
        layout.addWidget(
            QLabel(
                f"Generate Jyutping for {note_count} selected "
                f"note{'s' if note_count != 1 else ''}.\n"
                "Map each field that contains Cantonese to the field that should "
                "receive its Jyutping."
            )
        )

        # Container for the dynamic mapping rows.
        self._rows_container = QWidget()
        self._rows_layout = QVBoxLayout(self._rows_container)
        self._rows_layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._rows_container)

        add_button = QPushButton("Add mapping")
        add_button.clicked.connect(lambda: self._add_row())
        layout.addWidget(add_button)

        # Overwrite mode radios.
        layout.addWidget(QLabel("When the destination field already has text:"))
        self._mode_group = QButtonGroup(self)
        self._empty_radio = QRadioButton("Only fill empty destination fields")
        self._overwrite_radio = QRadioButton("Overwrite destination fields")
        self._mode_group.addButton(self._empty_radio)
        self._mode_group.addButton(self._overwrite_radio)
        layout.addWidget(self._empty_radio)
        layout.addWidget(self._overwrite_radio)
        if config.get("overwrite_mode") == MODE_OVERWRITE:
            self._overwrite_radio.setChecked(True)
        else:
            self._empty_radio.setChecked(True)

        # Standard buttons.
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Generate")
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        # Restore saved mappings, or start with one default row.
        saved = config.get("mappings") or []
        saved = [m for m in saved if m.get("source") in fields and m.get("dest") in fields]
        if saved:
            for m in saved:
                self._add_row(m["source"], m["dest"])
        else:
            self._add_row()

    def _add_row(self, source="", dest=""):
        row = _MappingRow(self.fields, self._remove_row, source, dest)
        self._rows.append(row)
        self._rows_layout.addWidget(row.widget)

    def _remove_row(self, row):
        if len(self._rows) <= 1:
            return  # Always keep at least one row.
        self._rows.remove(row)
        row.widget.setParent(None)
        row.widget.deleteLater()

    def _on_accept(self):
        seen = set()
        mappings = []
        for row in self._rows:
            source, dest = row.values()
            if not source or not dest:
                continue
            key = (source, dest)
            if key in seen:
                continue
            seen.add(key)
            mappings.append((source, dest))
        self.mappings = mappings
        self.overwrite_mode = (
            MODE_OVERWRITE if self._overwrite_radio.isChecked() else MODE_EMPTY_ONLY
        )
        self.accept()
