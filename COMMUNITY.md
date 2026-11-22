# Skill Forensics Community 0.7 · local preview

Unpack the entire directory. Run `python3 -B community.py --lang en` for English or `python3 -B community.py --lang pl` for Polish. You can switch languages from the toolbar. Linux, Python 3.9+, PyQt6 and PyYAML are required. Qt also needs a working graphical desktop backend.

If the dependencies are missing, create an environment with `python3 -m venv .venv`, run `.venv/bin/python -m pip install -r requirements.txt`, then launch with `.venv/bin/python -B community.py`. Installing dependencies this way normally downloads packages. Running the application itself is local.

The catalog reads skill manifests under the current user's supported installation directories. Session history adapters are excluded from the portable preview. The Polish catalog shows editorial notes for selected descriptions alongside their original text. An exact description fingerprint controls when a note appears. Skill names, paths and manifest contents stay in their original form. The preview is for local evaluation; no public release license has been selected.

## Read and compare / Czytanie i porównywanie

Choose **Add folder…** to scan a local collection or one package containing SKILL.md. The selected folder appears in the source filter for this run. Choose a skill and open **SKILL.md** to read the full UTF-8 source with fixed-width text and code indentation. Search with Enter or **Find next**. If the source has changed since the scan, refresh the catalog. **Duplicates only** lists distinct canonical files with identical manifest bytes. The Details panel lists the other paths. Scripts and assets may differ.

Wybierz **Dodaj folder…**, wskaż kolekcję lub pojedynczy pakiet i otwórz zakładkę **SKILL.md**. Szukaj w instrukcji klawiszem Enter. Włącz **Tylko kopie**, a w szczegółach zobaczysz pozostałe pliki o tym samym SHA-256. Dodane foldery są dostępne do zamknięcia aplikacji. Wyszukiwanie w katalogu obejmuje nazwy, opisy i ścieżki; pole w czytniku przeszukuje treść wybranego manifestu.
