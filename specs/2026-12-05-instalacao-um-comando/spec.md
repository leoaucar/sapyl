# Spec: One-command install (PyPI + uv)

- **Status:** Approved 2026-12-05
- **Date:** 2026-12-05
- **Covers:** ROADMAP Phase 2d ("Instalar com um comando só"), the second
  step of the easy-install sequence (2c work folder → **2d one-command
  install** → 2e executables → 2f Windows/macOS check).
- **Depends on:** [2026-12-05-pasta-de-trabalho](../2026-12-05-pasta-de-trabalho/spec.md)
  (v0.5.0: `sapyl` works from any folder, data ships in the package) and
  [2026-12-05-governanca](../2026-12-05-governanca/spec.md) (constitution
  1.1.0, release process).
- **Principles:** [constitution](../constitution.md) · **Stack:** [tech-stack](../tech-stack.md)

## 1. Problem

Installing SAPyL today (README "Instalação") asks a researcher who has never
used a terminal to:

- P1. Install **Python and git** separately (on Windows, remember the
  "Add python.exe to PATH" box; on Ubuntu/Debian, `python3-venv`).
- P2. **Clone** the repository, create a **virtual environment** and
  **activate it in every new terminal** (on Windows, often first
  `Set-ExecutionPolicy`, because PowerShell blocks the activation script).
- P3. **Update** with `git pull` + `pip install .`, inside the code folder,
  with the environment active.
- P4. Find out **by themselves** that a new version exists (GitHub Releases,
  the site).

Each of these is a step where the 2026-10-15 test users stopped or needed
help (ROADMAP diagnosis).

## 2. Goals

- G1. SAPyL is **published on PyPI** as `sapyl`, built and uploaded by
  GitHub Actions with **Trusted Publishing** (no token stored anywhere),
  rehearsed first on **TestPyPI**.
- G2. A researcher installs with **two commands**, the same on every
  system except the first one: install `uv` (official script), then
  `uv tool install --python 3.12 sapyl`. `uv` downloads Python itself; no
  git, no virtual environment to create or activate. `sapyl` then works in
  any new terminal.
- G3. Updating is **one command**: `uv tool upgrade sapyl`.
- G4. The program **says when a new version exists**: at most one check a
  day, in the background, silent on failure, with the command to update, and
  a way to turn it off.
- G5. README and the site present this as **the** install path; the git
  path stays, marked for developers and for people who want the code.
- G6. Existing users are not broken: a git/venv install keeps working and
  updating as before; their work folder and projects are untouched when they
  switch to the uv install.

## 3. Non-goals

- Executables, double-click, "press Enter to close" (Phase 2e).
- Checking with a non-technical user on Windows/macOS (Phase 2f). CI runs
  the documented install on Windows, macOS and Linux runners, but the
  interactive use there is checked in 2f.
- Raising the minimum Python (stays `>=3.10`, decided 2026-12-05); conda,
  Homebrew, winget or distribution packages.
- Updating automatically or from inside the program (the program only
  tells; the researcher runs the command).
- Any change to scraping, limits, data formats, the work folder or the
  project layout.

## 4. How this affects the people SAPyL is for (constitution §8)

Before: install Python + git, clone, venv, activate each time, `git pull` to
update. After: copy two commands from the site into a terminal once, then
type `sapyl` in any terminal; one command to update, and the program says
when to run it. A terminal is still needed (until Phase 2e), but the
commands are fewer, the same each time, and no longer depend on the
current folder or an activated environment. On Windows the
`Set-ExecutionPolicy` step disappears (the uv installer runs with
`-ExecutionPolicy ByPass`, and `sapyl.exe` is not a script).

## 5. Users and scenarios

- **S1. New install, Windows.** The researcher opens PowerShell, pastes
  `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`,
  closes and reopens PowerShell, pastes
  `uv tool install --python 3.12 sapyl`, then types `sapyl`: the first-run
  screen of v0.5.0 appears.
- **S2. New install, macOS/Linux.** Same with
  `curl -LsSf https://astral.sh/uv/install.sh | sh` in Terminal.
- **S3. "sapyl" not found.** The researcher did not reopen the terminal (or
  the shell profile was not updated). README and the site say: close and
  open the terminal; if it still fails, run `uv tool update-shell` and open
  it again.
- **S4. New version.** One morning the main menu shows, under the work
  folder line: `Há uma versão nova do SAPyL: 0.7.0 (você tem a 0.6.0). Para
  atualizar, saia do programa e rode: uv tool upgrade sapyl`. The researcher
  exits, runs the command, starts `sapyl` again; the line is gone.
- **S5. Offline or PyPI down.** The researcher starts `sapyl` on a train:
  the menu appears as fast as before, with no notice and no error.
- **S6. Notice off.** In "Ajuda", the researcher chooses "Desligar o aviso
  de versão nova"; the program no longer contacts PyPI. `SAPYL_SEM_AVISO=1`
  does the same for scripts or institutions that block outside access.
- **S7. Existing git user.** A researcher with the v0.5.0 clone and venv
  sees the notice with the git instructions ("na pasta do código, rode
  `git pull` e `pip install .`, ou passe para a instalação com o uv: veja o
  README"). If they switch to uv, `sapyl` finds the same work folder (saved
  in the user settings); an old-layout clone (`arquivos_csv/`) still works
  when `sapyl` is started inside it.

## 6. Functional requirements

### 6.1 Package on PyPI

- FR-1. The distribution name is `sapyl`, built from `pyproject.toml` as
  today. The metadata gets: classifiers (development status, console
  environment, audience Science/Research, Portuguese (Brazilian) natural
  language, OS independent, Python versions 3.10 to 3.14, topics), keywords
  (`sapl`, `interlegis`, `legislativo`, `câmaras municipais`, `raspador`),
  and project URLs for the site, repository, changelog and issues. The
  license stays as an SPDX expression (`AGPL-3.0-only`) with `LICENSE`
  included; no license classifier (PEP 639).
- FR-2. The **README is the PyPI project page**. Links to other repository
  files (`ROADMAP.md`, `AUTHORS.md`, `CHANGELOG.md`, `AGENTS.md`, …) become
  absolute GitHub links, so they work on PyPI too. In-page anchors stay.
  `twine check --strict` passes on the built files.
- FR-3. The **sdist** contains the package, `README.md`, `LICENSE`,
  `AUTHORS.md`, `CHANGELOG.md` and `pyproject.toml`; not `tests/` (which
  need fixtures that are not shipped), `specs/`, `docs/` or
  `Visual_Identity/`. The **wheel** contains the package and its data, as
  today.

### 6.2 Publishing (GitHub Actions, Trusted Publishing)

- FR-4. A workflow `.github/workflows/publicar.yml`:
  - **on a published GitHub Release** (`release: published`): checks that
    the tag is `v` + `sapyl.__version__`, builds sdist and wheel, runs
    `twine check --strict`, installs the wheel with
    `uv tool install --python 3.12` and runs `sapyl --version`, then
    uploads to **PyPI** in the GitHub environment `pypi`;
  - **by hand** (`workflow_dispatch`, input `destino: testpypi`): the same
    build and checks, with the version changed to
    `<__version__>.dev<run number>` in the build only, and the upload to
    **TestPyPI** in the environment `testpypi`. A manual run cannot upload
    to PyPI.
  - Upload with `pypa/gh-action-pypi-publish` using OIDC (`id-token: write`
    only in the upload job); no API token, no secret. Attestations are
    published (the action's default).
- FR-5. Building happens in a job without `id-token` permission; the upload
  job only downloads the built files and uploads them.
- FR-6. The release process (`specs/release-process.md`) gets the PyPI
  step: after the GitHub Release is created, the workflow publishes it;
  the maintainer approves the `pypi` environment (if protection is on) and
  checks the PyPI page and `uv tool install` of the new version. A failed
  upload is fixed and re-run; a version already on PyPI can never be
  re-uploaded (a broken release becomes a new PATCH).

### 6.3 Install and update commands

- FR-7. The documented install is, per system:

  | System | 1. Install uv (once) | 2. Install SAPyL |
  |--------|----------------------|------------------|
  | Windows (PowerShell) | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` | `uv tool install --python 3.12 sapyl` |
  | macOS, Linux (Terminal) | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | `uv tool install --python 3.12 sapyl` |

  Between the two, the terminal is closed and opened again. `--python 3.12`
  makes every install use the Python that CI tests with pandas 3; uv
  downloads it when the machine has no 3.12. Update: `uv tool upgrade sapyl`
  (keeps the Python). Uninstall: `uv tool uninstall sapyl` (the work folder
  is not removed).
- FR-8. CI runs exactly the documented commands on **Windows, macOS and
  Linux** runners against the wheel built from the branch (job
  `instalacao-uv`): install uv with the official script, install the wheel
  with `uv tool install --python 3.12`, run `sapyl --version` and
  `python -m sapyl --version` from the tool environment, load the packaged
  house list. The existing pip `instalacao` job stays (developer path).

### 6.4 New-version notice

- FR-9. **When.** Only in the interactive (arrow-key) mode, once per start,
  if the notice is on (FR-13). In the numbered mode (no terminal, tests,
  scripts), with `--version`, and in `python -m sapyl --version`, the
  program never contacts PyPI.
- FR-10. **How.** The latest version is read from the PyPI JSON API
  (`https://pypi.org/pypi/sapyl/json`, field `info.version`) through
  `ClienteSAPL` (one attempt, 3 s timeout, no request history), in a
  background thread started right after the work folder is known. The main
  menu waits for it at most until 2 s after the start; a late answer is
  ignored for this run but saved for the next.
- FR-11. **At most once a day.** The answer and the date go to
  `versao.json` in the user settings folder (`{"verificado_em": "<ISO date
  and time>", "ultima": "0.7.0"}`). If the last check was less than 24 h
  ago, the program uses the saved version and does not contact PyPI. A
  missing, broken or future-dated file counts as "never checked". Writing
  is atomic; a failure to write is logged at DEBUG and ignored.
- FR-12. **What is shown.** If the latest version (saved or fresh) is newer
  than the installed one, one line in the menu header, after the work
  folder line. Versions are compared as `X.Y.Z` numbers; anything that does
  not parse (pre-releases, garbage) shows nothing. The instruction depends
  on how SAPyL was installed:
  - uv tool (the environment has `uv-receipt.toml`):
    `Para atualizar, saia do programa e rode: uv tool upgrade sapyl`;
  - otherwise: `Para atualizar, veja "Atualizar o SAPyL" no README:
    https://github.com/leoaucar/sapyl#atualizar-o-sapyl`.
  Any failure (network, HTTP status, invalid JSON, missing field) shows
  nothing and is logged at DEBUG. The notice never stops, slows (beyond
  FR-10) or changes the exit code of the program.
- FR-13. **Turning it off.** The user setting `"avisar_versao_nova": false`
  in the user settings `config.json` (same file as the work folder) or the
  environment variable `SAPYL_SEM_AVISO=1` turn the check off. In the
  arrow-key mode, "Ajuda" shows, after the help text, the installed version
  and the state of the notice, and offers *Desligar o aviso de versão nova*
  (or *Ligar*) and *← Voltar*. With `SAPYL_SEM_AVISO` set, the option
  explains that and is not offered. The numbered "Ajuda" is unchanged.
- FR-14. The help text (`ajuda.texto`) gains a short "Atualizar" paragraph
  with the uv command and how to turn the notice off.

### 6.5 Documentation

- FR-15. README "Instalação": the uv path first (FR-7 table, what uv is in
  one sentence, "close and reopen the terminal", S3, update, uninstall).
  The git/venv path moves to a section "Instalar pelo código (para quem
  desenvolve)", unchanged in content, plus how to switch to uv (the work
  folder stays; `pip uninstall` is optional). "Como usar" no longer
  mentions activating an environment for the uv path.
- FR-16. The site (`docs/index.html`, section "Instalar") the same:
  per-system tabs or blocks with the two commands, update command, and a
  link to the developer path. The site's tests (`tests/test_site.py`) keep
  passing (no new external files; JS only adds extras).
- FR-17. `CHANGELOG.md` 0.6.0 section tells existing users what changes for
  them and how to switch.

## 7. Non-functional requirements

- NFR-1. **No new runtime dependency.** Version comparison and the notice
  use the standard library and `ClienteSAPL`. Build/check tools (`uv`,
  `twine`) run only in CI and are not project dependencies.
- NFR-2. Startup with the notice on and PyPI unreachable adds at most 2 s
  before the main menu; with a fresh `versao.json`, no delay.
- NFR-3. Tests never contact PyPI (network blocked in `conftest.py`); the
  user settings folder is the `tmp_path` one (existing autouse fixture);
  `SAPYL_SEM_AVISO` is removed in that fixture so tests are not affected by
  the developer's environment.
- NFR-4. Layers (`tests/test_camadas.py`): the notice logic lives in a new
  module `sapyl/versao_nova.py` in the `projeto/execucao/pasta` layer (it
  uses `pasta` for the settings folder and `cliente_http`); only
  `interface` shows it.
- NFR-5. All network traffic still goes through `ClienteSAPL`
  (`tests/test_sem_requests_direto.py` unchanged). Requests to PyPI do not
  enter `.sapl_historico.json`.
- NFR-6. Nothing personal is sent to PyPI beyond what any install sends:
  the request carries the program's usual `User-Agent` (name and version),
  nothing about the user or their projects.

## 8. Tests (offline)

- Metadata: built wheel metadata has the classifiers, URLs, `Requires-Python
  >=3.10`; README has no relative links to repository files; sdist has no
  `tests/`, `specs/`, `docs/` (built in a test or the CI job).
- Version comparison: `0.6.0 < 0.6.1 < 0.7.0 < 0.10.0 < 1.0.0`; unparseable
  and pre-release strings give "no notice".
- Notice: fresh `versao.json` → no request; old or missing → one request,
  file updated; network failure, HTTP 404/500, invalid JSON, missing field →
  no notice, no exception; installed version newer than PyPI's (developer
  build) → no notice; message for uv install (fake `uv-receipt.toml`) and
  for other installs; `SAPYL_SEM_AVISO` and `avisar_versao_nova: false` →
  no request; slow answer past the 2 s wait → menu not delayed, answer saved.
- Interface: numbered mode never calls the check; arrow-key "Ajuda" option
  turns the notice off and on (setting saved, other keys of the settings
  file kept); header line shown when there is a newer version.
- Workflow: `test_instalacao.py` checks that `publicar.yml` uploads only on
  `release` to PyPI and only on `workflow_dispatch` to TestPyPI, that only
  the upload jobs have `id-token: write`, and that the version check
  compares the tag with `sapyl/__init__.py`. CI job `instalacao-uv` runs
  the documented commands (FR-8).
- Docs: README and site contain the exact FR-7 commands (one source in a
  test constant, so a change to the commands updates both or fails).

## 9. Acceptance

- `pytest`, `ruff check`, `ruff format --check` pass; CI green, including
  `instalacao-uv` on Windows, macOS and Linux.
- **TestPyPI rehearsal** (before the merge, with the maintainer's
  go-ahead): the manual workflow uploads `0.6.0.devN`; its page shows the
  README correctly; `uv tool install --python 3.12 <wheel URL from
  TestPyPI>` in a clean environment gives a working `sapyl` (first-run
  screen, menu, the notice code queried against TestPyPI's JSON returns
  the dev version and shows nothing because it is a pre-release).
- **After the merge and the GitHub Release** (with the maintainer's
  go-ahead): the workflow publishes 0.6.0 on PyPI; in a clean container and
  on this machine, `uv tool install --python 3.12 sapyl` then `sapyl` shows
  the menu; `uv tool upgrade sapyl` says it is up to date; with the
  installed version edited to `0.5.0` in a throwaway tool environment, the
  notice appears with the uv command.

## 10. Open questions

None. Decided with the maintainer on 2026-12-05: name `sapyl` on PyPI;
Trusted Publishing from GitHub Actions, TestPyPI first; notice at startup,
at most once a day, in the background, silent on failure, off with
`SAPYL_SEM_AVISO=1` or a menu option; minimum Python stays 3.10 and the
install command pins `--python 3.12`; uv installed with the official
scripts on every system.
