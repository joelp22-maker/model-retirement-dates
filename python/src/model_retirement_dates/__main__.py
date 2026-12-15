"""model-retirement-dates on the command line."""
import json
import sys

from . import (check, disagreements, keys, no_single_date, only_here, retirement)

USAGE = """model-retirement-dates — when a model stops answering, keyed the way litellm names models

  model-retirement-dates <key> [<key> ...]   one or more model keys
  model-retirement-dates --check <key> ...   grouped: retired, retiring soon, later, no single date, unknown
  model-retirement-dates --within <days>     with --check; default 90
  model-retirement-dates --disagreements     keys where litellm's date and ours differ
  model-retirement-dates --only-here         keys litellm carries with no date of its own
  model-retirement-dates --no-single-date    keys that stand for several versions with no one date held
  model-retirement-dates --keys              every key held
  --json                                     print the answer as JSON

Example:
  model-retirement-dates azure/gpt-4o gpt-4-turbo
"""


def _line(r):
    if r["retirement_date"] is None:
        parts = ["%s  no single date held" % r["key"], "    %s" % r["retirement_date_note"]]
    else:
        head = "%s  %s" % (r["key"], r["retirement_date"])
        if r.get("lifecycle_status"):
            head += "  (%s)" % r["lifecycle_status"]
        parts = [head]
        if r.get("model_version"):
            parts.append("    version %s" % r["model_version"])
        if r.get("replacement_model"):
            parts.append("    replacement: %s" % r["replacement_model"])
        parts.append("    %s: %s" % (r.get("provider"), r.get("source_url")))
        if r.get("source_quote"):
            parts.append('    "%s"' % r["source_quote"])
        if r.get("basis") == "second_reading":
            parts.append("    read %s on our record for another provider; row still on the "
                         "page %s" % (r.get("date_read"), r.get("quote_confirmed_on_page")))
        if r.get("agrees_with_litellm") is False:
            parts.append("    litellm's own file says %s" % r["litellm_deprecation_date"])
    for v in r.get("versions") or r.get("records") or []:
        parts.append("    version %s: %s  \"%s\"" % (
            v.get("model_version") or "-", v["retirement_date"], v["source_quote"]))
    if r.get("versions_not_held"):
        parts.append("    versions with no date held: %s" % ", ".join(r["versions_not_held"]))
    if r.get("record_url"):
        parts.append("    %s" % r["record_url"])
    return "\n".join(parts)


def cli(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in argv
    argv = [a for a in argv if a != "--json"]
    within = 90
    if "--within" in argv:
        i = argv.index("--within")
        within = int(argv[i + 1])
        del argv[i:i + 2]

    if not argv or argv[0] in ("-h", "--help"):
        sys.stdout.write(USAGE)
        return 0
    if argv[0] == "--keys":
        sys.stdout.write("\n".join(keys()) + "\n")
        return 0
    lists = {"--disagreements": disagreements, "--only-here": only_here,
             "--no-single-date": no_single_date}
    if argv[0] in lists:
        rows = lists[argv[0]]()
        if as_json:
            sys.stdout.write(json.dumps(rows, indent=2) + "\n")
            return 0
        for r in rows:
            sys.stdout.write(_line(r) + "\n")
        sys.stdout.write("%d keys\n" % len(rows))
        return 0
    if argv[0] == "--check":
        r = check(argv[1:], within_days=within)
        if as_json:
            sys.stdout.write(json.dumps(r, indent=2) + "\n")
            return 1 if r["retired"] else 0
        for label, rows in (("already switched off", r["retired"]),
                            ("switched off within %d days" % r["within_days"], r["retiring"]),
                            ("later", r["later"])):
            if not rows:
                continue
            sys.stdout.write("%s:\n" % label)
            for row in rows:
                sys.stdout.write("  %s  %s  (%d days)\n"
                                 % (row["asked"], row["retirement_date"], row["days_left"]))
        if r["no_single_date"]:
            sys.stdout.write("several versions, no single date held:\n")
            for row in r["no_single_date"]:
                held = ", ".join("%s %s" % (v.get("model_version") or "-", v["retirement_date"])
                                 for v in row.get("versions") or row.get("records") or [])
                sys.stdout.write("  %s  (held: %s)\n" % (row["asked"], held))
        if r["unknown"]:
            sys.stdout.write("no record held: %s\n" % ", ".join(r["unknown"]))
        return 1 if r["retired"] else 0

    found, missing = [], []
    for key in argv:
        r = retirement(key)
        (found if r else missing).append(r if r else key)
    if as_json:
        sys.stdout.write(json.dumps({"found": found, "unknown": missing}, indent=2) + "\n")
        return 0 if found else 1
    for r in found:
        sys.stdout.write(_line(r) + "\n")
    for k in missing:
        sys.stdout.write("%s  no record held\n" % k)
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(cli())
