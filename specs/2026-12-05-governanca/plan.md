# Plan: Governance review

- **Spec:** [spec.md](spec.md)
- **Status:** Approved 2026-12-05

## 1. Approach

Documents only, plus one small test file. Work on branch
`spec/2026-12-05-governanca`; one commit per task. No dependency, no code
under `sapyl/`, no version bump (FR-6: a docs-only change does not release).

## 2. Files

| File | Change |
|------|--------|
| `specs/constitution.md` | Header (version, dates); §2 per-server ceiling; §7 shortened, pointing to §10 and the release process; new §8 (non-technical users), §9 (amending), §10 (change tracks); amendment log |
| `specs/release-process.md` | New (FR-6) |
| `CHANGELOG.md` | New (FR-7), Portuguese |
| `README.md` | Section "Versões" with the link to `CHANGELOG.md` and the Releases page (FR-9) |
| `AGENTS.md` | Tracks, releases, amendments, sync rule (FR-10); layer line unchanged unless it differs from `CAMADAS` |
| `specs/tech-stack.md` | "Planned" table in ROADMAP order (FR-12) |
| `ROADMAP.md` | Governance items ticked |
| `tests/test_governanca.py` | New (FR-11) |
| `CLAUDE.md` | Private, not committed: same changes as `AGENTS.md` |

## 3. Decisions

- **D1 Where the tracks live.** In the constitution (§10), because the rule
  "do not implement ahead of the approved document" is constitutional and
  the tracks are its exceptions. `AGENTS.md` summarises them.
- **D2 Release process in `specs/`, in English.** It is a process document
  for the maintainer and agents, like the constitution; the changelog, read
  by users, is in Portuguese.
- **D3 Changelog format.** The structure of *Keep a Changelog* with
  Portuguese headings, because researchers read it on the Releases page.
  Sources for past entries: merge commits, spec "Goals", tag messages and
  the ROADMAP. Dates: the commit that set the version (0.2.0 2026-10-27,
  0.3.0 2026-10-30, 0.4.0 2026-10-30, 0.5.0 2026-12-05).
- **D4 Checks parse plain text.** `test_governanca.py` reads the files with
  regular expressions, so the formats are fixed:
  - changelog sections `## [X.Y.Z] - AAAA-MM-DD` and `## [Não lançado]`;
  - constitution header line `- **Version:** X.Y.Z` and log rows
    `| X.Y.Z | AAAA-MM-DD | … |`;
  - `AGENTS.md` layer line: groups separated by `→`, modules in a group by
    `/`, inside one backtick span per group.
  An AST read of `tests/test_camadas.py` gets `CAMADAS` without importing
  test modules into each other.
- **D5 GitHub Releases after the merge.** `gh release create v0.4.0
  --notes-file <entry>` and the same for `v0.5.0`, with the notes cut from
  `CHANGELOG.md` by a few lines of shell (also written into the release
  process, so the next release uses the same command). Needs the
  maintainer's go-ahead (it is outward-facing).

## 4. Risks

- Changelog entries for past versions may miss something: they are written
  from the merge commits and specs, and reviewed by the maintainer in the
  validation.
- The light track could be used to skip review of a real change: its limit
  is a list of paths that must not change, which a reviewer can check with
  `git diff --stat`.
