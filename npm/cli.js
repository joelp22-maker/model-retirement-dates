#!/usr/bin/env node
'use strict';
const d = require('./index.js');

const USAGE = `model-retirement-dates — when a model stops answering, keyed the way litellm names models

  model-retirement-dates <key> [<key> ...]   one or more model keys
  model-retirement-dates --check <key> ...   grouped: retired, retiring soon, later, unknown
  model-retirement-dates --within <days>     with --check; default 90
  model-retirement-dates --disagreements     keys where litellm's date and ours differ
  model-retirement-dates --only-here         keys litellm carries with no date of its own
  model-retirement-dates --keys              every key held
  --json                                     print the answer as JSON

Example:
  model-retirement-dates azure/gpt-4o gpt-4-turbo
`;

function line(r) {
  const parts = [`${r.key}  ${r.retirement_date}`];
  if (r.lifecycle_status) parts[0] += `  (${r.lifecycle_status})`;
  if (r.model_version) parts.push(`    version ${r.model_version}`);
  if (r.replacement_model) parts.push(`    replacement: ${r.replacement_model}`);
  parts.push(`    ${r.provider}: ${r.source_url}`);
  if (r.source_quote) parts.push(`    "${r.source_quote}"`);
  if (r.agrees_with_litellm === false) {
    parts.push(`    litellm's own file says ${r.litellm_deprecation_date}`);
  }
  if (r.record_url) parts.push(`    ${r.record_url}`);
  return parts.join('\n');
}

function main(argv) {
  const json = argv.includes('--json');
  let within = null;
  const args = [];
  for (let i = 0; i < argv.length; i += 1) {
    if (argv[i] === '--json') continue;
    if (argv[i] === '--within') { within = Number(argv[i + 1]); i += 1; continue; }
    args.push(argv[i]);
  }

  if (!args.length || args[0] === '-h' || args[0] === '--help') {
    process.stdout.write(USAGE);
    return 0;
  }
  if (args[0] === '--keys') {
    process.stdout.write(d.keys().join('\n') + '\n');
    return 0;
  }
  if (args[0] === '--disagreements' || args[0] === '--only-here') {
    const rows = args[0] === '--disagreements' ? d.disagreements() : d.onlyHere();
    if (json) { process.stdout.write(JSON.stringify(rows, null, 2) + '\n'); return 0; }
    for (const r of rows) process.stdout.write(line(r) + '\n');
    process.stdout.write(`${rows.length} keys\n`);
    return 0;
  }
  if (args[0] === '--check') {
    const r = d.check(args.slice(1), { withinDays: within == null ? 90 : within });
    if (json) { process.stdout.write(JSON.stringify(r, null, 2) + '\n'); return 0; }
    for (const [label, rows] of [['already switched off', r.retired],
      [`switched off within ${r.within_days} days`, r.retiring],
      ['later', r.later]]) {
      if (!rows.length) continue;
      process.stdout.write(`${label}:\n`);
      for (const row of rows) {
        process.stdout.write(`  ${row.asked}  ${row.retirement_date}  (${row.days_left} days)\n`);
      }
    }
    if (r.unknown.length) {
      process.stdout.write(`no record held: ${r.unknown.join(', ')}\n`);
    }
    return r.retired.length ? 1 : 0;
  }

  const rows = [];
  const missing = [];
  for (const key of args) {
    const r = d.retirement(key);
    if (r) rows.push(r); else missing.push(key);
  }
  if (json) {
    process.stdout.write(JSON.stringify({ found: rows, unknown: missing }, null, 2) + '\n');
    return rows.length ? 0 : 1;
  }
  for (const r of rows) process.stdout.write(line(r) + '\n');
  for (const k of missing) process.stdout.write(`${k}  no record held\n`);
  return rows.length ? 0 : 1;
}

process.exitCode = main(process.argv.slice(2));
