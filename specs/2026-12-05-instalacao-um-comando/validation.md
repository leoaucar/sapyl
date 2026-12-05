# Validation: One-command install (PyPI + uv)

- **Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md) · **Tasks:** [tasks.md](tasks.md)
- **Status:** Not run

Each check says how it is done and what counts as a pass. Nothing here
touches a real SAPL site. Uploads (TestPyPI, PyPI), tags and the merge
happen only with the maintainer's go-ahead.

## 0. Maintainer setup (once, before P1 and R1)

| Id | Step | Done when |
|----|------|-----------|
| S1 | test.pypi.org: pending publisher — project `sapyl`, owner `leoaucar`, repository `sapyl`, workflow `publicar.yml`, environment `testpypi` | listed under "Publishing" in the account |
| S2 | pypi.org: same, environment `pypi` | listed |
| S3 | GitHub → Settings → Environments: `testpypi`, and `pypi` with the maintainer as required reviewer | both exist |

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
| M2 | Same, with PyPI unreachable (no network namespace, or a bad `URL_PYPI` patched in the throwaway environment) | menu within 2 s, no error, nothing in the terminal; DEBUG line in the log |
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

Not run yet.
