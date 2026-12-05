# Validation: Governance review

- **Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md) · **Tasks:** [tasks.md](tasks.md)
- **Status:** Planned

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

To be filled during validation.
