# Release process — SAPyL

How a new version of SAPyL is numbered, recorded and published. Part of the
[constitution](constitution.md) (§7, §10). Tagging, pushing and publishing
are outward-facing: each needs the maintainer's go-ahead.

## Version numbers

- [Semantic Versioning](https://semver.org/), still in `0.x`:
  - **MINOR** (`0.5.0` → `0.6.0`): a merged spec with changes users can see.
  - **PATCH** (`0.5.0` → `0.5.1`): one or more fixes (fix track).
  - Light-track changes (documentation only) do not make a release.
  - While in `0.x`, a MINOR may change how things work (file layout,
    questions); the changelog says what changed and what the user has to do.
- The only place the number is written is `sapyl/__init__.py`
  (`__version__`); `pyproject.toml` reads it from there.

## Changelog

- `CHANGELOG.md`, in Portuguese, newest first. On top, `## [Não lançado]`
  collects what was merged and not released yet (may be empty).
- Each release has `## [X.Y.Z] - AAAA-MM-DD` with the groups that apply:
  **Novidades**, **Mudanças**, **Correções**, **Removido**. Write for the
  researcher: what changes for them and what, if anything, they must do.
  Link the spec.
- `tests/test_governanca.py` checks that the version in `sapyl/__init__.py`
  is the newest dated section.

## Steps

1. **On the branch, last commit before the merge:** bump `__version__`,
   move the `[Não lançado]` items (plus this change) into a new dated
   section, update README and the site if they describe the changed
   behaviour. Commit message `Versão X.Y.Z: …`.
2. **Before the merge:** `validation.md` passed (spec track) or the fix
   check is done (fix track); tests and lint pass.
3. **Merge** into `main` (with the maintainer's go-ahead); wait for CI on
   `main` to be green; `sapyl --version` prints the new number.
4. **Tag:** annotated, one-line summary in Portuguese:

   ```bash
   git tag -a vX.Y.Z -m "SAPyL X.Y.Z: <resumo>"
   git push origin vX.Y.Z
   ```

5. **GitHub Release** with the changelog section as notes:

   ```bash
   V=X.Y.Z
   awk -v v="$V" '$0 ~ "^## \\[" v "\\]" {f=1; next} /^## \[/ {f=0} f' CHANGELOG.md > /tmp/notas.md
   gh release create "v$V" --title "SAPyL $V" --notes-file /tmp/notas.md --verify-tag
   ```

6. **PyPI:** publishing the GitHub Release starts the workflow `publicar`
   (`.github/workflows/publicar.yml`). It checks that the tag is
   `v` + `__version__`, builds, runs `twine check --strict`, installs the
   wheel with uv, and uploads to PyPI with Trusted Publishing in the
   GitHub environment `pypi`. Approve the environment when GitHub asks
   (the maintainer is its required reviewer). Then check
   `https://pypi.org/project/sapyl/X.Y.Z/` and, in a clean environment,
   `uv tool install --python 3.12 sapyl==X.Y.Z` and `sapyl --version`.
   - If the workflow failed **before** PyPI accepted the files, fix the
     cause (fix track) and re-run the workflow for the same Release.
   - A version already on PyPI can never be uploaded again, even after
     deleting it there: a broken release is fixed by a new PATCH version.
   - Rehearsal: run `publicar` by hand (`destino: testpypi`) on the branch
     before the merge; it uploads `X.Y.Z.dev<run number>` to TestPyPI and
     never to PyPI.
   - Accounts (once): a *trusted publisher* for `publicar.yml` on pypi.org
     (environment `pypi`) and test.pypi.org (environment `testpypi`), and
     the two environments in the GitHub repository settings.
7. **Later phases add steps here:** build the executables in CI and attach
   them to the Release (Phase 2e).

## After a release

- ROADMAP: the phase's situation line names the version.
- If something is wrong in the published notes, edit the Release and the
  changelog in one light-track commit; never move or reuse a tag. A broken
  release is fixed by a new PATCH version.
