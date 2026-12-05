# Validation: One-command install (PyPI + uv)

- **Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md) · **Tasks:** [tasks.md](tasks.md)
- **Status:** Passed (all sections, 2026-12-05)

Each check says how it is done and what counts as a pass. Nothing here
touches a real SAPL site. Uploads (TestPyPI, PyPI), tags and the merge
happen only with the maintainer's go-ahead.

## 0. Maintainer setup (once, before P1 and R1)

| Id | Step | Done when |
|----|------|-----------|
| S1 | test.pypi.org: pending publisher — project `sapyl`, owner `leoaucar`, repository `sapyl`, workflow `publicar.yml`, environment `testpypi` | listed under "Publishing" in the account (done by the maintainer 2026-12-05; used by P1) |
| S2 | pypi.org: same, environment `pypi` | listed (done by the maintainer 2026-12-05; used by R1) |
| S3 | GitHub → Settings → Environments: `testpypi`, and `pypi` with the maintainer as required reviewer | both exist (created 2026-12-05 through the API with the maintainer's agreement: `pypi` with the maintainer as required reviewer and deployments only from tags `v*`; `testpypi` unrestricted) |

## 1. Automated (offline)

| Id | Check | Pass |
|----|-------|------|
| A1 | `pytest` (with coverage) on the branch | exit code 0; `versao_nova.py` ≥ 95 % |
| A2 | `ruff check .` and `ruff format --check .` | no findings |
| A3 | CI on the branch: `testes` 3.10/pandas 2 and 3.12/pandas 3, `instalacao` (pip), `instalacao-uv` on Ubuntu, Windows, macOS | all green |
| A4 | Local `uv build` (scratchpad) + `uvx twine check --strict dist/*` | passes; sdist lists no `tests/`, `specs/`, `docs/`; wheel has `sapyl/dados/*` |

## 2. Manual, local (no uploads)

Run in the scratchpad with `UV_TOOL_DIR`/`UV_TOOL_BIN_DIR`, `SAPYL_CONFIG`
pointing to an empty folder, and the branch's wheel.

| Id | Check | Pass |
|----|-------|------|
| M1 | `uv tool install --python 3.12 <wheel>`; `sapyl` in a pty | first-run screen, menu; no notice line (installed = latest or PyPI has no `sapyl` yet); start not slower than v0.5.0 by more than 2 s |
| M2 | Same, with PyPI unreachable (no network namespace, or a bad `URL_PYPI` patched in the throwaway environment) | menu within 2 s, no error, nothing in the terminal; the failure is logged at DEBUG (FR-12; before a project is opened there is no log file, so this is checked with logging switched on — criterion amended 2026-12-05 with the maintainer) |
| M3 | Throwaway environment with `__version__` edited to `0.0.1` and `versao.json` holding `{"ultima": "0.6.0", "verificado_em": <now>}` | header shows the notice with `uv tool upgrade sapyl`; no request made (cache fresh) |
| M4 | Same as M3 from a pip/venv install (no `uv-receipt.toml`) | notice points to the README section |
| M5 | "Ajuda" → *Desligar o aviso de versão nova*, restart | no notice; settings `config.json` has `avisar_versao_nova: false` and still the work folder |
| M6 | `SAPYL_SEM_AVISO=1 sapyl` | no notice; "Ajuda" explains the variable instead of the toggle |
| M7 | Numbered mode (`SAPYL_MENUS=0`) and `sapyl --version` with network traffic watched (e.g. `strace -f -e trace=connect`) | no connection attempted |

## 3. TestPyPI rehearsal (before the merge, with the maintainer's go-ahead)

| Id | Check | Pass |
|----|-------|------|
| P1 | Run `publicar` by hand on the branch (`destino: testpypi`) | build, checks and upload green; `sapyl 0.6.0.devN` on test.pypi.org |
| P2 | TestPyPI project page | README rendered: headings, tables, code blocks, links to GitHub files work; metadata (classifiers, URLs, license) shown |
| P3 | Clean container (`docker run python:3.12-slim` or a fresh user) with uv installed by the documented script: `uv tool install --python 3.12 "sapyl @ <TestPyPI wheel URL>"`, then `sapyl` | dependencies from PyPI; first-run screen and menu |
| P4 | `versao_nova.consultar(url='https://test.pypi.org/pypi/sapyl/json')` from the installed environment | returns `0.6.0.devN`; `mais_nova` gives False (pre-release ignored) |
| P5 | The attestation shown on the TestPyPI file page | links to `publicar.yml` on this repository |

## 4. After the merge and the GitHub Release (with the maintainer's go-ahead)

| Id | Check | Pass |
|----|-------|------|
| R1 | Creating the v0.6.0 Release starts `publicar`; the maintainer approves `pypi` | `sapyl 0.6.0` on pypi.org with attestation |
| R2 | Clean container and this machine: the documented commands, then `sapyl` | menu; `sapyl --version` = 0.6.0 |
| R3 | `uv tool upgrade sapyl` | "Nothing to upgrade" (a real upgrade is checked at the next release) |
| R4 | Throwaway environment with `__version__` = `0.5.0`, no `versao.json` | one request to pypi.org; notice with `uv tool upgrade sapyl`; `versao.json` written |

## 5. Results

### §1 Automated (2026-12-05, branch at T06, commit `5332c2c`)

| Id | Result |
|----|--------|
| A1 | **Pass.** `pytest`: 597 passed, exit code 0; total coverage 97 %, `sapyl/versao_nova.py` 100 %, `sapyl/interface/principal.py` 94 % |
| A2 | **Pass.** `ruff check .`: all checks passed; `ruff format --check .`: 116 files already formatted |
| A3 | **Pass.** CI run [47574275784](https://github.com/leoaucar/sapyl/actions/runs/47574275784): `testes` (3.10), `testes` (3.12), `instalacao`, `instalacao-uv` on ubuntu-latest, windows-latest and macos-latest all green. On Windows and macOS the log shows uv 0.13.13 installed by the official script into `~/.local/bin` and used from there; `sapyl --version`, `python -m sapyl --version`, Python 3.12, 1,714 houses and `uv-receipt.toml` in `sys.prefix` checked on all three |
| A4 | **Pass.** `uv build` (uv 0.13.5) of `git archive HEAD` in the scratchpad; `uvx twine check --strict`: PASSED for wheel and sdist. The sdist has no `tests/`, `specs/`, `docs/` or `Visual_Identity/`; the wheel has `sapyl/dados/casas_legislativas.xlsx` and both example CSVs. Wheel metadata: `License-Expression: AGPL-3.0-only`, `Requires-Python: >=3.10`, the 13 classifiers (all in the official `trove-classifiers` list), keywords and four project URLs |

### §2 Manual, local (2026-12-05)

Setup: the A4 wheel installed with `uv tool install --python 3.12` into
`UV_TOOL_DIR`/`UV_TOOL_BIN_DIR` in the scratchpad (the real tool folder was
not touched); `HOME`, `XDG_CONFIG_HOME` and `SAPYL_CONFIG` pointing to empty
scratchpad folders; `sapyl` driven in a pty (pexpect, 160×40). No SAPL site
was contacted. Throwaway edits (`__version__`, `URL_PYPI`) were made only in
the scratchpad environments.

| Id | Result |
|----|--------|
| M1 | **Pass.** First-run screen (folder suggestion, "Usar esta pasta"), then the menu; no notice line. PyPI answers `HTTP 404` for `sapyl` (not published yet), so nothing is shown and `versao.json` is not written. Time to the menu (3 runs each): notice off (`SAPYL_SEM_AVISO=1`, same as v0.5.0) 1.02–1.04 s; notice on, no cache, PyPI reachable 1.82–1.93 s (+0.8–0.9 s, the real round trip, within the 2 s bound) |
| M2 | **Pass.** `URL_PYPI` patched to `https://10.255.255.1/…` (connection timeout): menu after 2.99 s from process start (≈1 s of imports + the 2 s cap), no error and nothing extra in the terminal, exit code 0, `versao.json` not written. Before a project is opened there is no log file (`registro.configurar` runs only inside a project), so the DEBUG lines are dropped there, like every other message logged at the menu; the maintainer accepted this on 2026-12-05 and the criterion was amended. Run with `logging.basicConfig(level=DEBUG)` in the installed environment, the lines are `sapyl.http: … timeout | tentativa 1 …` and `sapyl.versao_nova: Versão nova: o PyPI respondeu timeout` |
| M3 | **Pass.** `__version__` = `0.0.1`, `versao.json` = `{"ultima": "0.6.0", "verificado_em": <now>}`: the line `Há uma versão nova do SAPyL: 0.6.0 (você tem a 0.0.1). Para atualizar, saia do programa e rode: uv tool upgrade sapyl` appears right under the work folder line. `strace -f -e trace=connect`: 0 `AF_INET`/`AF_INET6` connections |
| M4 | **Pass.** Same in a `uv venv` + `uv pip install` environment (no `uv-receipt.toml`): `… Para atualizar, veja "Atualizar o SAPyL" no README: https://github.com/leoaucar/sapyl#atualizar-o-sapyl` |
| M5 | **Pass.** Ajuda shows the help (with "Atualizar o SAPyL"), then `Versão instalada: 0.0.1 · Aviso de versão nova: ligado` and *Desligar o aviso de versão nova* / *← Voltar*; after *Desligar*: "Pronto: o aviso de versão nova está desligado…". Settings `config.json` = `{"pasta_de_trabalho": "<folder>", "avisar_versao_nova": false}`. Restarted with the same fresh cache (0.6.0 > 0.0.1): no notice, menu in 1.03 s |
| M6 | **Pass.** Setting back on, `SAPYL_SEM_AVISO=1`, cache 0.6.0, installed 0.0.1: no notice; Ajuda shows `Aviso de versão nova: desligado` and "O aviso está desligado pela variável de ambiente SAPYL_SEM_AVISO. Para ligar, rode o sapyl sem ela."; the only option is *← Voltar* |
| M7 | **Pass.** No `versao.json`, installed 0.0.1, under `strace -f -e trace=connect`: numbered mode (`SAPYL_MENUS=0`, answer `7`), `sapyl --version` and `python -m sapyl --version` made 0 `AF_INET`/`AF_INET6` connections, exit code 0. Control: the arrow-key mode under the same trace made 10 (DNS on 127.0.0.53:53, then 443 to PyPI's servers) |

### §3 TestPyPI rehearsal (2026-12-05, with the maintainer's go-ahead)

**Finding before P1:** `gh workflow run publicar.yml --ref <branch>` was
refused (`HTTP 404`): GitHub runs a workflow by hand only if the file exists
on the default branch. The plan assumed a branch-only workflow could be
dispatched. With the maintainer's approval, `publicar.yml` and its tests
(T02) were committed to `main` alone (`47b372d`, pushed), as a recorded
exception to "merge after validation"; on `main` the workflow does nothing
by itself (PyPI only on a published Release of a `v*` tag, with the
maintainer's approval in the `pypi` environment). The dispatch with
`--ref spec/2026-12-05-instalacao-um-comando` then ran the branch's copy.
Future releases are not affected (the file is on `main` from now on).

| Id | Result |
|----|--------|
| P1 | **Pass.** Run [47576304630](https://github.com/leoaucar/sapyl/actions/runs/47576304630) (`workflow_dispatch`, `destino: testpypi`): `construir` and `testpypi` green, `pypi` skipped. TestPyPI has `sapyl 0.5.0.dev1` (wheel and sdist). The version is `0.5.0.devN`, not `0.6.0.devN`, because `__version__` becomes `0.6.0` only in T08; this is harmless for a rehearsal (a `.dev` of 0.5.0 sorts below 0.5.0 and is never offered as an upgrade) |
| P2 | **Pass.** The project page is behind a browser challenge, so it was checked through the JSON API (`/pypi/sapyl/0.5.0.dev1/json`) and by rendering the uploaded description with `readme_renderer` (what PyPI uses): `text/markdown`; 24 headings, 5 tables, 14 code blocks; no relative links; links to `AGENTS.md`, `AUTHORS.md`, `CHANGELOG.md`, `LICENSE`, `ROADMAP.md`, `specs`, `tests/fixtures/README.md` all absolute on GitHub; the four install/update commands verbatim. Metadata: `license_expression` `AGPL-3.0-only`, `requires_python` `>=3.10`, 13 classifiers, keywords, the four project URLs. A look at <https://test.pypi.org/project/sapyl/> in a browser is left to the maintainer |
| P3 | **Pass, in a clean home instead of a container** (no Docker or Podman on this machine; a fresh user needs sudo). `env -i` with an empty `HOME` in the scratchpad: the documented `curl -LsSf https://astral.sh/uv/install.sh \| sh` installed uv 0.13.13 into that home; `UV_PYTHON_PREFERENCE=only-managed` made uv download CPython 3.12.16 into it; `uv tool install --python 3.12 "sapyl @ <TestPyPI wheel URL>"` took the dependencies from PyPI; `sapyl --version` = `0.5.0.dev1`; `sapyl` in a pty showed the first-run screen and the menu, exit code 0 |
| P4 | **Pass.** From that environment: `versao_nova.consultar(url='https://test.pypi.org/pypi/sapyl/json')` = `0.5.0.dev1`; `mais_nova` gives False (also against `0.0.1`: pre-releases are ignored); `instalado_com_uv()` = True |
| P5 | **Pass.** `https://test.pypi.org/integrity/sapyl/0.5.0.dev1/sapyl-0.5.0.dev1-py3-none-any.whl/provenance` (HTTP 200): publisher `{kind: GitHub, repository: leoaucar/sapyl, workflow: publicar.yml, environment: testpypi}` |

### §4 After the merge and the Release (2026-12-05, with the maintainer's go-ahead)

Merge `45a7c0f` on `main` (CI green: `testes` 3.10/3.12, `instalacao`,
`instalacao-uv` on the three systems; the `pagina` deploy failed once with
"No artifacts named github-pages were found", a GitHub-side error, and
passed on re-run). Tag `v0.6.0`, Release
<https://github.com/leoaucar/sapyl/releases/tag/v0.6.0>.

| Id | Result |
|----|--------|
| R1 | **Pass.** The Release started `publicar` run [47577866633](https://github.com/leoaucar/sapyl/actions/runs/47577866633): `construir` green (tag = `__version__`), `pypi` waited for the maintainer's approval, then uploaded; `testpypi` skipped. <https://pypi.org/project/sapyl/0.6.0/> has the wheel and the sdist; the name `sapyl` was accepted. Provenance (`/integrity/sapyl/0.6.0/sapyl-0.6.0-py3-none-any.whl/provenance`): `{kind: GitHub, repository: leoaucar/sapyl, workflow: publicar.yml, environment: pypi}` |
| R2 | **Pass, in a clean home** (no container available, as in P3). `env -i` with an empty `HOME`: the documented `curl -LsSf https://astral.sh/uv/install.sh \| sh`, then `uv tool install --python 3.12 sapyl` (uv-managed Python only) installed `sapyl==0.6.0` from PyPI; `sapyl --version` = `sapyl 0.6.0`; `sapyl` in a pty: first-run screen, menu, no notice; `versao.json` written with `ultima` `0.6.0`. Not repeated in the maintainer's own uv tool folder (installs in this task were kept to the scratchpad); the maintainer can run the two commands there |
| R3 | **Pass.** `uv tool upgrade sapyl` → `Nothing to upgrade` |
| R4 | **Pass.** Same environment, `__version__` edited to `0.5.0`, `versao.json` removed: the header shows `Há uma versão nova do SAPyL: 0.6.0 (você tem a 0.5.0). Para atualizar, saia do programa e rode: uv tool upgrade sapyl`; `versao.json` rewritten (`ultima` `0.6.0`). `strace -e trace=connect`: one DNS query and one TCP connection to PyPI (the other `connect` calls to PyPI's addresses were glibc's UDP probes for address sorting, which send nothing) |
