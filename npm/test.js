'use strict';
// Run: node test.js
const assert = require('assert');
const d = require('./index.js');

let n = 0;
function t(name, fn) { fn(); n += 1; process.stdout.write(`ok ${name}\n`); }

t('every entry carries a date, a provider page and the sentence on it', () => {
  for (const r of d.all()) {
    assert.match(r.retirement_date, /^\d{4}-\d{2}-\d{2}$/, r.key);
    assert.ok(r.source_url && /^https?:\/\//.test(r.source_url), r.key);
    assert.ok(r.source_quote && r.source_quote.length > 3, r.key);
    assert.ok(r.record_url && r.record_url.startsWith('https://referencesource.org/'), r.key);
    assert.ok(r.provider, r.key);
  }
});

t('the provider prefix is kept: azure/gpt-4o is not gpt-4o', () => {
  const az = d.retirement('azure/gpt-4o');
  assert.ok(az, 'azure/gpt-4o is held');
  assert.strictEqual(az.provider, 'Microsoft Azure / Foundry');
  assert.ok(d.keys().some((k) => k.indexOf('/') === -1), 'bare keys are held too');
});

t('an unversioned key answers with the newest version', () => {
  const az = d.retirement('azure/gpt-4o');
  if (az.other_records_for_this_key) {
    for (const o of az.other_records_for_this_key) {
      if (o.model_version && az.model_version) {
        assert.ok(o.model_version <= az.model_version,
          `${o.model_version} should not be newer than ${az.model_version}`);
      }
    }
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
  const past = d.check(['azure/gpt-35-turbo'], { asOf: '2026-12-14' });
  assert.strictEqual(past.retired.length, 1, 'a 2025 date is already retired');
  assert.ok(past.retired[0].days_left < 0);
});

t('the three groups of key add up to the whole file', () => {
  const c = d.counts;
  assert.strictEqual(
    c.keys_litellm_also_dates_and_agrees + c.keys_litellm_also_dates_and_differs +
    c.keys_only_we_date, c.keys);
  assert.strictEqual(d.keys().length, c.keys);
  assert.strictEqual(d.disagreements().length, c.keys_litellm_also_dates_and_differs);
  assert.strictEqual(d.onlyHere().length, c.keys_only_we_date);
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
