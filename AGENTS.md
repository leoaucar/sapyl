# AGENTS.md

Guidance for AI coding agents (and new contributors) working in this
repository. Tool-specific files (e.g. `CLAUDE.md`) are kept out of git; this
file is the shared, tool-neutral version.

## What this is

**SAPyL** scrapes legislative matters (*matérias*) from Brazilian legislative
houses that run **SAPL** (Interlegis). It searches keywords on each house's
SAPL site, scrapes each matter found and writes a spreadsheet (CSV and
`.xlsx`); optionally it downloads the PDFs. The users are **researchers, not
developers**: they answer menus in a terminal and open the result in Excel or
LibreOffice. Making the program easy to install and use for them is a main
goal (see `ROADMAP.md`).

## Read first

1. `specs/constitution.md`: non-negotiable principles (no silent data loss,
   respect the servers, resumable runs, offline tests, usable by
   researchers, observable runs, conventions, installable and usable without
   a terminal background), how it is amended, and the change tracks.
2. `specs/tech-stack.md`: language, dependencies, layout.
3. `ROADMAP.md`: diagnosis, phase order and what is next.
4. The most recent `specs/<yyyy-mm-dd>-<slug>/` folder.
5. `specs/release-process.md` and `CHANGELOG.md` before preparing a release.

## How work is done: three tracks

Every change follows one track (constitution §10). When in doubt, take the
heavier one.

- **Full spec** (new or changed behaviour, new dependency, packaging, CI,
  data formats, the site's scripts, a MINOR/MAJOR amendment):
  `specs/<yyyy-mm-dd>-<slug>/` with `spec.md` → `plan.md` → `tasks.md` →
  `validation.md`, written in that order; do not implement ahead of the
  approved document. Commit spec + plan to `main` once the plan is
  finished; implement on branch `spec/<yyyy-mm-dd>-<slug>`, one commit per
  task (message in Portuguese, starting with the task id); merge into
  `main` only after validation passes.
- **Fix** (a bug: behaviour that contradicts an approved spec or the README,
  no new behaviour): branch `fix/<slug>`; first a test that fails because
  of the bug; commit `Correção: …`; a check in the conditions where the bug
  showed when it needs the real sites or a terminal; merge commit
  `Merge: correção …`; a line in `CHANGELOG.md` under `[Não lançado]`.
- **Light** (documentation only, or a constitution PATCH): directly on
  `main`. Nothing under `sapyl/`, `tests/`, `.github/`, `docs/*.js` or
  `pyproject.toml` changes, except comments and docstrings.

In every track: tests and lint pass before a commit; decisions that belong
to the maintainer (scope, naming, user-facing behaviour, anything
outward-facing) are asked, not guessed. **No AI co-author or attribution
trailers in commits.**

### Constitution amendments

Only the maintainer approves them. MAJOR = a principle removed or weakened,
MINOR = a principle added or a rule widened, PATCH = wording or facts. Update
the header and add a row to the amendment log (`tests/test_governanca.py`
checks they match).

### Keeping documents in sync

The same facts live in several files. When the constitution, the workflow,
the layers, the limits or the phase order change, update in the same change:
this file, `specs/tech-stack.md`, `ROADMAP.md` and any tool-specific agent
file the maintainer keeps outside git (e.g. `CLAUDE.md`).
`tests/test_governanca.py` checks the layer list below against
`tests/test_camadas.py`.

### Releases

Follow `specs/release-process.md`: SemVer in `0.x` (MINOR per merged spec
with user-visible changes, PATCH for fixes, no release for docs-only
changes); the version lives only in `sapyl/__init__.py`; bump it together
with a dated `CHANGELOG.md` section (Portuguese) in the last commit before
the merge; then annotated tag `vX.Y.Z` and a GitHub Release with the
changelog section as notes.

## Language

- Code identifiers, comments, user-facing messages, README, ROADMAP and
  CHANGELOG: **Portuguese**.
- Specs, the constitution, the release process (`specs/`) and this file:
  **English**.

## Setup and commands

Researchers install the published package with uv (README "Instalação"):
`uv tool install --python 3.12 sapyl`, updated with `uv tool upgrade sapyl`.
To work on the code:

```bash
python -m venv .venv            # or: uv venv .venv --python 3.12
.venv/bin/pip install -e ".[dev]"

.venv/bin/sapyl                 # the program (also: python -m sapyl, python programa.py)
.venv/bin/python -m pytest      # offline test suite with coverage
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```

CI (`.github/workflows/tests.yml`) runs Python 3.10 with pandas 2 and 3.12
with pandas 3, a clean pip install job and `instalacao-uv`, which runs the
README's uv install commands on Windows, macOS and Linux (the commands live
once in `tests/test_documentacao_instalacao.py`). `publicar.yml` publishes a
GitHub Release to PyPI (Trusted Publishing) and, run by hand, a `.devN`
rehearsal to TestPyPI. When piping `pytest` into another
command, check pytest's own exit code.

## Code rules enforced by tests

- **Layers** (`tests/test_camadas.py`): a module imports only from its own
  layer or the ones below. Bottom to top:
  `registro/colunas/padroes` → `cliente_http/estado/dados/excel` →
  `casas/palavras/links` → `busca/materias/autoria` → `tabela/downloads` →
  `projeto/execucao/pasta/versao_nova` → `interface`.
- **All network traffic** goes through `sapyl.cliente_http.ClienteSAPL`
  (`tests/test_sem_requests_direto.py`). It enforces the per-site limit, the
  per-server ceiling, `Retry-After` and retries.
- **Public functions** need type hints and docstrings
  (`tests/test_tipagem.py`).
- **Tests are offline**: the network is blocked in `tests/conftest.py`. Use
  the fakes in `tests/apoio.py` (`SessaoFalsa`, `RelogioFalso`, `SaplFalso`,
  `roteiro`) and the saved pages in `tests/fixtures/`. Real-site checks
  belong to a spec's validation, run only with the maintainer's agreement.

## SAPL constraints (do not break these)

- Each SAPL site allows **35 requests per minute**; beyond that it answers
  `HTTP 429` with `Retry-After: 60`. PDFs are on the same host and count.
  Several sites can share one server; the program limits each server too.
- Search pagination ends with `404`; an empty search is a `200` page
  ("Foram encontrados 0 registros").
- API URLs must end with `/` (otherwise a redirect). API responses include
  staff `ip`/`user` fields: never store them.
- A failed request is never written as data (constitution §1).

## Where things are

- `sapyl/interface/`: menus, flows, live progress (`questionary` + `rich`).
- `sapyl/pasta.py`: the work folder (where inputs, projects and internal
  files live) and the user settings file.
- `sapyl/versao_nova.py`: the new-version notice (PyPI at most once a day,
  in the background; never contacted in numbered mode or in tests).
- `sapyl/projeto.py`: every path of a project folder (`<nome>_proj/`).
- `sapyl/estado.py`: append-only state file that makes runs resumable.
- `sapyl/colunas.py`: single source of truth for output columns.
- `sapyl/dados/`: packaged house list and keyword examples.
- `docs/`: the project website (GitHub Pages), plain HTML/CSS/JS.

## Do not

- Commit generated data (`*_proj/`, logs, `.sapl_historico.json`, PDFs) or
  tool-specific agent files (`CLAUDE.md`, `.claude/`).
- Put partner logos (`Visual_Identity/parceiros/`) on the site before each
  organisation approves.
- Push, merge, tag, upload to TestPyPI/PyPI or run against real SAPL sites
  without the maintainer's go-ahead.
