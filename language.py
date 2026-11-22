from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path


@lru_cache(maxsize=2)
def glossary(dci=False):
    def load(name):
        return json.loads(Path(__file__).with_name(name).read_text(encoding='utf-8'))

    entries = load('descriptions-pl.json')
    if dci:
        entries.update(load('descriptions-dci-pl.json'))
    return entries


@lru_cache(maxsize=4096)
def polish_note(description, dci=False):
    return glossary(dci).get(sha256(description.encode('utf-8')).hexdigest(), '')


SOURCE_LABELS = {'Wspólne': 'Shared', 'Codex · system': 'Codex · system', 'Codex · cache': 'Codex · cache'}
