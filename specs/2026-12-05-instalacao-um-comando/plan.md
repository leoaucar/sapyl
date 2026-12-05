# Plan: One-command install (PyPI + uv)

- **Spec:** [spec.md](spec.md) · **Status:** Approved 2026-12-05
- **Branch:** `spec/2026-12-05-instalacao-um-comando` (from `main`)
- **Version at the end:** 0.6.0

## 1. Approach in one paragraph

The package is already buildable and installable from any folder (v0.5.0);
this plan makes it **publishable** and **documented** for uv. `pyproject.toml`
gets PyPI metadata and a `MANIFEST.in` that keeps the sdist small; the README
gets absolute links so it can be the PyPI page. A new workflow
`publicar.yml` builds, checks and uploads with Trusted Publishing: to PyPI
when a GitHub Release is published, to TestPyPI (with a `.devN` version) when
run by hand. `tests.yml` gets a job that runs the documented uv commands on
Windows, macOS and Linux. A small module `sapyl/versao_nova.py` reads the
latest version from PyPI through `ClienteSAPL` at most once a day, in a
background thread, and the interface shows one line in the menu header and
an on/off option in "Ajuda". README, site, release process, tech-stack,
AGENTS.md and ROADMAP move to the uv path.

## 2. Findings used by this plan (2026-12-05)

- `uv build` of `main` gives `sapyl-0.5.0-py3-none-any.whl` (178 kB, 38
  files, data included) and an sdist of 259 kB that **includes `tests/*.py`
  but not `tests/fixtures/`** (setuptools' default), so the shipped tests
  cannot run. `MANIFEST.in` with `prune tests` etc. fixes it (FR-3).
- `uv tool install --python 3.12 <wheel>` (uv 0.13.5, run in the
  scratchpad with `UV_TOOL_DIR`/`UV_TOOL_BIN_DIR`) creates the environment
  `<tool dir>/sapyl/` with **`uv-receipt.toml`** in `sys.prefix`, records
  `python = "3.12"` in it (so `uv tool upgrade` keeps the pin), installs the
  `sapyl` executable in the bin dir and warns when that dir is not on
  `PATH` (`uv tool update-shell`). `sapyl --version` works from there.
  → install detection = `Path(sys.prefix, 'uv-receipt.toml').exists()`.
- README links to repository files: `AUTHORS.md` (5×), `ROADMAP.md` (2×),
  `AGENTS.md`, `CHANGELOG.md`; in-page anchors (`#como-usar`, …). The badge
  is already absolute.
- `ClienteSAPL.get(url, timeout=…, max_tentativas=…, avisar=False)` never
  raises on network errors and returns `Resposta(ok, status, json())`; its
  `User-Agent` is `SAPyL/<versão> (pesquisa; +https://github.com/leoaucar/sapyl)`
  (NFR-6). With `historico=None` nothing is written to disk.
- `pasta.salvar_preferencia` keeps other keys of the settings `config.json`
  (reads, updates one key, atomic write), so `avisar_versao_nova` can live
  there with a sibling helper.
- `conftest.configuracoes_isoladas` (autouse) already isolates
  `SAPYL_CONFIG` and removes `SAPYL_PASTA`; it will also remove
  `SAPYL_SEM_AVISO`.
- `main()` prints `BOAS_VINDAS`, resolves the work folder, then
  `perguntas.mostrar(pt.descricao())`; arrow-key vs numbered mode is
  `isinstance(perguntas, PerguntasMenu)`; "Ajuda" is
  `perguntas.mostrar(ajuda.texto(raiz))` in `_menu`.
- No YAML library is a dependency; workflow checks in tests are text
  checks (as `test_governanca.py` does for Markdown).
- PyPI rejects re-uploading a file name that existed, even after deletion,
  so the TestPyPI rehearsal uses `.dev<run number>` versions.

## 3. Packaging (FR-1 to FR-3)

`pyproject.toml`:

```toml
keywords = ["sapl", "interlegis", "legislativo", "câmaras municipais", "raspador"]
classifiers = [
    "Development Status :: 4 - Beta",
    "Environment :: Console",
    "Intended Audience :: Science/Research",
    "Natural Language :: Portuguese (Brazilian)",
    "Operating System :: OS Independent",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.10", … "3.14",
    "Topic :: Scientific/Engineering :: Information Analysis",
    "Topic :: Sociology",
]
[project.urls]
Pagina, Repositorio (as today), Mudancas = ".../blob/main/CHANGELOG.md",
Problemas = ".../issues"
```

`MANIFEST.in`: `include AUTHORS.md CHANGELOG.md`; `prune tests`,
`prune specs`, `prune docs`, `prune Visual_Identity`, `global-exclude
*.py[cod]`. Remove the stale comment on `[project.scripts]` ("passa a
funcionar quando… T06").

README: the nine repository-file links become
`https://github.com/leoaucar/sapyl/blob/main/<file>`.

Test `tests/test_pacote.py` (new, decision D3): reads `pyproject.toml` as
text (classifiers, URLs, `requires-python`; no `tomllib`, which 3.10 lacks),
checks the `MANIFEST.in` lines, and checks with a regex that README links
to repository files are absolute. The built files themselves are checked in
CI (`twine check --strict`, and the sdist listing has no `tests/`).

## 4. Publishing workflow (FR-4 to FR-6)

`.github/workflows/publicar.yml`:

```yaml
name: publicar
on:
  release: {types: [published]}
  workflow_dispatch:
    inputs:
      destino: {type: choice, options: [testpypi], default: testpypi}
permissions: {contents: read}
jobs:
  construir:            # no id-token
    runs-on: ubuntu-latest
    steps:
      - checkout; astral-sh/setup-uv (pinned major)
      - name: Conferir a versão com a tag            # only on release
        if: github.event_name == 'release'
        run: test "${GITHUB_REF_NAME}" = "v$(python -c 'import re,pathlib;print(re.search(…))')"
      - name: Versão de ensaio para o TestPyPI       # only on dispatch
        if: github.event_name == 'workflow_dispatch'
        run: sed -i "s/^__version__ = '\(.*\)'/__version__ = '\1.dev${GITHUB_RUN_NUMBER}'/" sapyl/__init__.py
      - run: uv build
      - run: uvx twine check --strict dist/*
      - name: A sdist não leva tests/, specs/, docs/
        run: "! tar tzf dist/*.tar.gz | grep -E '/(tests|specs|docs)/'"
      - name: Instalar como no README
        run: uv tool install --python 3.12 dist/*.whl && sapyl --version
      - actions/upload-artifact (dist/)
  pypi:
    if: github.event_name == 'release'
    needs: construir
    environment: {name: pypi, url: https://pypi.org/p/sapyl}
    permissions: {id-token: write}
    steps: [download-artifact, pypa/gh-action-pypi-publish@release/v1]
  testpypi:
    if: github.event_name == 'workflow_dispatch'
    needs: construir
    environment: {name: testpypi, url: https://test.pypi.org/p/sapyl}
    permissions: {id-token: write}
    steps: [download-artifact, pypa/gh-action-pypi-publish@release/v1 with repository-url: https://test.pypi.org/legacy/]
```

Action versions are the current majors at implementation time, checked on
their repositories (not from memory).

**Maintainer steps** (outward-facing, done by the maintainer with their
accounts, listed in `validation.md`): on pypi.org and test.pypi.org, add a
*pending publisher* (owner `leoaucar`, repository `sapyl`, workflow
`publicar.yml`, environment `pypi` / `testpypi`); on GitHub, create the two
environments, with the maintainer as required reviewer for `pypi`
(recommended).

`release-process.md` step 6 becomes concrete: creating the GitHub Release
(step 5) starts `publicar`; approve the `pypi` environment; check
`https://pypi.org/project/sapyl/X.Y.Z/` and `uv tool install --python 3.12
sapyl==X.Y.Z` in a clean environment; if the upload failed before PyPI
accepted the files, fix on a fix branch and re-run the workflow; never
re-use a version. The executables line stays for Phase 2e.

## 5. CI job for the documented install (FR-8)

`tests.yml`, new job `instalacao-uv`, matrix `os: [ubuntu-latest,
windows-latest, macos-latest]`:

1. checkout; install uv **with the official script** (bash: `curl -LsSf
   https://astral.sh/uv/install.sh | sh`; Windows: `powershell
   -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 |
   iex"`), adds its bin dir to `GITHUB_PATH` (what "reopen the terminal"
   does for a person);
2. `uv build --wheel`;
3. `uv tool install --python 3.12 <wheel>`; `uv tool update-shell` is not
   needed in CI (bin dir added to `GITHUB_PATH`);
4. from a temporary folder: `sapyl --version` (must print the version) and
   the tool environment's Python loads the packaged house list (as the pip
   `instalacao` job).

The commands live once in `tests/test_documentacao_instalacao.py` as
constants (`INSTALAR_UV_WINDOWS`, `INSTALAR_UV_UNIX`, `INSTALAR_SAPYL`,
`ATUALIZAR_SAPYL`), and that test checks they appear verbatim in README,
`docs/index.html` and `tests.yml` (spec §8 "docs").

## 6. New-version notice (`sapyl/versao_nova.py`, FR-9 to FR-14)

```python
URL_PYPI = 'https://pypi.org/pypi/sapyl/json'
ARQUIVO = 'versao.json'; CHAVE_AVISO = 'avisar_versao_nova'; ENV_SEM_AVISO = 'SAPYL_SEM_AVISO'
INTERVALO = timedelta(hours=24); TIMEOUT = (3, 3); ESPERA_MAXIMA = 2.0

def numeros(versao: str) -> tuple[int, int, int] | None       # 'X.Y.Z' only, else None
def mais_nova(ultima: str, instalada: str = __version__) -> bool
def aviso_ligado(ambiente=os.environ) -> bool                  # env + settings key (default True)
def ligar_aviso(ligado: bool, ambiente=os.environ) -> None     # writes the key, keeps the others
def ler_cache(ambiente, agora) -> str | None                   # version if checked < 24 h ago
def consultar(cliente: ClienteSAPL | None = None, url=URL_PYPI) -> str | None
    # one GET (max_tentativas=1, timeout=TIMEOUT, avisar=False); None on any failure
def instalado_com_uv(prefixo: Path = Path(sys.prefix)) -> bool
def mensagem(ultima: str, instalada=__version__, com_uv=None) -> str

class Verificacao:          # started in a daemon thread
    def __init__(self, ambiente=os.environ, agora=datetime.now, consultar=consultar,
                 iniciar_thread=True) -> None
        # aviso_ligado? cache fresh → result now; else thread: consultar → save cache
    def resultado(self, ate: float) -> str | None   # waits until monotonic time `ate`; text or None
```

Settings helpers: `pasta.py` gets `ler_configuracoes()` / `gravar_configuracao(chave,
valor)` (generalising the existing read/atomic write; `salvar_preferencia`
uses them), so `versao_nova` does not duplicate JSON handling. `versao.json`
is a separate file (a cache, safe to delete).

Interface (`principal.py`):
- `main()`: right after `abrir_pasta_de_trabalho` returns a folder and only
  if `isinstance(perguntas, PerguntasMenu)`:
  `verificacao = versao_nova.Verificacao()`; `inicio` = `time.monotonic()`
  taken at the top of `main`. Before the first menu question,
  `texto = verificacao.resultado(ate=inicio + ESPERA_MAXIMA)`; if not None,
  `perguntas.mostrar(texto)` after `pt.descricao()`.
- "Ajuda" in arrow-key mode: after the text, `menu_da_ajuda(perguntas)`
  shows `Versão instalada: X.Y.Z · Aviso de versão nova: ligado/desligado`
  and offers *Desligar…*/*Ligar…* (not with `SAPYL_SEM_AVISO`, then a line
  explains it) and *← Voltar*. Numbered mode unchanged.
- `ajuda.TEXTO` gets the "Atualizar" paragraph (FR-14).

Layers: `versao_nova` joins `{'projeto', 'execucao', 'pasta'}` in
`test_camadas.py` and in the AGENTS.md/tech-stack layer lists
(`test_governanca.py` checks the AGENTS.md list).

## 7. Documentation, version, ROADMAP

- README "Instalação" rewritten per FR-15 (uv first; "Instalar pelo código
  (para quem desenvolve)"; switching; `uv tool uninstall`); "Como usar"
  without activation for the uv path; "Testes"/developer sections keep the
  venv commands; "Versões" mentions the notice.
- `docs/index.html` "Instalar" per FR-16: one block per system (Windows /
  macOS e Linux) with the two commands; update and uninstall; a link to the
  README developer section. Hero text: "instala com dois comandos".
- `specs/release-process.md` step 6 (§4); `specs/tech-stack.md`: Packaging
  row (PyPI, Trusted Publishing, `publicar.yml`), CI row (`instalacao-uv`,
  `publicar`), layer list, Planned table without the 2d row; `AGENTS.md`:
  setup (uv for users, venv for developers), CI jobs, layer list;
  `ROADMAP.md` Phase 2d ticked with the version; `CLAUDE.md` (private, not
  committed) the same facts.
- `CHANGELOG.md` `[0.6.0]`: Novidades (PyPI, uv install, notice),
  Mudanças (README/site), what an existing user can do.
- `sapyl/__init__.py` → `0.6.0` in the last commit before the merge.

## 8. Testing (spec §8)

New: `test_versao_nova.py` (comparison, cache fresh/old/broken/future,
consultar with `SessaoFalsa` answers 200/404/500/invalid JSON/missing field
and a network error, uv detection with a fake prefix, messages, opt-out by
env and setting, `Verificacao` with a fake slow `consultar` and a fake
clock → no wait beyond `ate`, answer saved), `test_pacote.py` (§3),
`test_documentacao_instalacao.py` (§5). Changed: `test_principal.py`
(numbered mode never creates a `Verificacao`; header line with a fake
`Verificacao`; arrow-key "Ajuda" toggle via an injected `PerguntasMenu`
fake as in the *E agora?* tests), `test_pasta.py` (settings helpers keep
other keys), `test_instalacao.py` (workflow text checks), `test_camadas.py`,
`conftest.py` (`SAPYL_SEM_AVISO` removed).

## 9. Implementation order

T01 packaging metadata, MANIFEST.in, README links → T02 `publicar.yml` and
workflow tests → T03 CI job `instalacao-uv` and the commands test →
T04 `versao_nova.py` and settings helpers → T05 interface (header line,
Ajuda option, help text) → T06 docs (README, site, release process,
tech-stack, AGENTS.md, ROADMAP) → T07 TestPyPI rehearsal (maintainer
go-ahead) → T08 validation, CHANGELOG and version 0.6.0.

## 10. Risks

- **Name refused on PyPI** (too similar to an existing project) at the
  first upload: the TestPyPI rehearsal shows it only for TestPyPI; the
  pending publisher on PyPI does not reserve the name. If refused, stop and
  ask the maintainer (the name is theirs to choose).
- **uv installer changes its URL or behaviour:** the CI job runs the exact
  documented commands on every push, so a break shows in CI before a
  researcher meets it.
- **`sapyl` not on PATH** after install (shell profile not reloaded, or a
  shell uv does not configure): S3 instructions; uv's own warning names
  `uv tool update-shell`.
- **Corporate/university networks blocking PyPI or astral.sh:** install
  fails visibly; the notice stays silent (FR-12). README points to the
  developer path and, later, executables (2e).
- **Notice thread outliving the menu:** daemon thread, result ignored after
  `ate`; it only writes the cache file (atomic).
- **Python 3.12 pin ageing:** 3.12 is supported until 2028-10; a later spec
  moves the pin with the minimum Python.

## 11. Decisions taken in this plan (for review)

- D1. Notice module named `versao_nova` (not `atualizacao`, which already
  means "Atualizar um projeto" in the interface).
- D2. The check uses a separate `ClienteSAPL` (no history, one attempt)
  instead of `urllib`, so the "all traffic through `ClienteSAPL`" rule needs
  no exception.
- D3. The test suite checks packaging by reading `pyproject.toml`,
  `MANIFEST.in` and README; building and `twine check` happen in CI, where
  `uv` is available (no `build`/`twine` dev dependency).
- D4. TestPyPI rehearsal versions are `X.Y.Z.devN`, made in the CI build
  only; `sapyl/__init__.py` in git always holds the real version.
- D5. The Ajuda on/off option exists only in the arrow-key mode (like
  *E agora?*), so the numbered mode and its tests stay as they are.
- D6. The rehearsal installs the TestPyPI wheel by its file URL, with
  dependencies from PyPI, instead of adding TestPyPI as an index (which
  could pull look-alike dependencies from TestPyPI).
