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
   researchers, conventions).
2. `specs/tech-stack.md`: language, dependencies, layout.
3. `ROADMAP.md`: diagnosis, phase order and what is next.
4. The most recent `specs/<yyyy-mm-dd>-<slug>/` folder.

## How work is done: spec-driven

- Every change lives in `specs/<yyyy-mm-dd>-<slug>/` with `spec.md` →
  `plan.md` → `tasks.md` → `validation.md`, written in that order. Do not
  implement ahead of the approved document.
- Decisions that belong to the maintainer (scope, naming, user-facing
  behaviour, anything outward-facing) are asked, not guessed.
- Git: commit spec + plan to `main` once the plan is finished; implement on a
  new branch `spec/<yyyy-mm-dd>-<slug>`; merge into `main` only after
  validation passes. One commit per task, message in Portuguese starting with
  the task id.
- **No AI co-author or attribution trailers in commits.**

## Language

- Code identifiers, comments, user-facing messages, README and ROADMAP:
  **Portuguese**.
- Specs (`specs/`) and this file: **English**.

## Setup and commands

```bash
python -m venv .venv            # or: uv venv .venv --python 3.12
.venv/bin/pip install -e ".[dev]"

.venv/bin/sapyl                 # the program (also: python -m sapyl, python programa.py)
.venv/bin/python -m pytest      # offline test suite with coverage
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```

CI (`.github/workflows/tests.yml`) runs Python 3.10 with pandas 2 and 3.12
with pandas 3, plus a clean-install job. When piping `pytest` into another
command, check pytest's own exit code.

## Code rules enforced by tests

- **Layers** (`tests/test_camadas.py`): a module imports only from its own
  layer or the ones below. Bottom to top:
  `registro/colunas/padroes` → `cliente_http/estado/dados/excel` →
  `casas/palavras/links` → `busca/materias/autoria` → `tabela/downloads` →
  `projeto/execucao/pasta` → `interface`.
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
- Push, merge, tag or run against real SAPL sites without the maintainer's
  go-ahead.
