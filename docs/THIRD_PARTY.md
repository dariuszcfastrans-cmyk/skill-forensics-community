# Third-party components and licensing

Community source uses external libraries installed separately from `requirements.txt`:

- **PyQt6** — Riverbank Computing; GPLv3 or commercial. See https://www.riverbankcomputing.com/software and https://riverbankcomputing.com/commercial/license-faq
- **Qt runtime** — The Qt Company and other contributors; applicable Qt GPL/LGPL and third-party licenses depend on distributed modules and packaging. See https://www.qt.io/development/open-source-lgpl-obligations
- **PyYAML** — third-party YAML library; check package notices for the version installed.

The repository does not bundle compiled Qt libraries, PyQt6 wheels, Python environments, or third-party skill instruction sets. Dependencies are installed by the recipient. Distribution of a packaged installer or bundled dependencies requires another license/compliance review.

The application source is provided under **GPL-3.0-only** (see ../LICENSE). This does not change the terms that apply to other authors' `SKILL.md` content scanned on the user's computer.
