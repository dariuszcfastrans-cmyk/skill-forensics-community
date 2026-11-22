#!/usr/bin/env -S python3 -B
"""DCI Skill Forensics v0.7 — desktop entry point."""
import argparse
import sys
from time import monotonic, strftime
from collections import Counter
from pathlib import Path
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt, QThread
from PyQt6.QtWidgets import (QApplication, QFileDialog, QFrame, QCheckBox, QComboBox, QHBoxLayout, QLabel,
    QLineEdit, QMainWindow, QPlainTextEdit, QPushButton, QSplitter, QTreeWidget,
    QTreeWidgetItem, QTabWidget, QVBoxLayout, QWidget)
from language import polish_note, SOURCE_LABELS
from catalog import duplicate_groups, scan
from manifest_reader import ManifestReader



class Scanner(QThread):
    def __init__(self, history, codex, folders):
        super().__init__()
        self.folders = tuple(folders)
        self.codex = codex
        self.history = history
        self.result = None
        self.error = None

    def run(self):
        try:
            self.result = scan(history=self.history, codex=self.codex, folders=self.folders)
        except Exception as err:
            self.error = str(err)


class Window(QMainWindow):
    def __init__(self, edition="dci", lang="pl"):
        super().__init__()
        self.community = edition == "community"
        self.lang = lang if self.community else "pl"
        self.folders = []
        self.requested_source = None
        self.report = None
        self.last_scan = None
        self.setStyleSheet(Path(__file__).with_name("studio.qss").read_text())
        self.setWindowTitle(('Community' if self.community else 'DCI') + ' · Skill Forensics 0.7')
        self.resize(1100, 680)
        body = QWidget()
        self.setCentralWidget(body)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(24, 20, 24, 16)
        title = QLabel('Skill Forensics')
        title.setObjectName('title')
        heading = QHBoxLayout()
        layout.addLayout(heading)
        heading.addWidget(title, 1)
        self.scan_time = QLabel()
        heading.addWidget(self.scan_time)
        metrics = QHBoxLayout()
        layout.addLayout(metrics)
        self.values = []
        self.captions = []
        for caption in ('Instrukcje', 'Ścieżki dostępu', 'Odczyty Claude', 'Odczyty Codexa'):
            if self.community and caption.startswith('Odczyty'):
                continue
            tile = QFrame()
            tile.setObjectName('metric')
            column = QVBoxLayout(tile)
            column.setContentsMargins(14, 9, 14, 10)
            value = QLabel('—')
            value.setObjectName('value')
            label = QLabel(caption)
            label.setObjectName('caption')
            column.addWidget(value)
            column.addWidget(label)
            self.captions.append(label)
            self.values.append(value)
            metrics.addWidget(tile, 1)
        bar = QHBoxLayout()
        layout.addLayout(bar)
        if not self.community:
            bar.addWidget(QLabel('Historie sesji'))
        tabs = QTabWidget()
        layout.addWidget(tabs, 1)
        catalog = QWidget()
        tabs.addTab(catalog, 'Katalog')
        catalog_layout = QVBoxLayout(catalog)
        filters = QHBoxLayout()
        catalog_layout.addLayout(filters)
        self.tabs = tabs
        if not self.community:
            from analysis_views import ResearchView
            from research import AssistantView
            self.ranking = ResearchView()
            self.duplicates = ResearchView(duplicates=True)
            tabs.addTab(self.ranking, 'Ranking odczytów')
            tabs.addTab(self.duplicates, 'Identyczne manifesty')
            self.assistant = AssistantView()
            tabs.addTab(self.assistant, 'Asystent badawczy')
        self.search = QLineEdit()
        self.search.setPlaceholderText('Szukaj nazwy, opisu lub ścieżki…')
        filters.addWidget(self.search, 1)
        self.source = QComboBox()
        self.source.addItem('Wszystkie źródła')
        filters.addWidget(self.source)
        self.copies = QCheckBox()
        filters.addWidget(self.copies)
        self.copies.toggled.connect(self.filter)
        self.folder_button = QPushButton()
        filters.addWidget(self.folder_button)
        self.folder_button.clicked.connect(self.choose_folder)
        self.history = QCheckBox('Claude')
        bar.addWidget(self.history)
        self.history.setHidden(self.community)
        self.codex = QCheckBox("Codex")
        bar.addWidget(self.codex)
        self.codex.setHidden(self.community)
        self.codex.toggled.connect(self.reload)
        if self.community:
            self.languages = QComboBox()
            self.languages.addItem('Polski', 'pl')
            self.languages.addItem('English', 'en')
            self.languages.setCurrentIndex(int(self.lang == 'en'))
            self.languages.currentIndexChanged.connect(self.change_language)
            bar.addWidget(self.languages)
        bar.addStretch()
        self.auto = QCheckBox('Odśwież po powrocie')
        self.auto.setToolTip('Po powrocie do aplikacji, gdy od zakończenia skanu minęła minuta.')
        bar.addWidget(self.auto)
        self.refresh = QPushButton('Odśwież')
        self.refresh.setObjectName("refresh")
        bar.addWidget(self.refresh)
        split = QSplitter(Qt.Orientation.Horizontal)
        catalog_layout.addWidget(split, 1)
        self.tree = QTreeWidget()
        self.tree.setRootIsDecorated(False)
        self.tree.setHeaderLabels(['Skill', 'Źródła'])
        self.tree.setAlternatingRowColors(True)
        self.tree.setColumnWidth(0, 260)
        split.addWidget(self.tree)
        self.detail = QPlainTextEdit()
        self.detail.setReadOnly(True)
        self.pages = QTabWidget()
        self.pages.addTab(self.detail, '')
        self.reader = ManifestReader(self.t)
        self.pages.addTab(self.reader, 'SKILL.md')
        self.pages.currentChanged.connect(self.show_reader)
        split.addWidget(self.pages)
        split.setSizes([550, 500])
        self.search.textChanged.connect(self.filter)
        self.source.currentIndexChanged.connect(self.filter)
        self.tree.currentItemChanged.connect(self.details)
        self.refresh.clicked.connect(self.reload)
        self.history.toggled.connect(self.reload)
        QApplication.instance().applicationStateChanged.connect(self.activation)
        self.apply_language()
        self.reload()

    def t(self, pl, en):
        return en if self.lang == 'en' else pl

    def change_language(self):
        self.lang = self.languages.currentData()
        self.apply_language()
        if self.report:
            self.update_sources()
            self.filter()

    def apply_language(self):
        self.folder_button.setText(self.t('Dodaj folder…', 'Add folder…'))
        self.copies.setText(self.t('Tylko kopie', 'Duplicates only'))
        self.copies.setToolTip(self.t('Identyczne bajty SKILL.md pod różnymi ścieżkami kanonicznymi.',
                                      'Identical SKILL.md bytes at distinct canonical paths.'))
        self.pages.setTabText(0, self.t('Szczegóły', 'Details'))
        self.reader.language()
        self.tabs.setTabText(0, self.t('Katalog', 'Catalog'))
        self.refresh.setText(self.t('Odśwież', 'Refresh'))
        self.auto.setText(self.t('Odśwież po powrocie', 'Refresh on return'))
        self.auto.setToolTip(self.t('Po powrocie do aplikacji, gdy od zakończenia skanu minęła minuta.',
                                    'Refresh on return if at least one minute has passed since the scan.'))
        self.search.setPlaceholderText(self.t('Szukaj nazwy, opisu lub ścieżki…', 'Search name, description or path…'))
        self.tree.setHeaderLabels(['Skill', self.t('Źródła', 'Sources')])
        self.captions[0].setText(self.t('Instrukcje', 'Manifests'))
        self.captions[1].setText(self.t('Ścieżki dostępu', 'Access paths'))
        self.source.setItemText(0, self.t('Wszystkie źródła', 'All sources'))
        if hasattr(self, 'worker') and not self.refresh.isEnabled():
            self.statusBar().showMessage(self.t('Odczyt źródeł lokalnych…', 'Scanning local sources…'))
        if hasattr(self, 'scan_clock'):
            self.scan_time.setText(self.t('Ostatni skan  ', 'Last scan  ') + self.scan_clock)

    def choose_folder(self):
        name = QFileDialog.getExistingDirectory(self, self.t('Wybierz folder skilli', 'Choose a skill folder'))
        if name:
            folder = Path(name)
            if folder not in self.folders:
                self.folders.append(folder)
            self.requested_source = name
            self.reload()

    def show_reader(self):
        if self.pages.currentIndex() == 1:
            item = self.tree.currentItem()
            skill = self.report.skills.get(Path(item.data(0, Qt.ItemDataRole.UserRole))) if item and self.report else None
            self.reader.display(skill)

    def source_label(self, key):
        return self.t(key, SOURCE_LABELS.get(key, key))

    def activation(self, state):
        if (state == Qt.ApplicationState.ApplicationActive and self.auto.isChecked()
                and self.last_scan is not None and monotonic() - self.last_scan >= 60
                and self.refresh.isEnabled()):
            self.reload()

    def reload(self):
        self.folder_button.setEnabled(False)
        self.refresh.setEnabled(False)
        self.codex.setEnabled(False)
        self.history.setEnabled(False)
        self.statusBar().showMessage(self.t('Odczyt źródeł lokalnych…', 'Scanning local sources…'))
        self.worker = Scanner(not self.community and self.history.isChecked(), not self.community and self.codex.isChecked(), self.folders)
        self.worker.finished.connect(self.loaded)
        self.worker.start()

    def loaded(self):
        self.folder_button.setEnabled(True)
        self.refresh.setEnabled(True)
        self.codex.setEnabled(True)
        self.history.setEnabled(True)
        self.last_scan = monotonic()
        if self.worker.error:
            self.statusBar().showMessage(self.t('Skan przerwany: ', 'Scan failed: ') + self.worker.error)
            return
        self.report = self.worker.result
        skills = self.report.skills.values()
        self.hashes = Counter(s.digest for s in skills)
        self.peers = {group[0].digest: [skill.path for skill in group]
                      for group in duplicate_groups(self.report)}
        self.events = {}
        for event in self.report.reads:
            self.events.setdefault(event.path, []).append(event)
        aliases = sum(len({p for _, p in s.locations}) for s in skills)
        stats = self.report.codex_stats
        counts = [len(skills), aliases,
                  sum(e.agent == 'Claude' for e in self.report.reads) if self.worker.history else None,
                  stats['confirmed'] if self.worker.codex else None]
        for label, count in zip(self.values, counts):
            label.setText(str(count) if count is not None else '—')
            label.setToolTip('Historia pominięta' if count is None else '')
        if self.worker.codex:
            self.values[-1].setToolTip(f"Pliki JSONL: {stats['files']} · Wywołania SKILL.md bez potwierdzenia: {stats['unconfirmed']}")
        self.scan_clock = strftime('%H:%M:%S')
        self.scan_time.setText(self.t('Ostatni skan  ', 'Last scan  ') + self.scan_clock)
        agents = []
        if self.worker.codex:
            agents.append('Codex')
        if self.worker.history:
            agents.append('Claude')
        if not self.community:
            self.ranking.update_report(self.report, agents)
            self.duplicates.update_report(self.report, agents)
            self.assistant.update_report(self.report, agents)
        self.update_sources()
        if self.requested_source is not None:
            self.source.setCurrentIndex(self.source.findData(self.requested_source))
            self.requested_source = None
        self.filter()

    def update_sources(self):
        previous = self.source.currentData()
        self.source.blockSignals(True)
        self.source.clear()
        self.source.addItem('Wszystkie źródła')
        self.source.setItemText(0, self.t('Wszystkie źródła', 'All sources'))
        keys = {key for s in self.report.skills.values() for key, _ in s.locations}
        keys.update(str(folder) for folder in self.folders)
        for key in sorted(keys):
            self.source.addItem(self.source_label(key), key)
        self.source.setCurrentIndex(max(0, self.source.findData(previous)))
        self.source.blockSignals(False)

    def filter(self):
        if self.report is None:
            return
        current = self.tree.currentItem()
        previous = current.data(0, Qt.ItemDataRole.UserRole) if current else None
        selected = None
        self.tree.clear()
        self.detail.clear()
        self.reader.display(None)
        term = self.search.text().strip().casefold()
        for s in sorted(self.report.skills.values(), key=lambda s: (s.name.casefold(), s.path)):
            if self.copies.isChecked() and s.digest not in self.peers:
                continue
            sources = sorted({label for label, _ in s.locations})
            if self.source.currentIndex() > 0 and self.source.currentData() not in sources:
                continue
            paths = [str(p) for _, p in s.locations]
            if term and term not in ' '.join([s.name, s.description, str(s.path), polish_note(s.description, dci=not self.community) if self.lang == 'pl' else '', *paths]).casefold():
                continue
            item = QTreeWidgetItem([s.name, ', '.join(map(self.source_label, sources))])
            item.setData(0, Qt.ItemDataRole.UserRole, str(s.path))
            self.tree.addTopLevelItem(item)
            if str(s.path) == previous:
                selected = item
        if self.tree.topLevelItemCount():
            self.tree.setCurrentItem(selected or self.tree.topLevelItem(0))
        self.statusBar().showMessage(f"{self.t('Widoczne', 'Visible')}: {self.tree.topLevelItemCount()}    {self.t('Problemy skanu', 'Scan issues')}: {len(self.report.problems)}")
        issues = self.report.problems
        if self.lang == 'en':
            issues = [issue.replace('Brak źródła: ', 'Missing source: ', 1)
                      .replace('Cykl: ', 'Directory cycle: ', 1)
                      .removesuffix(' (metadane)') for issue in issues]
        self.statusBar().setToolTip('\n'.join(issues))

    def details(self, item):
        if item is None:
            return
        s = self.report.skills[Path(item.data(0, Qt.ItemDataRole.UserRole))]
        lines = [s.name]
        note = polish_note(s.description, dci=not self.community) if self.lang == 'pl' else ''
        if note:
            lines.extend(['', 'POLSKIE OMÓWIENIE', note])
        lines.extend(['', self.t('OPIS ŹRÓDŁOWY', 'ORIGINAL DESCRIPTION'), s.description,
                      '', self.t('PLIK ŹRÓDŁOWY', 'SOURCE FILE'), str(s.path),
                      '', self.t('ŚCIEŻKI DOSTĘPU', 'ACCESS PATHS')])
        lines.extend(f'{self.source_label(label)}  ·  {path}' for label, path in s.locations)
        lines.extend(['', 'SHA-256 · SKILL.md', s.digest, f"{self.t('Pliki o tej treści', 'Files with identical content')}: {self.hashes[s.digest]}"])
        if s.digest in self.peers:
            lines.extend(['', self.t('INNE PLIKI Z IDENTYCZNYM SKILL.md', 'OTHER FILES WITH IDENTICAL SKILL.md'),
                          self.t('Porównano wyłącznie manifest. Skrypty i zasoby pakietów mogą się różnić.',
                                 'Only the manifests were compared. Package scripts and assets may differ.')])
            lines.extend(str(path) for path in sorted(self.peers[s.digest]) if path != s.path)
        self.show_reader()
        if (self.worker.history or self.worker.codex) and self.report is self.worker.result:
            from analysis_views import receipt
            events = self.events.get(s.path, [])
            lines.extend(['', f'POTWIERDZONE ODCZYTY · {len(events)}'])
            for e in events:
                lines.extend([receipt(e), ''])
        self.detail.setPlainText('\n'.join(lines))

    def closeEvent(self, event):
        self.worker.wait()
        super().closeEvent(event)


def main(community_only=False):
    parser = argparse.ArgumentParser()
    if community_only or not Path(__file__).with_name("research.py").is_file():
        parser.set_defaults(edition='community')
    else:
        parser.add_argument('--edition', choices=('community', 'dci'), default='dci')
    parser.add_argument('--lang', choices=('en', 'pl'), default='pl', help='Community UI language')
    options, qt_args = parser.parse_known_args()
    app = QApplication([sys.argv[0], *qt_args])
    app.setStyle('Fusion')
    app.setFont(QFont('Inter', 10))
    window = Window(options.edition, options.lang)
    window.show()
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
