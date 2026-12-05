# Tasks: Work folder, Excel output and a tidy project folder

- **Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md) · **Status:** Approved 2026-12-05
- **Branch:** `spec/2026-12-05-pasta-de-trabalho` (from `main`)

Rules for every task (same as earlier specs):
- A task is done when its tests are written, `pytest` passes offline, `ruff`
  passes and CI is green on the branch.
- One commit per task, at most. Message in Portuguese, starting with the task
  id. No AI co-author trailers. Check pytest's own exit code before
  committing.
- Tick the box here in the same commit.

## Phase A: Foundations

- [x] **T01 Packaged data and updated house list** (FR-9, FR-9a, FR-10; plan §3)
  - `git mv` the examples to `sapyl/dados/exemplos/`; `sapyl/dados/__init__.py`
    with `planilha_casas()` and `exemplos()`; package-data in `pyproject.toml`.
  - `ferramentas/juntar_casas.py` + the user's export; build
    `sapyl/dados/casas_legislativas.xlsx` (union, column `Fonte`).
  - Remove `arquivos_csv/` from git (examples moved; old spreadsheet and
    `palavras_chave.xlsx` deleted from the tree).
  - `test_camadas.py` (new groups), `test_dados.py`,
    `test_dados_repositorio.py` paths; CI `instalacao` job reads the packaged
    spreadsheet from `/tmp`.
- [x] **T02 Excel tables** (FR-14 to FR-17; plan §5)
  - `sapyl/excel.py`: `gravar_xlsx`, `gravar_tabela`, `ler_tabela`,
    `mais_recente`, `caminho_xlsx`; formula-looking values as text.
  - `tabela.salvar_final/ler_final`, `autoria.processar` use it.
  - Tests: `test_excel.py` (round trip, illegal characters, long cells,
    too many rows with a small limit, OSError keeps the CSV, newest file),
    `test_autoria.py` (`.xlsx` input and output).
- [x] **T03 Work folder module** (FR-1 to FR-6; plan §4)
  - `sapyl/pasta.py`; autouse fixture `SAPYL_CONFIG`/no `SAPYL_PASTA`.
  - Tests: `test_pasta.py` (resolution order, old layout, saved/broken/missing
    preference, Documents folder per OS, preparing idempotent, template
    sheets, `abrir` per OS and failure).
- [x] **T04 Project folder** (FR-19 to FR-21; plan §6)
  - `Projeto.internos`, old-layout detection, `logs`, `final_xlsx`,
    `resultado`; `registro.configurar(projeto.internos, …)`; situacao and
    dates; authors' internal files.
  - Tests: `test_projeto.py` (both layouts, fixture `projeto_fase1`),
    `test_compat_fase1.py` still green.

## Phase B: Interface

- [x] **T05 Start, main menu and work folder screens** (FR-1, FR-2, FR-7, FR-8; plan §7.1, §7.4)
  - `main(raiz=None)`, `pasta.de(raiz)` in every flow, history and error
    logs in the work folder, title line, "Pasta de trabalho" option,
    `entrada.escolher_pasta_de_trabalho`; messages and `ajuda.texto(pt)`.
  - Tests: `test_principal.py`, `test_entrada.py`.
- [x] **T06 Keyword step** (FR-11 to FR-13; plan §7.2)
  - `entrada.escolher_palavras`; `fluxo_novo`; `origem_palavras`;
    resume warning; `tests/apoio.roteiro`.
  - Tests: each option, typed keywords with `← Voltar`, invalid file,
    open-and-reread with a fake opener.
- [x] **T07 After a run and reading the `.xlsx`** (FR-17, FR-18, FR-22, FR-23; plan §7.3)
  - Summary points to the `.xlsx`; *E agora?*; update mode and authors read
    the newest result.
  - Tests: helper with each option and a fake opener; update from an edited
    `.xlsx` keeps the `Relevante` column.

## Phase C: End to end, docs and validation

- [x] **T08 End to end in a new-layout folder** (spec §7)
  - `test_principal.py::test_ponta_a_ponta_na_pasta_nova` (reuses its `SaplFalso` fixture): typed keywords → `.xlsx` →
    update from an edited `.xlsx` → authors.
- [ ] **T09 Docs, ROADMAP and version** (plan §8)
  - README, `docs/index.html`, `tech-stack.md`, ROADMAP, `LEIA-ME.txt`
    text, version 0.5.0.
- [ ] **T10 Validation** ([validation.md](validation.md))
