# Tasks: One-command install (PyPI + uv)

- **Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md) · **Status:** Approved 2026-12-05
- **Branch:** `spec/2026-12-05-instalacao-um-comando` (from `main`)

Rules for every task (same as earlier specs):
- A task is done when its tests are written, `pytest` passes offline, `ruff`
  passes and CI is green on the branch.
- One commit per task, at most. Message in Portuguese, starting with the task
  id. No AI co-author trailers. Check pytest's own exit code before
  committing.
- Tick the box here in the same commit.
- Nothing is uploaded to TestPyPI or PyPI, no tag is pushed and nothing is
  merged without the maintainer's go-ahead.

## Phase A: Package and CI

- [x] **T01 Package metadata, sdist contents and README links** (FR-1 to FR-3; plan §3)
  - `pyproject.toml`: keywords, classifiers, URLs; stale comment removed.
  - `MANIFEST.in` (include AUTHORS/CHANGELOG; prune tests, specs, docs,
    Visual_Identity).
  - README: links to repository files made absolute.
  - Tests: `test_pacote.py`. Local check: `uv build` in the scratchpad,
    sdist without `tests/`, `uvx twine check --strict` clean.
- [x] **T02 Publishing workflow** (FR-4 to FR-6; plan §4)
  - `.github/workflows/publicar.yml` (build job without `id-token`; `pypi`
    job only on `release`; `testpypi` job only on `workflow_dispatch`;
    tag/version check; `.devN` for TestPyPI; twine check; uv install check).
  - Action majors checked on their repositories.
  - Tests: `test_instalacao.py` text checks on the workflow.
- [x] **T03 CI job with the documented install** (FR-7, FR-8; plan §5)
  - `tests.yml` job `instalacao-uv` on Ubuntu, Windows, macOS with the
    official uv scripts and `uv tool install --python 3.12 <wheel>`.
  - `test_documentacao_instalacao.py` with the command constants (checks
    `tests.yml` now; README and site in T06).

## Phase B: New-version notice

- [x] **T04 Module `versao_nova` and settings helpers** (FR-9 to FR-13, NFR-1 to NFR-6; plan §6)
  - `sapyl/versao_nova.py`; `pasta.ler_configuracoes`/`gravar_configuracao`
    (used by `salvar_preferencia`); layer in `test_camadas.py`;
    `conftest.py` removes `SAPYL_SEM_AVISO`.
  - Tests: `test_versao_nova.py`, `test_pasta.py`.
- [x] **T05 Interface** (FR-9, FR-12 to FR-14; plan §6)
  - Header line in arrow-key mode, waiting at most 2 s from start; "Ajuda"
    on/off option (arrow-key mode); "Atualizar" paragraph in the help text.
  - Tests: `test_principal.py` (numbered mode never checks, header line,
    toggle keeps the other settings keys).

## Phase C: Docs, rehearsal and validation

- [x] **T06 Documentation** (FR-15 to FR-17; plan §7)
  - README "Instalação" (uv first, developer section, switching,
    uninstall), "Como usar"; `docs/index.html` "Instalar";
    `release-process.md` step 6; `tech-stack.md`; `AGENTS.md`; ROADMAP;
    private `CLAUDE.md` (not committed).
  - `test_documentacao_instalacao.py` also checks README and site;
    `test_site.py` and `test_governanca.py` green.
- [ ] **T07 TestPyPI rehearsal** (spec §9; validation P1–P5) — needs the
  maintainer's pending publisher on TestPyPI, the `testpypi` environment
  and their go-ahead to run the workflow.
- [ ] **T08 Validation, CHANGELOG and version 0.6.0** ([validation.md](validation.md); release process step 1)
  - Results in `validation.md`; `CHANGELOG.md` `[0.6.0]`; `__version__`
    `0.6.0`; README/site checked. Merge, tag, Release and PyPI upload only
    with the maintainer's go-ahead; the after-release checks (R1–R4) are
    recorded in a light-track commit on `main`.
