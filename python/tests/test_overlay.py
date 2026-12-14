"""Run: python3 tests/test_overlay.py (adds ../src to the path itself)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

import model_retirement_dates as m  # noqa: E402


def test_every_entry_carries_its_evidence():
    for r in m.all_models():
        assert len(r["retirement_date"]) == 10 and r["retirement_date"][4] == "-", r["key"]
        assert r["source_url"].startswith("http"), r["key"]
        assert r["source_quote"] and len(r["source_quote"]) > 3, r["key"]
        assert r["record_url"].startswith("https://referencesource.org/"), r["key"]
        assert r["provider"], r["key"]


def test_provider_prefix_is_kept():
    az = m.retirement("azure/gpt-4o")
    assert az is not None
    assert az["provider"] == "Microsoft Azure / Foundry"
    assert any("/" not in k for k in m.keys()), "bare keys are held too"


def test_unversioned_key_answers_with_the_newest_version():
    az = m.retirement("azure/gpt-4o")
    for o in az.get("other_records_for_this_key", []):
        if o.get("model_version") and az.get("model_version"):
            assert o["model_version"] <= az["model_version"]


def test_lookup_is_case_insensitive_and_unknown_is_none():
    assert m.retirement("AZURE/GPT-4O") is not None
    assert m.retirement("no-such-model-anywhere") is None
    assert m.has("no-such-model-anywhere") is False


def test_check_groups_by_how_long_is_left():
    r = m.check(["azure/gpt-4o", "no-such-model"], as_of="2026-12-14", within_days=30)
    assert r["unknown"] == ["no-such-model"]
    assert len(r["retired"] + r["retiring"] + r["later"]) == 1
    past = m.check(["azure/gpt-35-turbo"], as_of="2026-12-14")
    assert len(past["retired"]) == 1
    assert past["retired"][0]["days_left"] < 0


def test_the_three_groups_add_up():
    c = m.COUNTS
    assert (c["keys_litellm_also_dates_and_agrees"]
            + c["keys_litellm_also_dates_and_differs"]
            + c["keys_only_we_date"]) == c["keys"]
    assert len(m.keys()) == c["keys"]
    assert len(m.disagreements()) == c["keys_litellm_also_dates_and_differs"]
    assert len(m.only_here()) == c["keys_only_we_date"]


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
