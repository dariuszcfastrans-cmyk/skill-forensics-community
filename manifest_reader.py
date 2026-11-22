"""Local, read-only view of a catalogued UTF-8 manifest."""
from hashlib import sha256
import os
import stat
from PyQt6.QtGui import QFontDatabase, QTextCursor
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit, QPushButton, QVBoxLayout, QWidget


def read_version(skill):
    # Do not block on a FIFO or follow a replacement symlink at the canonical file.
    fd = os.open(skill.path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, 'rb') as stream:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError('Not a regular file')
        data = stream.read()
    if sha256(data).hexdigest() != skill.digest:
        return None
    return data.decode('utf-8-sig')


class ManifestReader(QWidget):
    def __init__(self, translate):
        super().__init__()
        self.t = translate
        layout = QVBoxLayout(self)
        bar = QHBoxLayout()
        self.query = QLineEdit()
        self.next = QPushButton()
        self.feedback = QLabel()
        bar.addWidget(self.query, 1)
        bar.addWidget(self.next)
        layout.addLayout(bar)
        self.text = QPlainTextEdit()
        self.text.setReadOnly(True)
        self.text.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.text.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        layout.addWidget(self.text, 1)
        layout.addWidget(self.feedback)
        self.next.clicked.connect(self.find_next)
        self.query.returnPressed.connect(self.find_next)

    def language(self):
        self.query.setPlaceholderText(self.t('Znajdź w instrukcji…', 'Find in manifest…'))
        self.next.setText(self.t('Znajdź dalej', 'Find next'))

    def display(self, skill):
        self.feedback.clear()
        self.text.clear()
        if skill is None:
            return
        try:
            value = read_version(skill)
        except (OSError, UnicodeError):
            self.feedback.setText(self.t('Nie można odczytać pliku jako UTF-8.', 'Cannot read file as UTF-8.'))
            return
        if value is None:
            self.feedback.setText(self.t('Plik zmienił się od skanu. Odśwież katalog.',
                                         'File changed since scan. Refresh the catalog.'))
        else:
            self.text.setPlainText(value)

    def find_next(self):
        term = self.query.text()
        if not term:
            return
        if not self.text.find(term):
            self.text.moveCursor(QTextCursor.MoveOperation.Start)
            if not self.text.find(term):
                self.feedback.setText(self.t('Brak dopasowań.', 'No matches.'))
                return
        self.feedback.clear()
