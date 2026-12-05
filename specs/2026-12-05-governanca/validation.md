# Validation: Governance review

- **Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md) · **Tasks:** [tasks.md](tasks.md)
- **Status:** Passed (2026-12-05)

## 1. Automated

| Id | Check | Pass |
|----|-------|------|
| A1 | `pytest` on the branch | exit code 0, including `test_governanca.py` |
| A2 | `ruff check .`, `ruff format --check .` | no findings |
| A3 | CI on the branch | green |
| A4 | Each FR-11 check, with its fact changed on purpose (version, one layer, constitution version) | that check fails with a message naming the difference; restored afterwards |

## 2. Review (by reading)

| Id | Check | Pass |
|----|-------|------|
| V1 | Constitution against FR-1–FR-5 | every item present; 1.1.0 header; log rows 1.0.0 and 1.1.0 |
| V2 | `git diff --stat main…` | nothing under `sapyl/`; `--version` prints 0.5.0 (AC-5) |
| V3 | Stale facts: `grep` for "Phase 2d" + executables/PyInstaller in `specs/tech-stack.md`, for "35" without the server ceiling in the constitution | none left |
| V4 | `AGENTS.md` against the constitution and the release process | the tracks, release steps, amendment and sync rules match; `CLAUDE.md` has the same |
| V5 | Changelog entries for 0.2.0–0.5.0 against the merge commits and the specs | nothing user-visible missing; the maintainer reads them before the Releases are created |

## 3. After the merge (with the maintainer's go-ahead)

| Id | Check | Pass |
|----|-------|------|
| R1 | Release process followed for `v0.4.0` and `v0.5.0` (only the GitHub Release step; the tags exist) | two Releases at `github.com/leoaucar/sapyl/releases`; notes equal the changelog entries; `v0.5.0` marked latest |

## 4. Results

### Before the merge (2026-12-05)

| Id | Result |
|----|--------|
| A1 | OK: 517 passed (3 new in `test_governanca.py`) |
| A2 | OK: ruff clean |
| A3 | OK: CI run 47566722105 on the branch green |
| A4 | OK: changelog top changed to 0.4.9 → "sapyl/__init__.py diz 0.5.0, o CHANGELOG.md começa em 0.4.9"; `tabela/downloads` changed to `tabela` in AGENTS.md → layer lists differ; constitution header 1.2.0 → "cabeçalho 1.2.0, última emenda registrada 1.1.0"; all restored |
| V1 | OK: §8 (now / from executables, who the person is), §9 (approval, MAJOR/MINOR/PATCH, log, sync), §10 (three tracks with paths), §2 server ceiling, §7 shortened; header 1.1.0; log 1.0.0, 1.1.0 |
| V2 | OK: `git diff --stat main...` touches only AGENTS.md, CHANGELOG.md, README.md, ROADMAP.md, specs/ and tests/test_governanca.py; `sapyl --version` → 0.5.0 |
| V3 | OK: tech-stack lists PyPI + `uv` under 2d and executables under 2e; the constitution's "35 per site" is followed by the per-server ceiling |
| V4 | OK: AGENTS.md tracks, release steps, amendment and sync rules match the constitution and `release-process.md`; private CLAUDE.md updated the same way |
| V5 | Entries written from the merge commits, specs and ROADMAP; the maintainer reads them before R1 |

### After the merge

R1 OK (2026-12-05, with the maintainer's go-ahead): merged as the release process says; `gh release create` for `v0.4.0` (not latest) and `v0.5.0` (latest) with the notes cut from `CHANGELOG.md` by the `awk` command of the process; the published bodies equal the changelog sections.
