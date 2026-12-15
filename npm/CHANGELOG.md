# Changelog

## 0.1.1 — 2026-12-15

Corrections to 0.1.0, most of them found by a reader on 15 December 2026. Counts are
in the README, which is now filled in from the data file at build.

**Wrong in 0.1.0**

- `gemini/gemini-omni-1.1-flash` said 2026-12-03. Google's page says December 10, 2026.
  The mistake was in our record, not in litellm's file, which had 2026-12-10; 0.1.0
  listed the key as a disagreement. It now carries December 10 and agrees.
- `azure/gpt-35-turbo` said 2025-02-13, Retired. That is version 0301; the same row
  names version 0125 as its replacement. A key that stands for several versions now
  lists each version under `versions` with its own date and quoted row, and its
  top-level date is the newest version's. Where we hold no date for the newest
  version, **`retirement_date` is `null`** and `retirement_date_note` says why. Five
  keys that had a date in 0.1.0 are null now: `azure/gpt-35-turbo`,
  `azure/gpt-5-chat`, `azure/gpt-5.2-chat`, `azure/text-embedding-ada-002` and
  `azure_ai/claude-haiku-4-5`. Ten more keep the date they had and now list every
  version. Code that reads `retirement_date` must allow for null.
- Six OpenAI rows dated 2026-12-11 said `lifecycle_status` "Deprecated" after the date
  had passed. `lifecycle_status` is now "Retired" once the date is before the build
  date, and the packages work it out again on the day they are asked. The vendor's
  own word is kept in the new `lifecycle_status_as_printed`. The quoted row is
  unchanged: it is the row the date was read from.
- The README said the dated records with no key "name models no gateway in that file
  routes to". That was false. litellm dates many keys this file lacks, because we
  hold one record per model id and it is filed under one provider. The README now
  gives the count of litellm-dated keys that are and are not here.
- The README said every row quotes the sentence that states the date. Some quote the
  sentence that puts the model in scope of a notice whose date is in another
  sentence. Every row now carries `quote_states_the_date`, and the README gives the
  count.
- The README's counts of litellm's own file were written by hand and had gone stale.
  They are now computed from the snapshot, with the date it was read.

**Added**

- Bare ids the vendor's own row names beside a dated id, such as OpenAI's `gpt-5` and
  `o3` (`basis: "same_row"`).
- A second provider's own date for a model id we file under another provider, such
  as `azure/gpt-5-codex` and `gemini/gemini-2.5-pro` (`basis: "second_reading"`),
  used only where the quoted row was still on that provider's page on 15 December
  2026. `date_read` and `quote_confirmed_on_page` are in the row.
- Azure's dated-version keys, such as `azure/gpt-5-2025-08-07`, from the Version
  column of Microsoft's tables.
- `check()` has a `no_single_date` group; `noSingleDate()` / `no_single_date()` and
  `--no-single-date` list those keys. `coverage` and `built` are in the data file.

Still not covered, among others: `claude-opus-4-5` (Anthropic's own key),
`gemini/gemini-4-argon`. We hold no firm date from those providers' own pages.

## 0.1.0 — 2026-12-14

First release. 400 model keys in litellm's key space, each with a retirement
date read from the provider's own page, the sentence on that page, our record,
and what litellm's own `deprecation_date` says for the same key: 349 agree, 11
differ, 40 are dated here and nowhere in that file.

Built from 1,119 model lifecycle records by
`ops/packages/model-retirement-dates/build_data.py`, against a committed
snapshot of litellm's key list (`litellm-keys.json`, read 2026-12-14) so the
build is reproducible offline.
