# Catalog data

`examples/opportunities.json` contains 24 project-owned synthetic listings. They carry a demo indicator and use reserved example URLs. The examples cover all six categories and fixed, rolling, expired and unknown deadlines.

`examples/official-opportunities.json` holds 8 real programmes with original summaries and links to their official pages: Clarendon (Oxford), DAAD, Chevening, Erasmus Mundus Joint Masters, Fulbright Foreign Student Program, Stipendium Hungaricum, Türkiye Scholarships and Global Korea Scholarship. Codex checked the Oxford pages on 2026-12-02. Claude Code read the official pages listed in each record's `source_url` and `application_url` on 2026-12-02 for the other seven.

No record stores a fixed deadline. The pages either set dates per programme, per country or per local commission, or did not show the date for the next cycle. Known yearly windows are described in the summary text instead. All entries are `unverified`. A maintainer marks an entry verified only after comparing it with the official source, using `python -m app.cli verify-opportunity <slug>`, which records the timestamp. Bolashak, MEXT and the Swedish Institute scholarships were left out because their official pages could not be loaded during the check.

The original non-personal metadata in these files is dedicated under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). Third-party works and trademarks keep their own terms. See the [API reference](../docs/API.md) and [data policy](../DATA_POLICY.md).
