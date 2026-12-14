'use strict';
// When a model stops answering, keyed the way litellm names models, with the
// vendor page and the sentence on it that states the date.
//
// The keys are litellm's own, provider prefix and all: `gpt-4o` and
// `azure/gpt-4o` are different rows, because OpenAI and Azure retire the same
// model on different days. Load this beside
// model_prices_and_context_window.json, not instead of it: it carries dates
// and evidence, no prices and no context windows.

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

// One model's retirement, or null if no record is held for that key.
function retirement(key) {
  const k = canonicalKey(key);
  if (k === null) return null;
  return Object.assign({ key: k }, MODELS[k]);
}

function has(key) {
  return canonicalKey(key) !== null;
}

function keys() {
  return Object.keys(MODELS);
}

function all() {
  return keys().map((k) => Object.assign({ key: k }, MODELS[k]));
}

function days(from, to) {
  return Math.round((Date.parse(to + 'T00:00:00Z') - Date.parse(from + 'T00:00:00Z')) / 86400000);
}

function today() {
  return new Date().toISOString().slice(0, 10);
}

// The models you call, answered: which are already switched off, which go
// within `withinDays`, and which no record covers.
function check(modelKeys, options) {
  const opts = options || {};
  const asOf = opts.asOf || today();
  const within = opts.withinDays == null ? 90 : Number(opts.withinDays);
  const out = { as_of: asOf, within_days: within, retired: [], retiring: [], later: [], unknown: [] };
  for (const key of modelKeys || []) {
    const r = retirement(key);
    if (!r) { out.unknown.push(String(key)); continue; }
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

// The keys litellm carries with no deprecation_date of its own.
function onlyHere() {
  return all().filter((r) => r.agrees_with_litellm === null);
}

module.exports = {
  retirement, has, keys, all, check, disagreements, onlyHere,
  models: MODELS,
  counts: DATA.counts,
  keySpace: DATA.key_space,
  sourceOfDates: DATA.source_of_dates,
  version: '0.1.0',
};
