# Repository notes

- Use Python 3.14 (`.python-version`); dependencies and the lockfile are managed with `uv` (`pyproject.toml`, `uv.lock`). Set up with `uv sync` and run the CLI with `uv run python src/index.py` from this directory. There are no project scripts or configured test/lint commands.
- This is a small single-package CLI: `src/index.py` wires together `KpsPeli`, player implementations, and `Tuomari`. The modules import each other by filename, so run `src/index.py` directly rather than as `python -m src.index`.
- olemassa olevaa koodia tulee hyödyntää mahdollisimman paljon, eikä pelilogiikkaa saa toteuttaa uudelleen
