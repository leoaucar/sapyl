# Validation: Work folder, Excel output and a tidy project folder

- **Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md) · **Tasks:** [tasks.md](tasks.md)
- **Status:** Passed (2026-12-05)

Each check says how it is done and what counts as a pass. Real-site checks
(V-R) are run only after the user agrees, with "teste com 10 casas" and
without PDFs, so they cost a few hundred requests spread over many hosts.

## 1. Automated (offline)

| Id | Check | Pass |
|----|-------|------|
| A1 | `pytest` (with coverage) on the branch | exit code 0 |
| A2 | `ruff check .` and `ruff format --check .` | no findings |
| A3 | CI on the branch: 3.10/pandas 2, 3.12/pandas 3, clean install job | green; install job reads the packaged house list from `/tmp` |

## 2. Manual checks in a terminal (no real sites)

Run with the pty driver of the previous spec
(`specs/2026-10-30-interface-terminal/ferramentas/validar_no_terminal.py`)
or by hand, with `SAPYL_CONFIG` pointing to an empty temporary folder and
from a clean virtual environment (`pip install .`).

| Id | Check | Pass |
|----|-------|------|
| M1 | `sapyl` from `/tmp`, no saved preference | first-run screen shows `~/Documentos/SAPyL` (this machine's `XDG_DOCUMENTS_DIR`); "Usar esta pasta" creates it with `palavras_chave.xlsx`, `LEIA-ME.txt`, `exemplos/`; title shows the folder |
| M2 | Run again from another folder | no first-run screen; same work folder |
| M3 | "Pasta de trabalho" → "Abrir a pasta" | the file manager opens the folder |
| M4 | "Pasta de trabalho" → "Usar outra pasta" (a temp path) | folder created and prepared; next start uses it |
| M5 | "Novo projeto" with the empty template | reason shown ("não tem nenhuma palavra-chave"); no "Usar a planilha"; "Abrir a planilha" opens LibreOffice; after filling and Enter the list appears |
| M6 | "Novo projeto" → "Digitar as palavras agora", `← Voltar` on the second line | back to the keyword options; then typing two lines and an empty one shows them in plain words |
| M7 | `sapyl` inside a folder with `arquivos_csv/` (copy of an old work folder from `~/Documents/sapyl_arquivo_validacoes`) | title says "formato antigo"; old projects listed with their status; "Retomar" reads them in place (cancel at the confirmation) |
| M8 | Broken settings file (`{`) | first-run screen again, no traceback |
| M9 | `.xlsx` of an old project's result (update mode on a copy of `val_v04/v04_proj`, cancel before start, then a fake-run test file) opened in LibreOffice | accents correct, one column per field, header bold and frozen |

## 3. Real sites (after the user agrees)

| Id | Check | Pass |
|----|-------|------|
| R1 | New project in the new work folder: typed keyword `plano diretor`, state AC, "teste com 10 casas", no PDFs | finishes; `<nome>_proj/` top has only the `.csv`, the `.xlsx` and `dados_internos/`; the summary points to the `.xlsx`; *E agora?* opens the spreadsheet and the folder |
| R2 | Add a `Relevante` column in the `.xlsx` (LibreOffice, save as xlsx), mark 2 rows, "Atualizar um projeto" | offers "só as relevantes"; 2 matters updated; the `_ATUALIZADO_` `.xlsx` keeps `Relevante` |
| R3 | Authors and procedure from the R1 project | output `.csv` and `.xlsx` at the top; partial and state in `dados_internos/` |
| R4 | Merged house list: "Testar os sites de novo" for state AC | houses from both sources tested; counts of `Fonte` per result noted here (input for the later list check) |

## 4. Results

### Automated (2026-12-05)

- A1: `pytest` 514 passed, coverage 97 % (`pasta.py` 97 %, `excel.py` 99 %,
  `dados` 100 %).
- A2: `ruff check` and `ruff format --check` clean.
- A3: CI run 47547636931 on `7d59efa` green (both test jobs and the clean
  install job, which reads the packaged house list from `/tmp`).

### Manual, no real sites (2026-12-05)

Driver: [`ferramentas/validar_pasta.py`](ferramentas/validar_pasta.py), in a
pty, against a clean install (`uv pip install .` in a new venv), with HOME,
`SAPYL_CONFIG` and a fake `xdg-open` (logs what is opened; "fills" a
spreadsheet) inside a temporary folder, so the real Documents folder and
desktop are not touched.

| Id | Result |
|----|--------|
| M1 | OK: first-run screen suggests `~/Documentos/SAPyL` (from `XDG_DOCUMENTS_DIR`); folder created with `LEIA-ME.txt`, `dados_internos/`, `exemplos/`, `palavras_chave.xlsx`; title shows it |
| M2 | OK: started from another folder, no question, same work folder |
| M3 | OK: "Abrir a pasta" called `xdg-open <pasta>` |
| M4 | OK: "Usar outra pasta" prepared the new folder, saved it; the next start uses it |
| M5 | OK: empty template → reason shown, no "Usar a planilha"; "Abrir a planilha" opened it; after Enter, "Usar a planilha (1 busca)" with the list |
| M6 | OK: typed keywords, `<` back to the options, empty line ends; comma line shown as "juntos na mesma matéria"; empty name goes back to the keywords; nothing created |
| M7 | OK: copy of the v0.4 validation folder (`arquivos_csv/`): title "formato antigo", project listed with status, resume cancelled at the confirmation; no `dados_internos/` created |
| M8 | OK: broken settings file → first-run screen again, no traceback |
| M9 | OK (headless): the v0.4 result (35 rows, 26 columns, 75 cells with accents) written as `.xlsx` and converted back by LibreOffice 7 (`soffice --headless --convert-to csv`): same columns and identical values |
| NFR-2 | OK: 100,000 rows × 26 columns written in 35.5 s (26 MB) |

Found and fixed during the checks: none in the program. The first M5 run
failed because the fake `xdg-open` wrote the spreadsheet in the background
while the driver pressed Enter; the program correctly showed "Não consegui
ler … File is not a zip file" and offered the options again. The driver now
waits for the file.

### Real sites (2026-12-05, with the user's go-ahead)

Driver: [`ferramentas/validar_sites.py`](ferramentas/validar_sites.py), same
temporary HOME/settings as above, the clean install, a fake `xdg-open` that
only logs. Keyword `plano diretor` typed in the program, state AC, no PDFs.

| Id | Result |
|----|--------|
| R1 | OK: first run → `Documentos/SAPyL`; project `r1` (10 houses): 196 matters; project top = `dados_internos/`, `r1_resultado_final.csv`, `r1_resultado_final.xlsx`; summary points to the `.xlsx`; *E agora?* opened the spreadsheet, then the folder |
| R2 | OK: `Relevante` column added to the `.xlsx` (2 rows marked) and saved again by LibreOffice (`--convert-to xlsx`); "Atualizar um projeto" asked "só as relevantes", 2 matters updated; `r1_resultado_final_ATUALIZADO_05_12_2026.xlsx` keeps `Relevante` |
| R3 | OK: authors and procedure of the newest result (the update): output `.csv` and `.xlsx` at the project top; partial and state files in `dados_internos/` |
| R4 | OK: project `r4` with all 16 AC houses of the merged list: 14 from both lists (all up), 1 only in 2026-11 (Acrelândia, up), 1 only in 2023 (Tarauacá, `dns`: down). 196 matters from 3 houses |

Note for the later house-list check (ROADMAP 2g): 15 of 16 AC houses
answer, but only 3 have any matter for `plano diretor`, which supports the
per-house content check (a broad search for recent matters).
