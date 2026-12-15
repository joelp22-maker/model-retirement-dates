"""Run: python3 tests/test_overlay.py (adds ../src to the path itself)."""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

import model_retirement_dates as m  # noqa: E402


def _evidenced(r, label):
    assert re.match(r"^\d{4}-\d{2}-\d{2}$", r["retirement_date"]), label
    assert r["source_url"].startswith("http"), label
    assert r["source_quote"] and len(r["source_quote"]) > 3, label
    assert r["record_url"].startswith("https://referencesource.org/"), label


def test_every_entry_carries_its_evidence_or_says_why_not():
    for r in m.all_models():
        assert r["provider"], r["key"]
        rows = r.get("versions") or r.get("records") or []
        if r["retirement_date"] is None:
            assert len(r["retirement_date_note"]) > 40, r["key"]
            assert rows, r["key"]
        else:
            _evidenced(r, r["key"])
        for v in rows:
            _evidenced(v, r["key"])


def test_provider_prefix_is_kept():
    az = m.retirement("azure/gpt-4o")
    assert az is not None
    assert az["provider"] == "Microsoft Azure / Foundry"
    assert any("/" not in k for k in m.keys()), "bare keys are held too"


def test_several_versions_are_listed_and_the_newest_answers():
    az = m.retirement("azure/gpt-4o")
    assert len(az["versions"]) >= 2
    assert az["versions"][0]["model_version"] == az["model_version"]
    assert az["versions"][0]["retirement_date"] == az["retirement_date"]


def test_one_old_version_does_not_speak_for_the_whole_key():
    r = m.retirement("azure/gpt-35-turbo")
    assert r["retirement_date"] is None
    assert any(v["model_version"] == "0301" for v in r["versions"])
    assert "0125" in r["versions_not_held"]
    c = m.check(["azure/gpt-35-turbo"], as_of="2026-12-15")
    assert c["retired"] == [] and len(c["no_single_date"]) == 1
    assert len(m.no_single_date()) == m.COUNTS["keys_with_no_single_date"]


def test_status_follows_the_date_and_the_vendor_word_is_kept():
    before = m.retirement("gpt-5-2025-08-07", as_of="2026-12-11")
    after = m.retirement("gpt-5-2025-08-07", as_of="2026-12-12")
    assert before["retirement_date"] == "2026-12-11"
    assert before["lifecycle_status"] != "Retired"
    assert after["lifecycle_status"] == "Retired"
    assert after["lifecycle_status_as_printed"] == before["lifecycle_status_as_printed"]
    for k, v in m.MODELS.items():
        if v["retirement_date"] and v["retirement_date"] < m.BUILT:
            assert v["lifecycle_status"] == "Retired", k


def test_the_bare_openai_ids_the_vendor_row_names_are_held():
    for k in ("gpt-5", "o3"):
        r = m.retirement(k)
        assert r and r["provider"] == "OpenAI", k
        assert r["retirement_date"] == "2026-12-11", k
        assert "`%s`" % k in r["source_quote"], k


def test_lookup_is_case_insensitive_and_unknown_is_none():
    assert m.retirement("AZURE/GPT-4O") is not None
    assert m.retirement("no-such-model-anywhere") is None
    assert m.has("no-such-model-anywhere") is False


def test_check_groups_by_how_long_is_left():
    r = m.check(["azure/gpt-4o", "no-such-model"], as_of="2026-12-14", within_days=30)
    assert r["unknown"] == ["no-such-model"]
    assert len(r["retired"] + r["retiring"] + r["later"]) == 1
    past = m.check(["gpt-5"], as_of="2026-12-14")
    assert len(past["retired"]) == 1
    assert past["retired"][0]["days_left"] < 0


def test_the_groups_add_up():
    c = m.COUNTS
    assert (c["keys_litellm_also_dates_and_agrees"]
            + c["keys_litellm_also_dates_and_differs"]
            + c["keys_only_we_date"] + c["keys_with_no_single_date"]) == c["keys"]
    assert len(m.keys()) == c["keys"]
    assert len(m.disagreements()) == c["keys_litellm_also_dates_and_differs"]
    assert len(m.only_here()) == c["keys_only_we_date"]
    stated = sum(1 for v in m.MODELS.values() if v["quote_states_the_date"])
    assert stated == c["keys_whose_quote_states_the_date"]


def test_a_disagreement_names_both_dates():
    for r in m.disagreements():
        assert r["litellm_deprecation_date"]
        assert r["litellm_deprecation_date"][:10] != r["retirement_date"]
    for r in m.only_here():
        assert r["litellm_deprecation_date"] is None


if __name__ == "__main__":
    n = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            n += 1
            print("ok", name)
    print("%d tests passed" % n)
