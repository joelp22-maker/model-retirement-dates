# Changelog

## 0.1.0 — 2026-12-14

First release. 400 model keys in litellm's key space, each with a retirement
date read from the provider's own page, the sentence on that page, our record,
and what litellm's own `deprecation_date` says for the same key: 349 agree, 11
differ, 40 are dated here and nowhere in that file.

Built from 1,119 model lifecycle records by
`ops/packages/model-retirement-dates/build_data.py`, against a committed
snapshot of litellm's key list (`litellm-keys.json`, read 2026-12-14) so the
build is reproducible offline.
