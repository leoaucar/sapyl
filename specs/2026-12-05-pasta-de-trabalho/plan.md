# Plan: Work folder, Excel output and a tidy project folder

- **Spec:** [spec.md](spec.md) · **Status:** Approved 2026-12-05
- **Branch:** `spec/2026-12-05-pasta-de-trabalho` (from `main`)
- **Version at the end:** 0.5.0

## 1. Approach in one paragraph

A new `sapyl/pasta.py` knows **where things are**: it resolves the work
folder (argument, `SAPYL_PASTA`, old layout in the current folder, saved
preference, first run), knows its layout (new or `arquivos_csv/`), prepares
it (template spreadsheet, `LEIA-ME.txt`, examples) and opens files with the
system's program. Every function in `interface/principal.py` that took `raiz`
keeps the parameter but turns it into a `PastaDeTrabalho` with
`pasta.de(raiz)`, so a plain path still works (old tests, scripts) and its
layout is detected. Data that used to live in `arquivos_csv/` ships in
`sapyl/dados/`. A small `sapyl/excel.py` writes and reads `.xlsx` tables, low
enough in the layers for `autoria` and `tabela` to use it. `Projeto` gets an
`internos` folder (`dados_internos/` for new projects, the project folder
itself for old ones), and every internal path goes through it. The interface
adds the first-run screen, the "Pasta de trabalho" menu option, the keyword
step and the *E agora?* question.

## 2. Findings used by this plan (2026-12-05)

- `arquivos_csv/` is reached from four places: `principal._pasta_csv`
  (house spreadsheet, tested house table, keyword file), the default
  arguments of `palavras.importar_palavras/ler_palavras`, and messages in
  `palavras.py`, `casas.py`, `interface/ajuda.py`. The request history is
  `raiz/.sapl_historico.json`; unexpected-error logs go to `raiz`.
- The code reads only the `UF` and `URL do serviço` columns of the house
  spreadsheet (no other column is used anywhere).
- `Projeto` already centralises every project path (`casas`, `paginas`,
  `links`, `materias`, `estado`, `final`, `cache`, `config`, `downloads`);
  logs are `registro.caminho_do_log(pasta, …)` → `<pasta>/logs/`, and
  `projeto._datas_dos_logs`/`atualizado_em` read `pasta/logs`.
- `autoria.arquivos_de_saida(entrada)` puts output, partial and state next to
  the input; `autoria.processar` reads the input with `pd.read_csv`.
- Layers (`tests/test_camadas.py`): `autoria` is below `tabela`, so the Excel
  writer cannot live in `tabela`.
- Tests build an **old-layout** work folder (`conftest.projeto_tmp` creates
  `arquivos_csv/`), so most existing tests keep passing through G7 without
  changes; new tests use a new-layout folder.
- Interactive vs numbered prompts: `isinstance(perguntas, PerguntasMenu)`.
  Tests always use `PerguntasTexto`.
- New house list (user's file `170736 2026 10 11.xlsx`, sheet
  `Servico-2026-11-06`): columns `casa_legislativa__nome, UF,
  tipo_servico__nome, url`; 1,163 SAPL rows plus one blank row
  (`,2024-02-20`); all URLs `https://`; two not under `.leg.br`.

## 3. Layout changes

### 3.1 Files

```
sapyl/
  dados/
    __init__.py               # planilha_casas(), exemplos() -> Path (files next to the module)
    casas_legislativas.xlsx   # merged list (§3.2)
    exemplos/exemplo_palavras_chave.csv, exemplo_palavras_chave_educacao.csv
  pasta.py                    # work folder, user settings, opening files (layer: projeto)
  excel.py                    # gravar_xlsx, ler_tabela (layer: cliente_http/estado)
arquivos_csv/                 # removed from git (git mv to sapyl/dados/)
specs/2026-12-05-pasta-de-trabalho/ferramentas/
  juntar_casas.py             # builds sapyl/dados/casas_legislativas.xlsx
  servicos_interlegis_2026-11-06.xlsx   # the user's export, as received
```

`pyproject.toml`: `[tool.setuptools.package-data] sapyl = ["dados/*.xlsx",
"dados/exemplos/*.csv"]`. `sapyl/dados/__init__.py` returns
`Path(__file__).parent / …`, which works for an installed wheel and for a
PyInstaller build (Phase 2e collects the package data). Spec FR-9 says
`importlib.resources`; this is the same files located by the module path,
simpler and testable (decision D1).

Layers: `dados` and `excel` join the second group (`cliente_http`,
`estado`); `pasta` joins `projeto`.

### 3.2 House list (FR-9a)

`ferramentas/juntar_casas.py` (run once, output committed):
- key = URL lower-cased, stripped, without trailing `/`;
- new list (Fonte `2026-11`): `Casa Legislativa` ← `casa_legislativa__nome`,
  `UF`, `URL do serviço` ← `url`; rows without URL or UF dropped; only
  `tipo_servico__nome == 'SAPL'`;
- old list (Fonte `2023`): its columns `Casa Legislativa, Município, UF,
  URL do serviço`;
- in both: new name/URL, old `Município`, Fonte `2023 e 2026-11`;
- order: by `UF`, then the new list's order, then old-only rows; written
  with `excel.gravar_xlsx`.
- The script prints the counts; the test `test_dados.py` checks the file has
  no duplicate keys, every row has UF and URL, and the `Fonte` counts.

## 4. Work folder (`sapyl/pasta.py`)

```python
@dataclass(frozen=True)
class PastaDeTrabalho:
    raiz: Path
    antiga: bool            # tem arquivos_csv/
    origem: str             # 'argumento' | 'ambiente' | 'atual' | 'salva' | 'escolhida'
    # propriedades: entradas (raiz ou raiz/arquivos_csv), internos (raiz/dados_internos ou raiz),
    # planilha_casas (raiz/[arquivos_csv/]casas_legislativas.xlsx se existir, senão dados.planilha_casas()),
    # tabela_casas (internos/casas_resultado.csv; antiga: arquivos_csv/casas_resultado.csv),
    # historico (internos/.sapl_historico.json; antiga: raiz/.sapl_historico.json),
    # palavras_xlsx (entradas/palavras_chave.xlsx), pode_trocar (origem in salva/escolhida)

def de(raiz: str | Path | PastaDeTrabalho, origem='argumento') -> PastaDeTrabalho
def pasta_de_configuracao(ambiente=os.environ, sistema=sys.platform) -> Path
def ler_preferencia() -> Path | None          # broken file -> None (DEBUG log)
def salvar_preferencia(raiz: Path) -> None
def pasta_documentos(sistema=..., casa=Path.home()) -> Path   # FR-4 (Windows: SHGetFolderPathW CSIDL_PERSONAL via ctypes, fallback ~/Documents)
def pasta_padrao() -> Path                    # pasta_documentos() / 'SAPyL'
def resolver(raiz=None, ambiente=os.environ, atual=Path.cwd()) -> PastaDeTrabalho | None
    # FR-1 steps 1–4; None = first run (the interface asks)
def preparar(pasta: PastaDeTrabalho) -> None  # FR-5; idempotent; nothing for the old layout
def criar_modelo_palavras(caminho: Path) -> None  # sheets Palavras / Exemplos
def abrir(caminho: Path, sistema=sys.platform, executar=subprocess.Popen) -> bool  # FR-23
```

`resolver` never asks; the first-run screen and "Pasta de trabalho" menu are
in `interface/entrada.py` (`escolher_pasta_de_trabalho(perguntas, atual)`),
which calls `salvar_preferencia` and `preparar`.

Tests never touch the real settings folder: an autouse fixture in
`conftest.py` sets `SAPYL_CONFIG` to a `tmp_path` folder and removes
`SAPYL_PASTA` (NFR-3).

## 5. Excel (`sapyl/excel.py`)

```python
LIMITE_CELULA = 32_767; LIMITE_LINHAS = 1_048_576
def gravar_xlsx(tabela: pd.DataFrame, caminho: Path) -> str | None
    # write_only openpyxl workbook to <caminho>.part, then os.replace; bold, frozen header;
    # widths from the first 200 rows (max 60); ILLEGAL_CHARACTERS_RE removed; cells cut with
    # ' […]'; returns a warning text (cut cells, too many rows, OSError) or None
def caminho_xlsx(csv: Path) -> Path
def gravar_tabela(tabela, csv: Path) -> str | None   # CSV first (as today), then the .xlsx
def ler_tabela(caminho: Path) -> pd.DataFrame        # .csv or .xlsx, all text, '' for empty
def mais_recente(csv: Path) -> Path | None           # newest existing of csv / its .xlsx (FR-17)
```

Callers: `tabela.salvar_final` → `gravar_tabela` (returns the warning, logged
by the interface as WARNING); `tabela.ler_final` → `ler_tabela`;
`autoria.processar` reads with `ler_tabela` and writes with `gravar_tabela`;
`principal._linhas_do_csv` → `ler_tabela`.

## 6. Project folder (`sapyl/projeto.py`)

- `Projeto.__init__`: `self.internos = pasta / 'dados_internos'` unless the
  project is old: the folder exists, has no `dados_internos/`, and has any of
  `config.json`, `cache.json`, `casas_resultado.csv`, `logs/`, or a
  `<nome>_*.csv` file → `self.internos = self.pasta` (FR-20).
- Internal paths (`casas`, `cru`, `paginas`, `links`, `materias`, `estado`,
  `cache`, `config`, new `logs`) use `internos`; `final`, `final_xlsx`,
  `downloads` stay in `pasta`. `criar()` also creates `internos`.
- `_datas_dos_logs` and `atualizado_em` read `internos/logs` and both
  folders.
- `resultado` property: `excel.mais_recente(self.final)`.
- Every `registro.configurar(projeto.pasta, …)` becomes
  `registro.configurar(projeto.internos, …)`.
- `entrada.resultado_mais_recente` also considers `.xlsx` files;
  `escolher_projeto(so_com_resultado=True)` accepts a project with only the
  `.xlsx`.
- Authors: `autoria.arquivos_de_saida(entrada, internos=None)`; with a
  project, partial and state go to `projeto.internos` (FR-21). The output
  name is `<stem>_autoria_tramitacao` whatever the input extension. An old
  state/partial file next to the input is still used if present (so an
  interrupted v0.4.0 authors run resumes).

## 7. Interface

### 7.1 Start and main menu (FR-1, FR-2, FR-7, FR-8)

- `main(entrada, cliente, raiz=None)`: `pasta = pasta.resolver(raiz)`; if
  None, `entrada.escolher_pasta_de_trabalho(perguntas, Path.cwd())`
  (None = exit 0). Then `pasta.preparar(pt)`. The client's history file is
  `pt.historico`.
- `BOAS_VINDAS` plus `Pasta de trabalho: <path>` (and `(formato antigo:
  arquivos_csv/)`).
- `OPCOES_MODO` gets `Opcao('Pasta de trabalho', 'pasta')` before *Ajuda*.
  The option shows the path and offers *Abrir a pasta*, *Usar outra pasta*
  (when `pt.pode_trocar`), *← Voltar*. Changing replaces the `pt` used by
  the menu loop.
- All flow functions keep their `raiz` parameter and start with
  `pt = pasta.de(raiz)`; `_pasta_csv` disappears.

### 7.2 Keyword step (FR-11 to FR-13)

`entrada.escolher_palavras(pt, perguntas, abrir) -> tuple[list[str], str]`
(lines and origin), raising `Voltar` from its first question. Uses
`palavras.ler_palavras(pt.entradas)` inside a `try` to build the options; the
`EntradaInvalida` text is shown above them. Typed keywords:
`perguntas.texto('Busca N (Enter vazio para terminar)', validar, voltar=True)`
in a loop; the first must not be empty. Open: `pasta.criar_modelo_palavras`
if missing, `abrir(...)`, a text prompt "Preencha, salve e feche a planilha;
depois aperte Enter" and read again.

`fluxo_novo` calls it first (before the name; `Voltar` → menu), then shows
the list and continues as today. The house spreadsheet is checked before the
keyword step, as today. `configuracao_nova` stores `origem_palavras`.
`avisar_palavras_mudadas` skips `digitadas`.

### 7.3 After a run (FR-18, FR-22, FR-23)

- `registro.resumo(..., caminho_final)` receives the `.xlsx` path when it
  was written (else the CSV). `registro.proximos_passos` text unchanged
  otherwise.
- `_menu`: when a flow returns a summary, after the authors offer, if
  `isinstance(perguntas, PerguntasMenu)`: `depois_da_execucao(perguntas,
  contexto, abrir)` → `'menu'` continues the loop, `'sair'` returns 0. In
  numbered mode: return 0 as today. `Contexto.resultado` already holds the
  final path and the project.
- Update mode reads `excel.mais_recente(base.final)`; authors from a project
  reads `resultado_mais_recente` (now including `.xlsx`).

### 7.4 Messages

- `palavras.LEIA_O_README` and the "not found" messages no longer say "rode
  o sapyl na pasta que tem arquivos_csv/"; they name the folder searched and
  the examples in `exemplos/`.
- `ajuda.TEXTO` → `ajuda.texto(pt)`: work folder, keyword spreadsheet in it,
  results `.xlsx`, internal files in `dados_internos/`.

## 8. Documentation, version, ROADMAP

- README: "Pasta de trabalho" replaces "Preparando os arquivos de entrada"
  (where it is, what is in it, typing keywords, the Excel file, moving old
  projects: copy `<nome>_proj/` folders into the work folder); "Como usar"
  no longer asks to `cd` into the repository. Site `docs/index.html` the
  same. Installation itself is unchanged here (Phase 2d).
- `tech-stack.md`: `sapyl/dados`, user settings folder, `excel.py`.
- ROADMAP: the easy-install sequence (2c this spec → 2d one-command install
  → 2e executables → 2f Windows/macOS check → 2g remaining workflow items),
  plus "check both house lists against the real sites" in 2g.
- `sapyl/__init__.py` → `0.5.0`.

## 9. Testing (spec §7)

New: `test_pasta.py`, `test_excel.py`, `test_dados.py` (packaged files,
house list counts). Changed: `test_projeto.py` (both layouts),
`test_principal.py` (keyword step, typed keywords, missing keyword file no
longer exits 2, *E agora?* helper, "Pasta de trabalho" option),
`test_autoria.py` (`.xlsx` input, internal files), `test_dados_repositorio.py`
(paths under `sapyl/dados/`, `arquivos_csv/` not in git), `test_palavras.py`
(messages), `tests/apoio.roteiro` (keyword choice, default "use the
spreadsheet"). End to end in `test_ponta_a_ponta.py`: new-layout folder,
typed keywords, `.xlsx` result, update from an edited `.xlsx`.

## 10. Implementation order

T01 packaged data and house list → T02 `excel.py` → T03 `pasta.py` →
T04 project layout → T05 start, menu and work folder screens → T06 keyword
step → T07 after a run and reading `.xlsx` → T08 end to end → T09 docs,
ROADMAP, version → T10 validation.

## 11. Risks

- **Excel open on Windows** blocks writing the `.xlsx`: handled by writing
  the CSV first and a warning (FR-16).
- **Big tables:** write-only mode keeps memory flat; NFR-2 measured in
  validation.
- **Typed text in Excel cells** that looks like a formula (`=…`): written as
  strings by openpyxl only if the cell type is forced; `gravar_xlsx` writes
  values starting with `=`, `+`, `-`, `@` as text (`data_type='s'`) so a
  scraped ementa never becomes a formula (CSV/formula injection).
- **Old clone without untracked files** loses `arquivos_csv/` after
  `git pull` and switches to the new layout; its `*_proj/` folders are
  offered by "Usar a pasta atual" on the first-run screen (FR-2) and the
  README explains it.
- **`xdg-open` missing** (servers, WSL): `abrir` returns False and the path
  is printed.

## 12. Decisions taken in this plan (for review)

- D1. Packaged files found through `Path(__file__)` in `sapyl/dados`, not
  `importlib.resources.as_file` (same result for wheels and PyInstaller).
- D2. Internal folder name `dados_internos/` for both the work folder and
  projects (Portuguese, self-explanatory, visible on Windows).
- D3. The `.xlsx` is written in addition to the CSV, never instead.
- D4. *E agora?* only in the arrow-key mode, so scripts and tests keep
  ending after the summary.
- D5. The user settings file is a small JSON in the OS settings folder, with
  no new dependency (no `platformdirs`).
