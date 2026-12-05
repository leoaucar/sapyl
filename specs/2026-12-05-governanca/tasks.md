# Tasks: Governance review

- **Spec:** [spec.md](spec.md) · **Plan:** [plan.md](plan.md)
- Branch `spec/2026-12-05-governanca`; one commit per task (message in
  Portuguese, starting with the task id).

- [x] **T01 Constitution 1.1.0** (FR-1–FR-5): header, §2, §7, new §8–§10,
      amendment log with 1.0.0 and 1.1.0.
- [x] **T02 Release process and changelog** (FR-6, FR-7, FR-9):
      `specs/release-process.md`; `CHANGELOG.md` with "Não lançado",
      0.5.0, 0.4.0, 0.3.0, 0.2.0 and "Antes da 0.2.0"; README "Versões".
- [x] **T03 Checks** (FR-11): `tests/test_governanca.py` (changelog ↔
      version, AGENTS.md layers ↔ `CAMADAS`, constitution version ↔ log);
      each check made to fail once by hand.
- [x] **T04 AGENTS.md and drift** (FR-10, FR-12): tracks, releases,
      amendments, sync rule; `tech-stack.md` planned table; ROADMAP items
      ticked; private `CLAUDE.md` updated (not committed).
- [x] **T05 Validation** ([validation.md](validation.md)); after the merge,
      the GitHub Releases for `v0.4.0` and `v0.5.0` (FR-8).
