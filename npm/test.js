'use strict';
// Run: node test.js
const assert = require('assert');
const d = require('./index.js');

let n = 0;
function t(name, fn) { fn(); n += 1; process.stdout.write(`ok ${name}\n`); }

function evidenced(r, label) {
  assert.match(r.retirement_date, /^\d{4}-\d{2}-\d{2}$/, label);
  assert.ok(r.source_url && /^https?:\/\//.test(r.source_url), label);
  assert.ok(r.source_quote && r.source_quote.length > 3, label);
  assert.ok(r.record_url && r.record_url.startsWith('https://referencesource.org/'), label);
}

t('every entry carries a date with its page and sentence, or says why it has no single date', () => {
  for (const r of d.all()) {
    assert.ok(r.provider, r.key);
    if (r.retirement_date === null) {
      assert.ok(r.retirement_date_note && r.retirement_date_note.length > 40, r.key);
      assert.ok((r.versions || r.records || []).length > 0, r.key);
    } else {
      evidenced(r, r.key);
    }
    for (const v of r.versions || r.records || []) evidenced(v, `${r.key} ${v.model_version}`);
  }
});

t('the provider prefix is kept: azure/gpt-4o is not gpt-4o', () => {
  const az = d.retirement('azure/gpt-4o');
  assert.ok(az, 'azure/gpt-4o is held');
  assert.strictEqual(az.provider, 'Microsoft Azure / Foundry');
  assert.ok(d.keys().some((k) => k.indexOf('/') === -1), 'bare keys are held too');
});

t('a key for several versions lists each one and answers with the newest', () => {
  const az = d.retirement('azure/gpt-4o');
  assert.ok(az.versions.length >= 2);
  assert.strictEqual(az.versions[0].model_version, az.model_version);
  assert.strictEqual(az.versions[0].retirement_date, az.retirement_date);
  for (const v of az.versions) assert.ok(v.model_version <= az.model_version);
});

t('one old version does not speak for the whole key', () => {
  // 0.1.0 said azure/gpt-35-turbo retired 2025-02-13. That is version 0301.
  const r = d.retirement('azure/gpt-35-turbo');
  assert.strictEqual(r.retirement_date, null);
  assert.ok(r.versions.some((v) => v.model_version === '0301'));
  assert.ok(r.versions_not_held.includes('0125'));
  const c = d.check(['azure/gpt-35-turbo'], { asOf: '2026-12-15' });
  assert.strictEqual(c.retired.length, 0);
  assert.strictEqual(c.no_single_date.length, 1);
  assert.strictEqual(d.noSingleDate().length, d.counts.keys_with_no_single_date);
});

t('the status follows the date, and the vendor word is kept', () => {
  const before = d.retirement('gpt-5-2025-08-07', { asOf: '2026-12-11' });
  const after = d.retirement('gpt-5-2025-08-07', { asOf: '2026-12-12' });
  assert.strictEqual(before.retirement_date, '2026-12-11');
  assert.notStrictEqual(before.lifecycle_status, 'Retired');
  assert.strictEqual(after.lifecycle_status, 'Retired');
  assert.strictEqual(after.lifecycle_status_as_printed, before.lifecycle_status_as_printed);
  for (const [k, v] of Object.entries(d.models)) {
    if (v.retirement_date && v.retirement_date < d.built) {
      assert.strictEqual(v.lifecycle_status, 'Retired', k);
    }
  }
});

t('the bare OpenAI ids the vendor row names are held', () => {
  for (const k of ['gpt-5', 'o3']) {
    const r = d.retirement(k);
    assert.ok(r, k);
    assert.strictEqual(r.provider, 'OpenAI', k);
    assert.strictEqual(r.retirement_date, '2026-12-11', k);
    assert.ok(r.source_quote.includes('`' + k + '`'), k);
  }
});

t('lookup is case-insensitive and unknown keys answer null', () => {
  assert.ok(d.retirement('AZURE/GPT-4O'));
  assert.strictEqual(d.retirement('no-such-model-anywhere'), null);
  assert.strictEqual(d.has('no-such-model-anywhere'), false);
});

t('check groups by how long is left', () => {
  const r = d.check(['azure/gpt-4o', 'no-such-model'], { asOf: '2026-12-14', withinDays: 30 });
  assert.deepStrictEqual(r.unknown, ['no-such-model']);
  const all = r.retired.concat(r.retiring, r.later);
  assert.strictEqual(all.length, 1);
  assert.strictEqual(all[0].asked, 'azure/gpt-4o');
  const past = d.check(['gpt-5'], { asOf: '2026-12-14' });
  assert.strictEqual(past.retired.length, 1);
  assert.ok(past.retired[0].days_left < 0);
});

t('the groups of key add up to the whole file', () => {
  const c = d.counts;
  assert.strictEqual(
    c.keys_litellm_also_dates_and_agrees + c.keys_litellm_also_dates_and_differs +
    c.keys_only_we_date + c.keys_with_no_single_date, c.keys);
  assert.strictEqual(d.keys().length, c.keys);
  assert.strictEqual(d.disagreements().length, c.keys_litellm_also_dates_and_differs);
  assert.strictEqual(d.onlyHere().length, c.keys_only_we_date);
  const stated = Object.values(d.models).filter((v) => v.quote_states_the_date).length;
  assert.strictEqual(stated, c.keys_whose_quote_states_the_date);
});

t('a disagreement names both dates', () => {
  for (const r of d.disagreements()) {
    assert.ok(r.litellm_deprecation_date, r.key);
    assert.notStrictEqual(r.litellm_deprecation_date.slice(0, 10), r.retirement_date, r.key);
  }
  for (const r of d.onlyHere()) {
    assert.strictEqual(r.litellm_deprecation_date, null, r.key);
  }
});

process.stdout.write(`${n} tests passed\n`);
