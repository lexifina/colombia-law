# Structure

The national law of Colombia: one folder per act, mostly `<kind>/<year>/<number>/`, the year and number of the act's
official identifier (`ley/2002/789/` is Ley 789 de 2002). `data/paths.json` maps each act id (its name in
`data/versions.json`) to its folder.

## Top-level folders

- `constitution/constitucion/`: the Constitution of 1991 as amended.
- `ley/`: the Leyes, in `ley/<year>/<number>/` (`ley/2002/789/`, `ley/2002/743/`). Some acts the rule of 2026-11-10
  read the other way round are in `ley/<number>/<year>/` (`ley/1600/2012/`).
- `decreto/`: decrees with force of law, in `decreto/<year>/<number>/` (`decreto/1991/2591/` is Decreto 2591 de
  1991, on the acción de tutela; `decreto/1989/624/` the Estatuto Tributario).
- `code/`: the codes, one folder each named after the code (31): `code/codigo-civil/`,
  `code/codigo-sustantivo-del-trabajo/`, `code/codigo-de-procedimiento-civil-1970/` (Decreto 1400 de 1970).
- `act/`: acts whose id is a name and a year, in `act/<year>/<name>/` (`act/1993/derecho-de-autor/`).
- `plan-nacional-de-desarrollo/`, `prorroga-de-la-ley/`, `reforma-leyes/`: the national development plans
  (`plan-nacional-de-desarrollo/2022/2026/`), the extensions of Ley 418 (`prorroga-de-la-ley/1999/418/`) and the
  reform of Leyes 1122 and 1438 (`reforma-leyes/2019/1122-y-1438/`), as the rule of 2026-11-10 placed them.
- `data/`: the tables the tools and global-law read: `versions.json` (every act and the day each version took
  effect), `laws.csv`, `commits.csv`, `paths.json` (each act id and its folder), `repo.json`, and the README charts.
- `tools/`: the build, append, check and reading scripts (`on.py` and `en_vigor_el.py` read an act on a given day).
- `vulnerabilities/` and `visualisations/`: each holds only a README so far.

## Inside an act's folder

- `README.md`: every provision and when it changed.
- `art-0161.md`, ...: one file per article; `titulos.md`: the headings of books, titles and chapters; `texto.md`
  instead of articles for an act kept as one file.

## The layout moves

Until 2026-11-10 every act's folder was at the top of the repository, named by its id (`codigo-sustantivo-del-trabajo/`).
The commit `Layout: every act in a folder by kind, year and number (data/paths.json)` moved them to their folders,
except 18 the rule did not place; the commit `Layout: 18 acts from the root into code/ and ley/` of 2026-12-17 moved
those: the six codes to `code/<id>/` and the twelve Leyes to `ley/<year>/<number>/` (`accion-comunal-2002` to
`ley/2002/743/`). Neither move changed any text. Commits before each move hold the old paths: `git log --follow`
follows a file across them, and `tools/on.py` and `tools/en_vigor_el.py` take an act id or its folder and read every
layout.
