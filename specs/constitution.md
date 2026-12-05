# Constitution — SAPyL (formerly sapl_scrap)

- **Version:** 1.1.0
- **Ratified:** 2026-10-24
- **Last amended:** 2026-12-05

Non-negotiable principles for every spec, plan and change in this project.
A spec or plan that conflicts with one of these must say so explicitly and
justify the exception.

## 1. No silent data loss
- A request that fails (network error, timeout, HTTP status ≠ expected) is
  **never** recorded as if it were valid data.
- Every failure is recorded with a reason and reported at the end of a run.
- A run that finishes with failures must say so clearly; "it finished" must
  never be confused with "it got everything".

## 2. Respect the servers
- SAPL sites are public infrastructure run by small legislative houses.
  We stay within their published or observed limits (today: **35 requests per
  minute per site**).
- Limits are enforced **per site**. Speed comes from working on several sites
  at once, never from pushing a single site harder.
- Many houses share one server (most are hosted by Interlegis), so each
  server also has a ceiling, summed over its houses, that is lowered when
  the server starts refusing requests.
- `Retry-After` is always honoured.

## 3. Runs are resumable and idempotent
- Interrupting a run and starting it again must not repeat completed work nor
  duplicate results.
- Each legislative matter (*matéria*) is identified by a stable key
  (house + SAPL id), not by row position.

## 4. Tests ship with every spec
- Every spec includes automated tests (`pytest`) for the behaviour it adds or
  changes. A spec is not done until its tests pass.
- Tests run **offline**: they use saved HTML pages and fake HTTP responses,
  never the real SAPL sites.
- Real-network checks are part of a spec's *validation*, not of the test suite.

## 5. Keep it simple and usable by researchers
- The primary users are researchers, not developers. Output stays in plain
  files they can open (CSV/Excel) until a spec explicitly changes that.
- Prefer the standard library and the existing dependencies. A new dependency
  needs a reason written in the plan.
- Small, readable modules over frameworks.

## 6. Observable runs
- Progress and errors go to the terminal **and** to a log file inside the
  project folder.
- The end of every run prints a summary: what was done, what failed, where the
  results are.

## 7. Conventions
- Code identifiers, comments, user-facing messages, README, ROADMAP and
  CHANGELOG are in **Portuguese**. Specs, this constitution, the release
  process and `AGENTS.md` are in **English**.
- Every change follows one of the tracks in §10. Releases follow
  [`release-process.md`](release-process.md).
- Commits do not include AI co-author trailers.
- The project is free software under **AGPL-3.0** (`LICENSE`), with credits
  in `AUTHORS.md`. New dependencies must have AGPL-compatible licenses.

## 8. Installable and usable without a terminal background
The people SAPyL is for are researchers who use spreadsheets and a web
browser but have never used a terminal, `git` or Python. The program must
become something they can install and use on their own.
- **Now** (until the first release with executables, ROADMAP Phase 2e): no
  change may make installing or everyday use harder for them. A spec that
  touches installation or user-facing behaviour says how it affects them.
- **From the first release with executables:** installing, updating and
  everyday use (new project, resume, update, authors and procedure, opening
  the results, changing the work folder) must not require typing commands
  or editing files other than the input spreadsheets. A spec that adds a
  user-facing feature says how they reach it, and its validation includes a
  check in their conditions (method set by Phase 2f).

## 9. Amending this constitution
- Only the maintainer approves an amendment.
- An amendment goes through a full spec (§10); a PATCH may use the light
  track.
- Versions: **MAJOR** = a principle removed or weakened; **MINOR** = a
  principle added or a rule widened; **PATCH** = wording, clarifications or
  facts brought up to date without changing a rule.
- Every amendment updates the header and adds a row to the log below. In
  the same change, `AGENTS.md`, `tech-stack.md` and the maintainer's private
  agent file are checked and brought in line.

## 10. Change tracks
Every change follows one track. When in doubt, take the heavier one.

| Track | When | How |
|-------|------|-----|
| **Full spec** | New or changed behaviour, a new dependency, packaging, CI, data formats, the site's scripts, a MINOR or MAJOR amendment | `specs/<yyyy-mm-dd>-<slug>/` with `spec.md` → `plan.md` → `tasks.md` → `validation.md`, written in that order, none implemented ahead of its approval. Spec and plan are committed to `main` once the plan is finished; implementation on branch `spec/<yyyy-mm-dd>-<slug>`, one commit per task; merged into `main` only after `validation.md` passes |
| **Fix** | Behaviour that contradicts an approved spec or the README (a bug), with no new behaviour | Branch `fix/<slug>`; first a test that fails because of the bug; commit `Correção: …`; tests and lint pass; when the bug needs the real sites or a terminal to show, a check in those conditions (real sites only with the maintainer's go-ahead); merge commit `Merge: correção …`; a line in `CHANGELOG.md` |
| **Light** | Only documentation (ROADMAP, README, site text, wording of specs, comments, docstrings) or a PATCH amendment | Directly on `main`; a commit message that says what changed and why; tests and lint pass. Nothing under `sapyl/`, `tests/`, `.github/`, `docs/*.js` or `pyproject.toml` changes except comments and docstrings |

## Amendment log

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-10-24 | Principles 1–7 ([runtime improvements](2026-10-24-runtime-improvements/spec.md)); name SAPyL and AGPL-3.0 added 2026-10-27, before versioning |
| 1.1.0 | 2026-12-05 | §8 non-technical users, §9 amendments, §10 change tracks; §2 per-server ceiling; §7 shortened ([governance review](2026-12-05-governanca/spec.md)) |
