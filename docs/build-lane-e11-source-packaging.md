# E11 allowlisted source packaging wiring

Date: 2026-12-10. Separate workflow consumer of the native packaging audit.

- Branch: `fix/pilot-source-packaging`; worktree `roadmap-multi-helper-tests-package`.
- Depends on profile PR189, and native packaging PR187 source `37372a497094312fb31bcae71bbc74c421e869e0` (cherry-picked unchanged as ff658d9). No second package builder was written.
- Wiring commit: `9aa5eb4912c4da003bcc0a6cbe6c7520da4dbd30`; full suite **5,274 checks PASS in 89 seconds** at that source.
- Composed current source after reviewed profile/root module refresh: `9509ad0676fa20206b679ee974db03c846bde1b8`; 13 profile and 9 actual workflow-command checks PASS again. The earlier full count is not misattributed to this newer composition; exact-head CI provides the subsequent combined check.

The release workflow now calls `source_package.py build` then `check` for bot and updater, with the same numeric version and explicit output filenames. Broad folder ZIPs for these components are removed. The executable helper build remains unchanged and helper-source audit archives are never release assets. Literal workflow commands were parsed and executed against public allowlisted source into disposable ZIPs; no packaged module/binary was executed.

Native source-package coverage passes 35 checks, including private backup/log/lock/venv/testwow exclusion, unexpected/duplicate/case/path/link/device rejection, missing import closure and populated example credentials. Its original CI run48587676542 failed only the old fulfillment-queue fixture; this branch uses root's corrected integration and the full suite above passes. The source builder is explicitly included in the unpublished draft gate inventory; later source modules require reviewed inventory/allowlist changes.

Targets profile branch `fix/pilot-live-gate-profile` to keep this consumer diff separate. Root can integrate profile PR189, packaging prerequisite PR187 and the wiring commit in that order; do not duplicate the prerequisite files. **No GitHub publication, workflow dispatch, provider/Discord operation, private configuration read, executable launch, deployment or promotion occurred. E06 remains NOT RUN.**

Draft PR: https://github.com/Donaga/epu-guild-tools/pull/191. Initial publication head: 9a8aa2cd9bc59c4774372e7540494394a940d650. Profile dependency PR189 final source9fb255e passed exact-head CI run48589145231.

