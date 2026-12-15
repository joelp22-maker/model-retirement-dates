'use strict';
// When a model stops answering, keyed the way litellm names models, with the
// vendor page and the sentence the date was read from.
//
// The keys are litellm's own, provider prefix and all: `gpt-4o` and
// `azure/gpt-4o` are different rows, because OpenAI and Azure retire the same
// model on different days. Load this beside
// model_prices_and_context_window.json, not instead of it: it carries dates
// and evidence, no prices and no context windows.
//
// A key that stands for several versions lists each under `versions` with its
// own date and quote. Its `retirement_date` is the newest version's, or null
// with `retirement_date_note` where the newest version's date is not held:
// check for null before using the date.
//
// `lifecycle_status` is "Retired" once the date has passed on the day you
// ask; before that it is the vendor's own word, which is always kept in
// `lifecycle_status_as_printed`.

const DATA = require('./model-retirement-dates.json');
const MODELS = DATA.models;

const LOWER = {};
for (const k of Object.keys(MODELS)) LOWER[k.toLowerCase()] = k;

function canonicalKey(key) {
  if (key == null) return null;
  const s = String(key).trim();
  if (Object.prototype.hasOwnProperty.call(MODELS, s)) return s;
  const low = LOWER[s.toLowerCase()];
  return low === undefined ? null : low;
}

function today() {
  return new Date().toISOString().slice(0, 10);
}

// The vendor's word until the date has passed; "Retired" after it.
function statusOn(row, asOf) {
  if (row.retirement_date && row.retirement_date < asOf) return 'Retired';
  return row.lifecycle_status_as_printed == null ? null : row.lifecycle_status_as_printed;
}

// One model's retirement, or null if no record is held for that key.
function retirement(key, options) {
  const k = canonicalKey(key);
  if (k === null) return null;
  const asOf = (options && options.asOf) || today();
  const out = Object.assign({ key: k }, JSON.parse(JSON.stringify(MODELS[k])));
  out.lifecycle_status = statusOn(out, asOf);
  for (const group of ['versions', 'records']) {
    for (const v of out[group] || []) v.lifecycle_status = statusOn(v, asOf);
  }
  out.status_as_of = asOf;
  return out;
}

function has(key) {
  return canonicalKey(key) !== null;
}

function keys() {
  return Object.keys(MODELS);
}

function all(options) {
  return keys().map((k) => retirement(k, options));
}

function days(from, to) {
  return Math.round((Date.parse(to + 'T00:00:00Z') - Date.parse(from + 'T00:00:00Z')) / 86400000);
}

// The models you call, answered: which are already switched off, which go
// within `withinDays`, which stand for several versions with no single date
// held, and which no record covers.
function check(modelKeys, options) {
  const opts = options || {};
  const asOf = opts.asOf || today();
  const within = opts.withinDays == null ? 90 : Number(opts.withinDays);
  const out = {
    as_of: asOf, within_days: within,
    retired: [], retiring: [], later: [], no_single_date: [], unknown: [],
  };
  for (const key of modelKeys || []) {
    const r = retirement(key, { asOf });
    if (!r) { out.unknown.push(String(key)); continue; }
    if (r.retirement_date == null) {
      out.no_single_date.push(Object.assign({ asked: String(key), days_left: null }, r));
      continue;
    }
    const left = days(asOf, r.retirement_date);
    const row = Object.assign({ asked: String(key), days_left: left }, r);
    if (left < 0) out.retired.push(row);
    else if (left <= within) out.retiring.push(row);
    else out.later.push(row);
  }
  for (const list of [out.retired, out.retiring, out.later]) {
    list.sort((a, b) => a.days_left - b.days_left);
  }
  return out;
}

// The keys where litellm's own deprecation_date and ours are not the same day.
function disagreements() {
  return all().filter((r) => r.agrees_with_litellm === false);
}

// The keys we date that litellm carries with no deprecation_date of its own.
function onlyHere() {
  return all().filter((r) => r.retirement_date && !r.litellm_deprecation_date);
}

// The keys that stand for several versions where no single date is held.
function noSingleDate() {
  return all().filter((r) => r.retirement_date == null);
}

module.exports = {
  retirement, has, keys, all, check, disagreements, onlyHere, noSingleDate,
  models: MODELS,
  counts: DATA.counts,
  coverage: DATA.coverage,
  keySpace: DATA.key_space,
  built: DATA.built,
  sourceOfDates: DATA.source_of_dates,
  version: '0.1.1',
};
