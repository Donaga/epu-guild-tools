# Candidate source packaging audit

Audited source: integration `525f61e2c5a242b2b4e23e644ff9bf0a42476112` (already includes launcher `9cc818b`). Candidate version 0.44.0 is unreleased; this audit neither publishes nor installs anything. No private configuration, installed addon/helper folder or live provider files were read. No EXE was executed.

## Findings and focused contract

The existing broad companion `zip -r` exclusions cover live config/state/items and Python caches, but not documented `state.json.bak`, bot locks/logs, `.venv`, private connection/backups or unexpected files. A fresh Actions checkout avoids most local leftovers; that does not establish a safe general source packaging contract. The new `tools/source_package.py` explicitly reads only public filenames and checks exact archive membership. Unlisted local files are never opened. It rejects extra ZIP entries, duplicates/case collisions, unsafe paths, symlinks/special member types, missing modules, unlisted Python dependencies, populated example credentials, malformed text and helper metadata mismatch.

The source checker parses Python ASTs without importing/executing packaged modules. It checks local import closure plus known stdlib/Discord imports, not runtime compatibility, arbitrary embedded-secret detection or frozen-binary discovery. New legitimate modules/dependencies need an explicit allowlist change. Existing public source files still require code review; this is not a claim that filename filtering can detect every secret embedded in code.

Commands (the output directory must already exist; an existing archive is never overwritten):

```text
python tools/source_package.py build --component bot --archive OUTPUT/epu-discord-0.44.0.zip --version 0.44.0
python tools/source_package.py check --component bot --archive OUTPUT/epu-discord-0.44.0.zip --version 0.44.0
python tools/source_package.py build --component updater --archive OUTPUT/EPU-Updater-0.44.0.zip --version 0.44.0
python tools/source_package.py build --component helper-source --archive OUTPUT/EPU-Sync-Helper-SOURCE-AUDIT-0.44.0.zip --version 0.44.0
```

`--root CHECKOUT` optionally selects an explicit source checkout. Build validates its TOC version; helper-source also validates `helper-version.json`. A standalone bot/updater ZIP has no embedded authoritative release version: its check's version label does not establish provenance. E11 still binds source commit and exact retained asset hashes. **helper-source is an inspectable source-only audit bundle, never the Windows executable helper release asset.** It must not be uploaded as `EPU-Sync-Helper-0.44.0.zip` or passed to the five-asset pilot inventory. E11's owner can wire bot/updater build+check into the prerelease workflow; this branch intentionally does not alter E11 workflows/promotion tools.

## Source audit results

- Addon TOC: 101 distinct loaded entries at the audited head; every TOC/XML-loaded file present in the disposable stamped addon ZIP. `OptionalAddons` precedes its consumers; `Community` precedes polls; `ImportOutcomes` precedes `Discord`; `MemberMail` precedes claim wrappers; corresponding models precede loaded UI modules. Interface entries remain 16001/11509. Full restart is required after eventual new-file installation.
- Helper: `helper.py` statically imports `import_outcomes`; `shared_bridge.py` statically imports `import_evidence`; recovery imports `saved_backup`, which imports `epu_core`. The build script supplies both `--paths sync-helper` and `--paths epu-discord`; no dynamic-import/hidden-import discovery gap was found. The source audit bundle contains all 11 required source/metadata/doc files. This does **not** certify a newly built frozen executable. Existing CI packaging evidence is separate; this audit ran no PyInstaller binary or helper EXE.
- Bot: all 18 allowlisted public source/script/config-template files included, including `import_evidence.py`. Python sources parse and their local dependency closure is present. Configuration template keeps placeholder token, empty helper connections/account and API credential.
- Updater: all five public source/script/readme files included. Ten native PowerShell fixture checks passed: staged installation, legacy inbox preservation, obsolete-file removal, recovery backup, lock release, missing-file rejection, failed-update preservation, syntax and safe supervisor line. Only a disposable scratch AddOns tree was changed; no actual installation was touched. `EPUGuild_Inbox` remains outside the addon source ZIP.
- Version: source TOC and helper metadata both 0.44.0; disposable addon archive has exactly one matching release stamp. Packaging source does not advance stable or complete E06.

Inspectable disposable artifacts were built under `C:/Users/Owner/AppData/Local/Temp/epu-source-packaging-audit-nxfds0fv`: addon, bot source, updater source and explicitly named helper SOURCE-AUDIT ZIP, plus `source-audit.json` recording exact source commit, file counts, sizes and SHA256. Their timestamps/hashes describe that one build; they are not released assets or a future promotion manifest.

Automated validation includes source-package privacy/adversarial fixtures, existing 18 addon-package checks, 32 importer-receipt checks and the ten native updater checks. Full exact-head regression/CI results are recorded in the focused draft PR. Remaining live/frozen-client/provider, private-account restoration, real UI/native action, clean-volunteer install and release promotion gates are **NOT RUN**. No stable addon/bot/helper or private folders were changed.

Follow-up: extracted bot README links now point to public GitHub guides instead of absent sibling folders; source-package checks reject unresolved relative documentation links. The addon ZIP checker now explicitly rejects duplicate/case-colliding names, parent/absolute paths, Windows separators/streams/devices/trailing aliases/control characters, and symbolic/special members while retaining ordinary directory entries. Inspection never extracts archive members. Two unrelated inherited fixtures were aligned with already-integrated weak-registry counting and guild-bound claim semantics; no production behavior was weakened to obtain a pass.
