"""Figure numbers equal the cache and the control values (rounded). Skipped without local caches."""

from __future__ import annotations

import pytest

from rentfriends.viz import checks, style

FIGS = sorted(checks.MODULES)


@pytest.mark.parametrize("fig", FIGS)
def test_figure_numbers_match_controls(fig):
    try:
        rows = checks.run([fig])
    except (FileNotFoundError, IndexError):
        pytest.skip("local cache not available")
    bad = [r for r in rows if not r["match_rounded"]]
    assert not bad, bad


def test_no_forbidden_keys_in_saved_data():
    for p in (style.FIG_DIR / "data").glob("F*.json"):
        text = p.read_text().lower()
        for key in ('"bio"', '"user_key"', '"target_user_key"'):
            assert key not in text, (p, key)


FORBIDDEN = [
    r"preferuj",
    r"\bwol[ie]\b",
    r"\bwolą\b",
    r"premi",
    r"powoduj",
    r"wygryw",
    r"dowodzi",
    r"potwierdza gust",
    r"replikacj\w+ Bruch",
    r"silna hierarchia akceptacji",
]


def test_captions_and_data_have_no_forbidden_wording():
    import re

    texts = {"captions": (style.FIG_DIR / "captions.md").read_text()}
    for p in (style.FIG_DIR / "data").glob("F*.json"):
        texts[p.name] = p.read_text()
    for p in (style.REPO / "src" / "rentfriends" / "viz").glob("f[0-9]*.py"):
        texts[p.name] = p.read_text()
    for name, t in texts.items():
        for pat in FORBIDDEN:
            assert not re.search(pat, t, flags=re.IGNORECASE), (name, pat)
