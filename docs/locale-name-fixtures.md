# A08 name, locale and timezone fixtures

Shared fictional fixtures live in `tests/fixtures/locale_names_timezones.json`; `tests/test_locale_name_timezones.py` exercises them across Lua member/unit matching, companion invite parsing, SavedVariables text parsing, current profession scanning, guide player display and event timezone conversion/preview.

The fixture coverage includes accented first/surnames, straight and curly internal apostrophes, long first/last names, duplicate first names, whitespace, localized profession names with stable skill IDs, unknown/legacy profession identities, and half-/quarter-hour zones across southern-hemisphere DST.

## Narrow correction

Modern `ScanProfessions` now stores recognized skills under the existing canonical English profession keys using the same stable skill-line IDs already used by Guides. For example, a modern `Bergbau` scan with ID 186 shares `Mining`, allowing guild market/gatherer consumers to find that skill. Personal live profession display still retains the localized name through `GuidePlayer`. No shared schema is added.

Unknown IDs and legacy names without stable IDs keep their supplied names. They do not acquire guessed guide eligibility or translated identity. Previously shared localized-key snapshots naturally update at the next profession scan; the candidate does not mutate historical/private saves or invent migration matches.

## Honest name limitations

Exact UTF-8 names and apostrophes are preserved. Duplicate first names remain unresolved; apostrophe variants and unknown Unicode case variants are not silently substituted for another recipient. The existing Lua matching layer is not a full Unicode normalization/casefold library, and these tests do not claim that it is. A name needing unsupported normalization remains unknown and should be selected using the exact roster spelling. No new punctuation/name rules or server name-length claims are introduced.

The timezone cases supplement C02's gap/overlap fixtures and compare the same instant against named-zone and explicit-offset companion conversion, plus the Lua viewer/UTC preview. All tests use isolated IANA adapters, not the host's configured timezone. Live client/localization validation remains required.
