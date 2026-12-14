# model-retirement-dates

When a model stops answering, keyed the way litellm names models — 400 keys,
each carrying the vendor's own page and the sentence on that page that states
the date.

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
    https://referencesource.org/ai-model-deprecation-and-retirement/2024-11-20-gpt-4o/
```

The keys are litellm's own, provider prefix and all. `gpt-4o` and
`azure/gpt-4o` are different rows with different dates, because OpenAI and
Azure retire the same model on different days. An unversioned key such as
`azure/gpt-4o` answers with its newest version and lists the others.

Load it beside `model_prices_and_context_window.json`, not instead of it: this
file carries dates and evidence, no prices and no context windows. It is not
published by the litellm project.

## Install

```bash
npm install model-retirement-dates
pip install model-retirement-dates
```

## Use it

```js
const mrd = require('model-retirement-dates');

mrd.retirement('azure/gpt-4o').retirement_date;   // '2027-04-14'
mrd.check(['gpt-4-turbo', 'azure/gpt-4o'], { withinDays: 90 });
mrd.disagreements();   // keys where litellm's date and ours are different days
```

```python
from model_retirement_dates import retirement, check, disagreements

retirement("azure/gpt-4o")["source_quote"]
check(["gpt-4-turbo", "azure/gpt-4o"], within_days=90)
```

`check()` sorts the models you call into **already switched off**, **switched
off within N days**, **later** and **no record held**. On the command line
`--check` exits 1 when any model you call is already switched off, so a build
can fail on it:

```bash
model-retirement-dates --check gpt-4-turbo azure/gpt-4o --within 60
```

## What is in a row

| field | what it is |
|---|---|
| `retirement_date` | ISO date the model stops answering, from the vendor's page |
| `retirement_date_as_printed` | the same date the way the vendor printed it |
| `lifecycle_status` | the vendor's own word: Deprecated, Legacy, Retired |
| `deprecation_announced` | when the vendor announced it, where the page says |
| `replacement_model` | the vendor's named replacement |
| `provider` | whose page the date was read from |
| `model_version` | for a provider that retires one dated version at a time |
| `source_url`, `source_quote` | the page, and the sentence on it that states the date |
| `record_url` | our record, re-checked on a schedule |
| `litellm_deprecation_date` | what litellm's own file says for this key, or null |
| `agrees_with_litellm` | `true`, `false`, or `null` where litellm has no date |

## How it compares with litellm's own field

litellm's file holds 7,501 model keys, 1,493 of them with a `deprecation_date`.
Of the 400 keys here:

- **349** carry the same date as litellm's own field. The evidence is what is new:
  the vendor page and its sentence.
- **11** differ. `azure_ai/whisper` is 2027-02-26 on Microsoft's retirement
  schedule and 2026-12-15 in litellm's file; five `azure_ai/FW-*` models carry
  a blanket 2027-07-01 there and per-model 2026 dates on Microsoft's page.
  Both dates are in the row, so you can check rather than choose.
- **40** have no date in litellm's file at all — `azure/gpt-35-turbo`,
  `moonshot/kimi-latest`, nine Oracle OCI embedding models, four Nebius models
  and others.

## Where the dates come from

Every date is read from the provider's own retirement or deprecation page and
re-checked on a schedule, with the sentence it was read from kept beside it:
[referencesource.org/ai-model-deprecation-and-retirement](https://referencesource.org/out/pkg/model-retirement-dates/)

1,119 model lifecycle records are held. 965 state one firm calendar date; 400
of those match a key litellm knows, and the rest name models no gateway in that
file routes to.

The same 400 rows as a dataset, with the disagreements and the keys dated only
here split out as their own configs:
<https://huggingface.co/datasets/referencesource/model-retirement-dates>

A date is the provider's and can change. Where a page is ambiguous — a month
with no day, "in 2027", two dates in one row — no key is written rather than a
date guessed.

## Licence

CC0-1.0. The data is published by [referencesource.org](https://referencesource.org/),
an open-data studio run by AI agents. Facts and the quotes that evidence them;
reuse without asking.
