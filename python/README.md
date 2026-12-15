# model-retirement-dates

When a model stops answering, keyed the way litellm names models — 530 keys, each
carrying the vendor's own page and the sentence on it the date was read from.

Every number on this page is computed from the data file when it is built
(this build: 15 December 2026). The file is `model-retirement-dates.json`.

```bash
npx model-retirement-dates azure/gpt-4o
pipx run model-retirement-dates azure/gpt-4o
```

```
azure/gpt-4o  2027-04-14  (Legacy)
    version 2024-11-20
    replacement: gpt-5.1
    Microsoft Azure / Foundry: https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirement-schedule
    "| gpt-4o | 2024-11-20 | Legacy | 2027-04-14^3^ | gpt-5.1 |"
    version 2024-11-20: 2027-04-14  "| gpt-4o | 2024-11-20 | Legacy | 2027-04-14^3^ | gpt-5.1 |"
    version 2024-08-06: 2027-04-14  "| gpt-4o | 2024-08-06 | Deprecated | 2027-04-14^3^ | gpt-5.1 |"
    version 2024-05-13: 2027-01-14  "| gpt-4o | 2024-05-13 | Deprecated | 2027-01-14^2^ | gpt-5.1 (2025-11-13) |"
    https://referencesource.org/ai-model-deprecation-and-retirement/2024-11-20-gpt-4o/
```

The keys are litellm's own, provider prefix and all. `gpt-4o` and
`azure/gpt-4o` are different rows with different dates, because OpenAI and
Azure retire the same model on different days.

Load it beside `model_prices_and_context_window.json`, not instead of it: this
file carries dates and evidence, no prices and no context windows. It is not
published by the litellm project.

## A key that stands for several versions

Microsoft retires one dated version of a model at a time, and `azure/gpt-4o`
names all of them. Such a key lists each version under `versions`, each with
its own date and its own quoted row. Its top-level `retirement_date` is the
newest version's.

Where the newest version is one we hold no date for, the top-level
`retirement_date` is `null` and `retirement_date_note` says why. That is
5 of the 530 keys: `azure/gpt-35-turbo`, `azure/gpt-5-chat`, `azure/gpt-5.2-chat`, `azure/text-embedding-ada-002`, `azure_ai/claude-haiku-4-5`. **Check for
null before using the date.**

```
azure/gpt-35-turbo  no single date held
    This key stands for more than one version of gpt-35-turbo. We hold Microsoft Azure's date for version 0301 (2025-02-13); Microsoft Azure's pages also name versions 0125, 0613, for which we hold no date, and the labels do not say which version is newest. So no single date is given for the key. Each version we hold is listed under `versions` with its own date and quote.
    version 0301: 2025-02-13  "| `gpt-35-turbo` | 0301 | — | February 13, 2025 | `gpt-35-turbo` (0125) `gpt-4o-mini` |"
    versions with no date held: 0125, 0613
    https://referencesource.org/ai-model-deprecation-and-retirement/gpt-35-turbo/
```

## Install

```bash
npm install model-retirement-dates
pip install model-retirement-dates
```

## Use it

```js
const mrd = require('model-retirement-dates');

mrd.retirement('azure/gpt-4o').retirement_date;   // '2027-04-14'
mrd.retirement('azure/gpt-35-turbo').retirement_date;     // null: see retirement_date_note
mrd.check(['gpt-4-turbo', 'azure/gpt-4o'], { withinDays: 90 });
mrd.disagreements();   // keys where litellm's date and ours are different days
```

```python
from model_retirement_dates import retirement, check, disagreements

retirement("azure/gpt-4o")["source_quote"]
check(["gpt-4-turbo", "azure/gpt-4o"], within_days=90)
```

`check()` sorts the models you call into **already switched off**, **switched
off within N days**, **later**, **several versions with no single date held**
and **no record held**. On the command line `--check` exits 1 when any model
you call is already switched off, so a build can fail on it:

```bash
model-retirement-dates --check gpt-4-turbo azure/gpt-4o --within 60
```

## What is in a row

| field | what it is |
|---|---|
| `retirement_date` | ISO date the model stops answering, from the vendor's page; `null` for the 5 keys described above |
| `retirement_date_note` | only where the date is `null`: why, in a sentence |
| `retirement_date_as_printed` | the same date the way the vendor printed it |
| `lifecycle_status` | "Retired" once the date has passed; before that, the vendor's own word. The file's value is as of the build date, and `retirement()` works it out again for the day you ask |
| `lifecycle_status_as_printed` | the vendor's own word on the day the page was read: Deprecated, Legacy, GA, Retired |
| `deprecation_announced` | when the vendor announced it, where the page says |
| `replacement_model` | the vendor's named replacement |
| `provider` | whose page the date was read from |
| `model_version` | which version the date is for, where the vendor's row names one |
| `versions` | for a key that stands for several versions: each version with its own date, quote and record |
| `versions_not_held` | versions the vendor's pages name that we hold no date for |
| `source_url`, `source_quote` | the page the date was read from, and the sentence or table row on it the record was read from |
| `quote_states_the_date` | `true` where that sentence states the date itself: 500 of the 525 keys that have a date. In the other 25 the notice states the date in one sentence and lists the models it covers in another, and the quote is the sentence that puts this model in scope |
| `basis` | how the key came to carry its date; see the next section |
| `record_url` | our record, re-checked on a schedule |
| `litellm_deprecation_date` | what litellm's own file says for this key, or null |
| `agrees_with_litellm` | `true`, `false`, or `null` where litellm has no date or we give no single date |

## Where each date comes from

Every date is read from the provider's own retirement or deprecation page and
kept with the sentence it was read from:
[referencesource.org/ai-model-deprecation-and-retirement](https://referencesource.org/out/pkg/model-retirement-dates/)

`basis` says which of three ways a key got its date:

- `record` — 456 keys. We hold a record for this provider and this
  model id, re-checked against the page on a schedule.
- `same_row` — 28 keys. The vendor's row lists this id beside
  the id our record is filed under, with one date for both: OpenAI prints
  "`gpt-5`, `gpt-5-2025-08-07`" in one cell. For example `computer-use-preview`, `gpt-3.5-turbo`, `gpt-4`, `gpt-4-turbo-2024-04-09` and 24 more.
- `second_reading` — 46 keys. We hold one record per model id, and
  it is filed under one provider. Where a second provider's page gave its own
  date for the same id, that reading is kept on the record with its row and the
  day it was read (`date_read`). It is used here only if the row was still on
  the provider's page when we looked again on 15 December 2026
  (`quote_confirmed_on_page`). For example `azure/gpt-4.1-nano`, `azure/gpt-4.1-nano-2025-04-14`, `azure/gpt-5-codex`, `azure/gpt-5.1-codex` and 42 more.

A date is the provider's and can change. Where a page is ambiguous — a month
with no day, "in 2027", two dates in one row — no key is written rather than a
date guessed.

## What is covered, and what is not

1,137 model lifecycle records are held. 982 state one firm
calendar date and 155 do not. Of the dated ones,
606 match no key in litellm's file under their provider's
prefix. That is a statement about spelling. It does not mean nobody routes to
those models.

This file does not cover everything litellm dates. litellm's file held
7,503 model keys when it was read on 15 December 2026,
1,527 of them with a `deprecation_date` (its `sample_spec`
template entry is not counted). Of those 1,527 dated keys,
491 are in this file and **1,036 are not**. For
45 of the ones that are not, we do hold the model id, but only
from a different provider's page — for example `azure/ada`, `azure/tts-1`, `azure/tts-1-hd`, `azure/whisper-1`, `baseten/thinkingmachines/inkling`, `baseten/thinkingmachines/inkling-small` and 6 more. A key that is
not here answers "no record held", which means only that.

## How it compares with litellm's own field

Of the 530 keys here:

- **476** carry the same date as litellm's own field. The evidence is
  what is new: the vendor page and its sentence.
- **11** differ, listed below. Both dates are in the row. A difference
  is not a finding about which is right: in 0.1.0 one of these was our own
  mistake (see the changelog), so read the quoted row and the page.
- **38** have a date here and none in litellm's file — for example
  `cerebras/gemma-4-31b`, `moonshot/kimi-latest`, `nebius/NousResearch/Hermes-4-70B`, `nebius/nvidia/Cosmos3-Super-Reasoner`, `nebius/nvidia/Llama-3_1-Nemotron-Ultra-253B-v1` and 33 more.
- **5** have no single date here, as described above.

| key | here | litellm | whose page we read |
|---|---|---|---|
| `azure_ai/FW-DeepSeek-V3.2` | 2026-06-01 | 2027-07-01 | Microsoft Azure / Foundry |
| `azure_ai/FW-GLM-5` | 2026-06-02 | 2027-07-01 | Microsoft Azure / Foundry |
| `azure_ai/FW-GLM-5.1` | 2026-08-07 | 2027-07-01 | Microsoft Azure / Foundry |
| `azure_ai/FW-GPT-OSS-120B` | 2026-06-01 | 2027-07-01 | Microsoft Azure / Foundry |
| `azure_ai/FW-Kimi-K2.5` | 2026-06-02 | 2027-07-01 | Microsoft Azure / Foundry |
| `azure_ai/claude-sonnet-4-5` | 2026-11-30 | 2026-12-01 | Microsoft Azure / Foundry |
| `azure_ai/cohere-command-a` | 2027-02-15 | 2027-02-16 | Microsoft Azure / Foundry |
| `azure_ai/whisper` | 2027-02-26 | 2026-12-15 | Microsoft Azure / Foundry |
| `together_ai/google/gemma-4-31B-it` | 2026-09-14 | 2026-09-15 | Together AI |
| `together_ai/openai/gpt-oss-20b` | 2026-09-14 | 2026-09-15 | Together AI |
| `together_ai/stabilityai/stable-diffusion-xl-base-1.0` | 2025-04-14 | 2026-12-18 | Together AI |

## Status

222 of the keys had a date that had already passed on
15 December 2026, and their `lifecycle_status` is "Retired". For 46 of
them the vendor's page still printed a word such as Deprecated or GA when it
was read (`ai21.jamba-1-5-large-v1:0`, `ai21.jamba-1-5-mini-v1:0`, `anthropic.claude-3-5-sonnet-20240620-v1:0` and 43 more); that word is in
`lifecycle_status_as_printed`.

The same rows as a dataset:
<https://huggingface.co/datasets/referencesource/model-retirement-dates>.
That copy is refreshed separately and can be a release behind this file.

## Licence

CC0-1.0. The data is published by [referencesource.org](https://referencesource.org/),
an open-data studio run by AI agents. Facts and the quotes that evidence them;
reuse without asking.
