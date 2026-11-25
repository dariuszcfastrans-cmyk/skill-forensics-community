# Skill Forensics Community

**Local, offline-first skill inventory and reader** · **PL / EN** · **v0.7**

A small community gift from **DCI Veridictum Lab**, made in collaboration between a human operator and AI assistants.

**© 2026 Dariusz Cedro · AI Model Collaboration**

> This repository is an independent community project, not an official OpenAI product. It is separate from the private DCI Skill Forensics research edition and from the contest entry *Session Forensic*.

## What it does

- Discovers `SKILL.md` files in common local agent-skill directories or **any folder you select**, including collections with subfolders.
- Lets you **read the complete original instruction** in a non-executing, read-only UTF-8 viewer, search inside it, and detect if it has changed since the last scan.
- Offers Polish and English UI; shows selected, clearly labeled **Polish editorial summaries** alongside original skill descriptions (the full source instruction is *not* automatically translated).
- Finds **identical copies of the SKILL.md manifest** at different canonical paths and shows their locations. Identical manifests **do not** prove complete skill packages have identical scripts, assets, dependencies, or behavior.
- Runs locally: no account, no AI API key, and no automatic network request from the application. Installing dependencies with pip may download packages.

## Run on Linux

Requires a graphical desktop, Python 3.9+ and the dependencies in `requirements.txt` (PyQt6 and PyYAML).

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -B community.py --lang en
```

For Polish, use `--lang pl`. You can change language inside the running application.

Select **Add folder… / Dodaj folder…** to add one skill package or a collection. The new folder remains selected as a source until you close the program. Select a skill, then open the **SKILL.md** tab to read its original content. Search with Enter or **Find next**. Enable **Duplicates only / Tylko kopie** to inspect repeated manifests.

The viewer displays text, **not a rendered Markdown document**. It never runs commands from instructions, scripts or agent history. Selected custom folders are held only in the current process, not written to a settings database.

## Privacy and scope

Community does **not** include the private DCI research extensions, the Claude/Codex session-history adapters, session exports, private glossaries, or personal project data. It can display file paths from directories you explicitly permit it to scan; review screenshots before posting them publicly. It does not modify source `SKILL.md` files.

Community has no automatic skill creation, installation, deletion or background agent service.

## Known limitations

- Linux desktop source distribution; Python and dependencies must be installed locally. No self-contained installer or separate-machine deployment has been verified yet.
- Default skill locations reflect a few known agent clients, not every possible installation. Use **Add folder…** for anything else.
- The translation pilot covers only a few *descriptions*. A complete translation of a manifest is not provided.
- Duplicate detection hashes `SKILL.md` bytes, not the whole skill package.
- Research cards and usage rankings are features of the separate private DCI edition, not this community package.

## License, credits and thanks

**Application source: GNU GPL version 3 only — see [LICENSE](LICENSE).** PyQt6 and the Qt runtime have their own licensing obligations; see [third-party notes](docs/THIRD_PARTY.md). The application does not bundle Python package wheels.

**Concept, coordination, curation and release:** Dariusz Cedro.
**Implementation and tests:** OpenAI Codex (AI coding agent), working under the Operator's direction.
**Research, design dialogue and review:** ChatGPT (OpenAI AI assistant), collaborating with the Operator.
See [AI Model Collaboration & credits](docs/CREDITS.md). This is a description of contributions, not an endorsement by OpenAI.

**Thank you** to the organizers and participants of the developer challenge. We hope this small free tool is useful, or at least sparks an idea. Nobody is required to use it or leave feedback.

---

## Polski — skrócona instrukcja

**Skill Forensics Community** to lokalny katalog i czytnik instrukcji agentów. Wyszukuje `SKILL.md`, obsługuje własne foldery, pokazuje pełny tekst źródłowy, pozwala szukać w instrukcji i wskazuje identyczne manifesty pod różnymi ścieżkami. Nie uruchamia skilli i nie czyta historii prywatnych rozmów.

Uruchom środowisko i zależności zgodnie z poleceniami powyżej, a następnie wybierz `--lang pl`. W aplikacji możesz zmieniać język bez ponownego uruchamiania. Polskie *omówienia opisów* to niewielki pilotaż; pełna instrukcja pozostaje w języku oryginału. Przy identycznych manifestach nadal mogą występować różnice w skryptach, konfiguracji i zasobach.

**© 2026 Dariusz Cedro — projekt DCI Veridictum Lab, AI Model Collaboration.** Dziękujemy wszystkim uczestnikom i organizatorom za wspólną zabawę i inspirację.

## ☕ Support the Lab / Wesprzyj laboratorium

This tool is a free community gift. If you find it useful and would like to support further research, development and improvements to our technical workstation, you can voluntarily support DCI Veridictum Lab on [Patreon](https://www.patreon.com/DCI_Veridictum_Lab).

To narzędzie jest bezpłatnym prezentem dla społeczności. Jeśli uważasz je za przydatne i chcesz wesprzeć dalsze badania, rozwój oraz modernizację naszego stanowiska pracy, możesz dobrowolnie wesprzeć DCI Veridictum Lab na [Patreon](https://www.patreon.com/DCI_Veridictum_Lab).

Support is entirely optional and is not a condition of access or use. / Wsparcie jest całkowicie dobrowolne i nie stanowi warunku dostępu ani korzystania z narzędzia.
