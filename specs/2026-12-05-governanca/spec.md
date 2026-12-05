# Spec: Governance review (constitution, change tracks, releases, AGENTS.md)

- **Status:** Approved 2026-12-05
- **Date:** 2026-12-05
- **Covers:** ROADMAP "Revisão da governança (depois da Fase 2c)"
- **Depends on:** [2026-12-05-pasta-de-trabalho](../2026-12-05-pasta-de-trabalho/spec.md),
  merged into `main` (version 0.5.0)
- **Principles:** [constitution](../constitution.md) · **Stack:** [tech-stack](../tech-stack.md)

## 1. Problem

The project has worked spec by spec since 2026-10-24 (five specs, versions
0.2.0 to 0.5.0). The rules that drive that work grew in several places
and some of them were never written down:

- G1. **The main goal is not a principle.** Since 2026-12-05 the ROADMAP's
  first goal is that someone who never used a terminal can install and use
  SAPyL (Phases 2c–2f). The constitution only says "usable by researchers"
  (§5), which every past spec already met while still requiring `git`, a
  virtual environment and typed commands.
- G2. **The constitution has no version and no amendment rule.** It was
  changed twice (2026-10-24, 2026-10-27) with no record of what changed,
  why, or which other documents had to follow.
- G3. **Only one way to change things is written down.** The constitution
  describes the full spec track. In practice there are three: full specs
  (5 folders), bug fixes on `fix/<slug>` branches with a regression test
  and a `Merge: correção …` commit (3 of them on 2026-10-30), and
  documentation-only edits committed to `main` (ROADMAP items). The last
  two are not described, so either they break the written rule or every
  typo needs four documents.
- G4. **There is no release process.** The version is bumped inside the last
  task of a spec; `v0.4.0` and `v0.5.0` are annotated tags whose only notes
  are a one-line message; `0.2.0` and `0.3.0` have no tag; there are no
  GitHub Releases and no changelog. Phases 2d (PyPI) and 2e (executables
  on GitHub Releases) need a repeatable release.
- G5. **Documents drift.** `AGENTS.md`, the private `CLAUDE.md`,
  `specs/tech-stack.md` and the ROADMAP repeat the same facts (layers,
  workflow, limits, phase order) and are kept in step by hand. Examples
  found on 2026-12-05: `tech-stack.md` still lists executables under
  "Easy install (Phase 2d)" (now Phase 2e); the constitution's §2 mentions
  only the per-site limit, not the per-server ceiling added in 0.3.0/0.4.0.

## 2. Goals

1. A constitution principle for non-technical users, with a strength that
   matches where the project is (a goal now, a rule once executables exist).
2. A versioned constitution with an amendment rule and log.
3. Three written change tracks (full spec, fix, light) with clear limits.
4. A written, repeatable release process with a changelog and GitHub
   Releases.
5. `AGENTS.md` that matches all of the above, and cheap automated checks
   for the facts that drift most.

## 3. Non-goals

- Publishing to PyPI or building executables (Phases 2d, 2e). The release
  process leaves a place for them.
- Changing program behaviour. No code in `sapyl/` changes; the version
  stays 0.5.0.
- Tags for 0.2.0 and 0.3.0 (they only get changelog entries).
- Contribution rules for outside contributors (issues, PR reviews, code of
  conduct). There is one maintainer today; revisit when that changes.

## 4. Decisions taken with the maintainer (2026-12-05)

| # | Question | Decision |
|---|----------|----------|
| D1 | Process for this review | Full spec track; the spec also defines a light track for documentation-only changes |
| D2 | Where release notes live | `CHANGELOG.md` (Portuguese) in the repo **and** one GitHub Release per tag with the same notes |
| D3 | Past versions | Changelog entries for every version from git history; GitHub Releases for the existing tags `v0.4.0` and `v0.5.0` |
| D4 | Strength of the new principle | A goal now (do not make it harder; say the effect), a rule from the first release with executables (Phase 2e) |

## 5. Functional requirements

### Constitution

- **FR-1 New principle §8 "Installable and usable without a terminal
  background".**
  - *Now (until the first release with executables, Phase 2e):* no change
    may make installing or everyday use harder for someone who never used a
    terminal. A spec that touches installation or user-facing behaviour says
    how it affects that person, in its "Problem" or "Goals".
  - *From the first release with executables:* installing, updating and
    everyday use (new project, resume, update, authors and procedure,
    opening results, changing the work folder) must not require typing
    commands or editing files other than the input spreadsheets. A spec
    that adds a user-facing feature says how that person reaches it, and
    its validation includes a check in that person's conditions (the method
    is set by Phase 2f).
  - The principle says what "non-technical person" means: a researcher who
    uses a spreadsheet and a web browser but has never used a terminal,
    `git` or Python.
- **FR-2 Version and dates.** The constitution starts with `Version`,
  `Ratified` (2026-10-24) and `Last amended`. The text before this spec
  is recorded as 1.0.0; this spec's amendment is 1.1.0.
- **FR-3 Amendment rule (§9 "Amending this constitution").**
  - Only the maintainer approves an amendment.
  - An amendment goes through a full spec, except a PATCH, which may use
    the light track.
  - Versioning: MAJOR = a principle removed or weakened; MINOR = a
    principle added or a rule widened; PATCH = wording, clarifications,
    facts brought up to date without changing a rule.
  - Each amendment adds a line to the amendment log at the end of the file:
    version, date, summary, link to the spec or commit.
  - In the same change, `AGENTS.md`, `specs/tech-stack.md` and the
    maintainer's agent file are checked and updated.
- **FR-4 Facts brought up to date.** §2 mentions the per-server ceiling
  (several houses on one server share it) next to the per-site limit;
  §7 points to the change tracks (§10) and the release process instead of
  repeating them.
- **FR-5 Change tracks (§10).**

  | Track | When | How |
  |-------|------|-----|
  | **Full spec** | New or changed behaviour, new dependency, packaging, CI, data formats, the site's scripts, constitution MINOR/MAJOR | `specs/<date>-<slug>/` with the four documents; spec + plan committed to `main`; branch `spec/<date>-<slug>`; one commit per task; merge after validation |
  | **Fix** | Behaviour that contradicts an approved spec or the README (a bug), with no new behaviour | Branch `fix/<slug>`; first a test that fails because of the bug; commit `Correção: …`; tests and ruff pass; a check in the conditions where the bug was seen when it needs the real sites or a terminal (with the maintainer's go-ahead); merge `Merge: correção …`; a line in the changelog |
  | **Light** | Only documentation (ROADMAP, README, site text, specs' wording, comments) or a constitution PATCH; no file under `sapyl/`, `tests/`, `.github/` or `pyproject.toml` changes, except comments and docstrings | Directly on `main`; a commit message that says what and why; tests and ruff pass |

  When in doubt, the heavier track.

### Releases

- **FR-6 Release process document** `specs/release-process.md` (English):
  - Version numbers: [Semantic Versioning](https://semver.org/) in 0.x:
    MINOR for a merged spec with user-visible changes, PATCH for fixes;
    light-track changes do not release.
  - The single source of the version is `sapyl/__init__.py`.
  - The bump and the changelog entry go in the same commit, the last on the
    spec or fix branch, before the merge.
  - Checklist before tagging: validation passed (spec) or fix check done;
    `main` CI green after the merge; changelog entry dated and complete;
    README and site describe the new behaviour; `--version` shows the new
    number.
  - Steps: annotated tag `vX.Y.Z` with a one-line summary; push the tag;
    GitHub Release named `SAPyL X.Y.Z` with the changelog entry as notes
    (`gh release create`). Later: publish to PyPI (Phase 2d); attach the
    executables (Phase 2e).
  - Tagging, pushing and publishing need the maintainer's go-ahead.
- **FR-7 `CHANGELOG.md`** in Portuguese, newest first, with a section
  `## [Não lançado]` on top and one section per version
  `## [X.Y.Z] - AAAA-MM-DD` with the groups *Novidades*, *Mudanças*,
  *Correções*, *Removido* (only those that apply). Entries written for
  researchers (what changes for them), with the spec linked. Entries for
  0.2.0, 0.3.0, 0.4.0, 0.5.0 and a short "Antes da 0.2.0" (the 2023 script
  and Phase 1 of 2026-10).
- **FR-8 GitHub Releases** for `v0.4.0` and `v0.5.0` with their changelog
  entries, created after this spec is merged.
- **FR-9 README** links to `CHANGELOG.md` (section "Versões").

### Agents and drift

- **FR-10 `AGENTS.md`** describes the three tracks, the release process, the
  amendment rule and the sync rule (FR-3 last item), and keeps the "Do not"
  list.
- **FR-11 Automated checks** (pytest, offline):
  - `sapyl.__version__` has a dated section in `CHANGELOG.md`, the newest
    one, and `## [Não lançado]` is the only section above it.
  - The layer list in `AGENTS.md` matches `CAMADAS` in
    `tests/test_camadas.py`.
  - The constitution's `Version` equals the newest line of its amendment
    log.
- **FR-12 Drift fixed:** `tech-stack.md` "Planned" table follows the ROADMAP
  order (2d PyPI + `uv`, 2e executables); the ROADMAP governance items are
  ticked; the maintainer's agent file matches `AGENTS.md`.

## 6. Acceptance criteria

- AC-1: The constitution has §8–§10, a version 1.1.0 header and a log with
  1.0.0 and 1.1.0.
- AC-2: `specs/release-process.md`, `CHANGELOG.md` and the README link
  exist; following the process for `v0.4.0` and `v0.5.0` creates two
  GitHub Releases whose notes match the changelog.
- AC-3: The three FR-11 checks pass, and each fails when its fact is changed
  on purpose (checked once, by hand).
- AC-4: `pytest`, `ruff check` and `ruff format --check` pass; CI is green.
- AC-5: No file under `sapyl/` changes; `--version` still prints 0.5.0.
