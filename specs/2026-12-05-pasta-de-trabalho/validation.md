# Validation: Work folder, Excel output and a tidy project folder

- **Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md) · **Tasks:** [tasks.md](tasks.md)
- **Status:** Planned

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

To be filled during validation.
