# Spec: Work folder, Excel output and a tidy project folder

- **Status:** Approved 2026-12-05
- **Date:** 2026-12-05
- **Covers:** ROADMAP Phase 2c (reorganised on 2026-12-05): the first of the
  "easy to install and use" steps. Makes `sapyl` work from any folder, which
  the one-command install (Phase 2d) and the executables (Phase 2e) need.
- **Depends on:** [2026-10-30-interface-terminal](../2026-10-30-interface-terminal/spec.md),
  merged into `main` (version 0.4.0)
- **Principles:** [constitution](../constitution.md) · **Stack:** [tech-stack](../tech-stack.md)

## 1. Problem

The main users are researchers who have never used a terminal. Today, besides
installing Python and git (Phase 2d/2e), they meet these obstacles every time
they use the program:

- P1. `sapyl` only works **inside the repository folder**: the house
  spreadsheet and the keyword file are looked up in `./arquivos_csv/`
  (`principal._pasta_csv`, `palavras.ler_palavras`, `casas.importar_casas`).
  Started from any other folder (or, later, by double-clicking an
  executable), it stops with "Não encontrei o arquivo de palavras-chave".
- P2. To search, the researcher must create or edit a spreadsheet in a
  specific folder of the code (`arquivos_csv/palavras_chave.csv`). The
  repository's `palavras_chave.xlsx` is an example that must not be edited.
- P3. The result is a UTF-8 CSV without BOM, separated by commas. Excel in
  Portuguese shows broken accents and everything in one column.
- P4. The project folder mixes the result with internal files (state, search
  pages, links, matters, house table, cache, config, logs). The researcher has
  to find `<nome>_resultado_final.csv` among nine or more files.
- P5. After a run the program exits. There is no way to open the result or
  the folder from the program, and the researcher must find it in the file
  manager by its path.

## 2. Goals

- G1. `sapyl` works the same from **any folder**: everything it reads and
  writes lives in a **work folder** (by default `Documentos/SAPyL`), chosen
  once on the first run and changeable from the menu.
- G2. The house spreadsheet and the keyword examples ship **inside the
  package**. The work folder gets a keyword spreadsheet ready to fill in.
- G3. Keywords can be **typed in the program** when creating a project, as an
  alternative to the spreadsheet.
- G4. Every result table is also written as **`.xlsx`**, which Excel opens
  correctly. Edits made in the `.xlsx` (e.g. a `Relevante` column) are used
  by update mode and by authors/procedure.
- G5. New projects keep only what the researcher needs at the top of the
  project folder (the result, the PDFs). Everything else goes to a
  `dados_internos/` subfolder. Old projects are read as they are.
- G6. At the end of a run, the program offers to open the result spreadsheet
  or the project folder, and to go back to the main menu instead of exiting.
- G7. Existing users are not broken: a folder that already has
  `arquivos_csv/` keeps working exactly as before (old layout).

## 3. Non-goals

- Installers, executables, PyPI, the "wait for Enter" before the window
  closes (Phases 2d and 2e).
- Windows check (Phase 2f). The code must be written to work on Windows
  (paths, opening files), but it is checked there later.
- Migrating old projects into the new work folder automatically. README
  explains how to move them (they work as they are after being moved).
- The other Phase 2c/2g workflow items (extend a project, count only, PDFs
  later, biggest houses first, settings menu, resume search from last page,
  update-mode naming).
- Changing the CSV format (it stays the machine-readable copy; the `.xlsx` is
  the one for people).
- Any change to scraping, limits, the state file contents or the final
  columns.

## 4. Users and scenarios

- **S1. First run.** A researcher installs and runs `sapyl` from any folder.
  The program says it will keep its files in
  `/home/ana/Documentos/SAPyL` and offers: use this folder, choose another,
  or exit. The researcher accepts; the folder is created with
  `palavras_chave.xlsx`, `LEIA-ME.txt` and `exemplos/`. The main menu
  appears with the work folder shown under the title.
- **S2. Typed keywords.** "Novo projeto" → "Digitar as palavras agora" → the
  researcher types `plano diretor`, `lei orgânica`, then Enter on an empty
  line. The list is shown in plain words; the project is created as usual and
  `config.json` records that the keywords were typed.
- **S3. Spreadsheet keywords.** "Novo projeto" → "Abrir a planilha de
  palavras-chave" opens `palavras_chave.xlsx` in the default program. The
  researcher fills it, saves, comes back and presses Enter; the program reads
  it and shows the list. "Usar a planilha" appears directly when the file
  already has keywords.
- **S4. Result.** At the end, the summary points to
  `<nome>_proj/<nome>_resultado_final.xlsx`, and the program asks what to do
  now: open the spreadsheet, open the folder, back to the menu, exit.
- **S5. Relevant matters.** The researcher adds a `Relevante` column in the
  `.xlsx`, marks some rows and saves. "Atualizar um projeto" uses the edited
  `.xlsx` (it is newer than the CSV) and offers "só as relevantes".
- **S6. Existing user.** A researcher who runs `sapyl` inside the old
  repository clone, which still has `arquivos_csv/` with their own
  `palavras_chave.csv`, sees no change except a line saying that the current
  folder (old layout) is the work folder.
- **S7. Change folder.** Main menu → "Pasta de trabalho" shows the path and
  offers: open the folder, use another folder, back.

## 5. Functional requirements

### 5.1 Work folder

- FR-1. **Resolution**, in this order, at program start:
  1. the folder given by `main(raiz=…)` (tests, scripts);
  2. the environment variable `SAPYL_PASTA`, if set;
  3. the **current folder**, if it has an `arquivos_csv/` subfolder (old
     layout, G7);
  4. the folder saved in the user settings file (FR-3);
  5. otherwise: the **first-run screen** (FR-2).
- FR-2. **First-run screen** (only in case 5): shows the default folder
  `<Documents>/SAPyL` (FR-4) and offers *Usar esta pasta*, *Escolher outra
  pasta* (typed path; `~` expanded; created if missing, after confirmation),
  *Usar a pasta atual* (only when the current folder has `*_proj/`
  subfolders, saying how many) and *Sair*. The choice is saved (FR-3).
- FR-3. **User settings file** `config.json` in the per-user settings folder:
  Linux `$XDG_CONFIG_HOME/sapyl` (default `~/.config/sapyl`), macOS
  `~/Library/Application Support/sapyl`, Windows `%APPDATA%\sapyl`.
  `SAPYL_CONFIG` overrides the folder (tests). Content:
  `{"pasta_de_trabalho": "<absolute path>"}`. A broken or unreadable file is
  treated as absent (the first-run screen appears again) and logged at DEBUG.
  If the saved folder no longer exists, the program says so and shows the
  first-run screen.
- FR-4. **Default folder** `<Documents>/SAPyL`, where `<Documents>` is:
  Windows: the "Documents" known folder (also when redirected, e.g. to
  OneDrive); macOS: `~/Documents`; Linux: `XDG_DOCUMENTS_DIR` from
  `~/.config/user-dirs.dirs` (e.g. `~/Documentos`), else `~/Documents` if it
  exists, else the home folder.
- FR-5. **Preparing the work folder** (new layout), idempotent, never
  overwriting a file that exists:
  - `palavras_chave.xlsx`: sheet `Palavras` with the header `Palavras` and no
    rows; sheet `Exemplos` with the examples of the README table (line,
    meaning).
  - `LEIA-ME.txt`: a short text in Portuguese (what each file and folder is,
    how to fill the spreadsheet, where results go).
  - `exemplos/`: copies of the packaged example keyword files.
  - `dados_internos/`: created when first needed.
- FR-6. **Layouts.** The work folder has one of two layouts:

  | What                         | New layout                              | Old layout (`arquivos_csv/` exists)     |
  |------------------------------|-----------------------------------------|-----------------------------------------|
  | keyword file                 | `palavras_chave.csv` or `.xlsx` in root | `arquivos_csv/palavras_chave.csv`/`.xlsx` |
  | house spreadsheet            | `casas_legislativas.xlsx` in root if present, else the packaged one | `arquivos_csv/casas_legislativas.xlsx` if present, else the packaged one |
  | tested house table           | `dados_internos/casas_resultado.csv`    | `arquivos_csv/casas_resultado.csv`      |
  | request history              | `dados_internos/.sapl_historico.json`   | `.sapl_historico.json`                  |
  | projects                     | `<nome>_proj/` in root                  | `<nome>_proj/` in root                  |
  | unexpected-error log         | `dados_internos/sapyl_erro_<data>.log`  | `sapyl_erro_<data>.log`                 |

- FR-7. The main menu title shows the work folder
  (`Pasta de trabalho: <path>`), and in the old layout adds
  `(formato antigo: arquivos_csv/)`.
- FR-8. **Menu option "Pasta de trabalho"** (before "Ajuda"): shows the path
  and offers *Abrir a pasta*, *Usar outra pasta* (same prompt as FR-2; saved;
  the menu continues with the new folder), *← Voltar*. When the folder came
  from `SAPYL_PASTA`, the old layout or `main(raiz=…)`, *Usar outra pasta*
  explains that and is not offered.

### 5.2 Packaged data

- FR-9. The package ships `sapyl/dados/casas_legislativas.xlsx` and
  `sapyl/dados/exemplos/exemplo_palavras_chave.csv`,
  `exemplo_palavras_chave_educacao.csv` as package data, found next to the
  module (works from an installed wheel and, later, from an executable).
- FR-9a. **Updated house list.** The packaged spreadsheet is the **union**
  of the 2023 list (1,404 houses, `arquivos_csv/casas_legislativas.xlsx`) and
  the Interlegis export of 2026-11-06 given by the user (1,163 SAPL services),
  matched by URL (lower case, without the trailing `/`): 853 in both, 310 only
  in the new list, 551 only in the old one: **1,714 houses**. Columns:
  `Casa Legislativa`, `Município` (old list only), `UF`, `URL do serviço`,
  `Fonte` (`2023`, `2026-11` or `2023 e 2026-11`). For houses in both lists
  the new list's name and URL win. Rows without URL or UF (one blank row in
  the export) are dropped. Which entries are outdated is decided later from a
  real-site check of both lists (ROADMAP item), not in this spec.
- FR-10. The repository's `arquivos_csv/` folder is removed from git (its
  files move to `sapyl/dados/`; the example `palavras_chave.xlsx` is replaced
  by the generated template of FR-5). Untracked files a user keeps there are
  not touched by git, so an old clone stays in the old layout (S6).

### 5.3 Keywords in a new project

- FR-11. "Novo projeto" starts with a keyword step (before the name), with:
  - *Usar a planilha (N buscas)*: only when the keyword file exists and is
    valid; the list in plain words is shown above the question;
  - *Digitar as palavras agora*;
  - *Abrir a planilha de palavras-chave*: opens the file (creating the
    template first if missing) with the system's default program, then waits
    for Enter and reads it again; if it is still empty or invalid, the message
    says why and the step is shown again;
  - *← Voltar* (to the main menu).

  A missing or invalid keyword file no longer stops the program (it did with
  exit code 2 in v0.4.0): the reason is shown above the options and
  *Usar a planilha* is not offered.
- FR-12. **Typed keywords:** one line per prompt
  (`Busca 1 (Enter vazio para terminar)`), same syntax as a spreadsheet line
  (comma = terms together). An empty first line is refused. `← Voltar` goes
  back to the keyword options. The list is shown in plain words and then the
  flow continues with the name, as before.
- FR-13. `config.json` of the project records `"origem_palavras": "planilha"`
  or `"digitadas"`. On resume, the "keyword file changed" warning is only
  given for `planilha` (or projects without the key).

### 5.4 Excel output

- FR-14. Every time a result CSV is written (project final, update final,
  authors/procedure output), an `.xlsx` with the same name and content is
  written next to it. The CSV stays the machine copy.
- FR-15. The `.xlsx` has one sheet, the header in bold and frozen, links as
  plain text, columns of a readable width. Characters that Excel does not
  accept (control characters) are removed; a cell longer than Excel's limit
  (32,767 characters) is cut, with `[…]` at the end, and the log says how
  many cells were cut. Tables over Excel's row limit are not written as
  `.xlsx` (log warning; the CSV has everything).
- FR-16. Failing to write the `.xlsx` (e.g. the file is open in Excel on
  Windows) never loses the CSV: the CSV is written first, the error is shown
  as a warning with the reason, and the run still ends normally.
- FR-17. **Reading a result** (update mode, authors/procedure from a
  project, project status count): the newest of the project's result files
  among `.csv` and `.xlsx` (by modification time) is used, so edits made in
  Excel count. Authors/procedure also accepts a loose `.xlsx` (not only CSV)
  with the `Link Materia` column.
- FR-18. The summary and the help point to the `.xlsx` as the file to open.

### 5.5 Project folder

- FR-19. New projects use this layout:

  ```
  <nome>_proj/
    <nome>_resultado_final.xlsx       ← open this
    <nome>_resultado_final.csv
    <nome>_resultado_final_autoria_tramitacao.xlsx/.csv  (if requested)
    downloads/                        ← PDFs (if requested)
    dados_internos/
      config.json, cache.json, casas_resultado.csv,
      <nome>_estado.csv, <nome>_paginas_busca.csv, <nome>_links_totais.csv,
      <nome>_materias_legislativas.csv, logs/, autoria state and partial files
  ```

  Update-mode results (`_ATUALIZADO_<data>`) and their downloads folder stay
  at the top; their internal files go to `dados_internos/`.
- FR-20. **Old projects** (a `config.json`, `<nome>_estado.csv` or
  `<nome>_resultado_final.csv`… directly in the project folder, and no
  `dados_internos/`) keep their layout: nothing is moved, resume and update
  read and write where the files are. The fixture project
  `tests/fixtures/projeto_fase1` must keep working.
- FR-21. Authors/procedure from a project: output next to the chosen result
  (top of the project folder), state and partial files in
  `dados_internos/` (new-layout projects). From a loose file: as today, next
  to the file.

### 5.6 After a run

- FR-22. In the interactive (arrow-key) mode, after the summary and the
  authors offer, the program asks *E agora?*: *Abrir a planilha do
  resultado*, *Abrir a pasta do projeto*, *Voltar ao menu principal*, *Sair*.
  Opening a file does not end the question (the researcher can open both).
  In the numbered mode (no terminal, tests, scripts) nothing changes: the
  program ends after the summary.
- FR-23. **Opening files and folders** uses the system default program:
  `os.startfile` on Windows, `open` on macOS, `xdg-open` on Linux. If it
  fails (no desktop, command missing), the program prints the path and says
  to open it by hand; it never stops the program.

## 6. Non-functional requirements

- NFR-1. No new runtime dependency (`openpyxl` is already one).
- NFR-2. Writing the `.xlsx` of a 100,000-row table takes under two minutes
  on a common laptop; it happens once per run, after scraping.
- NFR-3. Nothing in the user settings folder or the work folder is written
  by the tests outside `tmp_path` (`SAPYL_CONFIG`/`SAPYL_PASTA` set by an
  autouse fixture).
- NFR-4. Layers (`tests/test_camadas.py`): the new `pasta` module (work
  folder, user settings, opening files) sits with `projeto`; nothing below
  `interface` asks questions.

## 7. Tests (offline)

- Work folder: resolution order (raiz, env, old layout, saved, first run);
  default Documents folder on each OS (monkeypatched); broken settings file;
  saved folder missing; preparing is idempotent and never overwrites.
- Packaged data: the house spreadsheet and examples load through
  the package path; an installed wheel contains them (CI `instalacao`
  job reads the spreadsheet from `/tmp`).
- Keywords: each option of the keyword step; typed keywords with Voltar;
  invalid file shows the reason and no "Usar a planilha"; `origem_palavras`
  and the warning on resume.
- Excel: `.xlsx` written next to each result; same content as the CSV;
  control characters removed; long cells cut; failure to write keeps the
  CSV; reading picks the newest of csv/xlsx; authors from an `.xlsx`.
- Project layout: new project files in `dados_internos/`; old layout
  untouched (fixture `projeto_fase1`); status, resume, update and authors in
  both layouts.
- After a run: *E agora?* options call the opener (fake); numbered mode ends
  as before.
- End to end with `SaplFalso` in a new-layout work folder: new project from
  typed keywords → `.xlsx` result → update from an edited `.xlsx`.

## 8. Acceptance

- `pytest` and `ruff` pass; CI green (3.10/pandas 2, 3.12/pandas 3, clean
  install job).
- From a fresh install in a clean virtual environment, `sapyl` started in
  `/tmp` shows the first-run screen, creates `~/Documentos/SAPyL` (or
  equivalent) and reaches the menu; a new project with typed keywords and
  "teste com 10 casas" on one real state finishes with an `.xlsx` result that
  opens in LibreOffice with correct accents and columns.
- Running inside an old-layout folder behaves as v0.4.0, except for the
  `.xlsx` and the *E agora?* question.

## 9. Open questions

None. Decided with the user on 2026-12-05: default work folder
`Documentos/SAPyL`, changeable in the menu; keywords can be typed in the
program; this spec is step 1 of the easy-install sequence in the ROADMAP.
