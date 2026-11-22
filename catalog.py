"""Local inventory. No writes, shell evaluation or skill execution."""
from collections import defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
import yaml


@dataclass
class Skill:
    path: Path
    name: str
    description: str
    digest: str
    locations: list = field(default_factory=list)


@dataclass(frozen=True)
class Read:
    path: Path
    session: str
    project: str
    timestamp: str
    evidence: str
    agent: str = 'Claude'
    call_id: str = ''
    detail: str = ''


@dataclass
class Catalog:
    skills: dict = field(default_factory=dict)
    roots: dict = field(default_factory=dict)
    problems: list = field(default_factory=list)
    reads: list = field(default_factory=list)
    codex_stats: dict = field(default_factory=lambda: {"files": 0})


def discover(home, report, folders=()):
    roots = [
        ('Wspólne', home/'.agents/skills'), ('Claude', home/'.claude/skills'),
        ('Codex', home/'.codex/skills'), ('Codex · system', home/'.codex/skills/.system'),
        ('OpenCode', home/'.config/opencode/skills')]
    roots.extend(('Codex · cache', p) for p in sorted((home/'.codex/plugins/cache').glob('*/*/*/skills')))
    roots.extend((str(folder), folder) for folder in dict.fromkeys(folders))
    for source, root in roots:
        count = 0
        if not root.exists():
            report.problems.append(f'Brak źródła: {root}')
            continue
        # Traverse containers until a skill package is found. Ancestry prevents link loops.
        stack = [(root, frozenset())]
        while stack:
            directory, parents = stack.pop()
            try:
                resolved = directory.resolve(strict=True)
                if resolved in parents:
                    report.problems.append(f'Cykl: {directory}')
                    continue
                if (directory/'SKILL.md').is_file():
                    manifests = [directory/'SKILL.md']
                else:
                    manifests = []
                    for child in sorted(directory.iterdir()):
                        if child.name.startswith('.') or not child.is_dir():
                            continue
                        manifest = child/'SKILL.md'
                        if manifest.is_file():
                            manifests.append(manifest)
                        elif not child.is_symlink():
                            stack.append((child, parents | {resolved}))
                for manifest in manifests:
                    try:
                        path = manifest.resolve(strict=True)
                        if path not in report.skills:
                            report.skills[path] = load_skill(path, report)
                    except (OSError, RuntimeError) as err:
                        report.problems.append(f'{manifest}: {err}')
                        continue
                    report.skills[path].locations.append((source, manifest))
                    count += 1
            except (OSError, RuntimeError) as err:
                report.problems.append(f'{directory}: {err}')
        report.roots[root] = count


def load_skill(path, report):
    data = path.read_bytes()
    name, description = path.parent.name, ''
    try:
        lines = data.decode('utf-8-sig').splitlines()
        if not lines or lines[0].strip() != '---':
            raise ValueError('brak nagłówka YAML')
        end = next((i for i in range(1, len(lines)) if lines[i].strip() == '---'), None)
        if end is None:
            raise ValueError('niezamknięty nagłówek YAML')
        meta = yaml.safe_load('\n'.join(lines[1:end]))
        if not isinstance(meta, dict):
            raise ValueError('niepoprawny nagłówek YAML')
        for key in ('name', 'description'):
            if key in meta and not isinstance(meta[key], str):
                raise ValueError(f'niepoprawny typ pola {key}')
        name = meta.get('name') or name
        description = meta.get('description', '')
    except (UnicodeError, ValueError, yaml.YAMLError) as err:
        report.problems.append(f'{path}: {type(err).__name__} (metadane)')
    return Skill(path, name, description, sha256(data).hexdigest())


def duplicate_groups(report):
    groups = defaultdict(list)
    for skill in report.skills.values():
        groups[skill.digest].append(skill)
    return sorted((sorted(group, key=lambda s: (s.name.casefold(), s.path))
                   for group in groups.values() if len(group) > 1),
                  key=lambda group: (-len(group), group[0].name.casefold(), group[0].path))


def scan(home=None, history=False, codex=False, folders=()):
    report = Catalog()
    home = home or Path.home()
    discover(home, report, folders)
    if history:
        from claude_history import observe_claude
        observe_claude(home, report)
    if codex:
        from codex_history import observe_codex
        observe_codex(home, report)
    return report
