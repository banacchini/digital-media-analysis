# ruff: noqa: E501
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
    for p in [
        *(style.REPO / "src" / "rentfriends" / "viz").glob("f[0-9]*.py"),
        style.REPO / "src" / "rentfriends" / "viz" / "slides.py",
    ]:
        texts[p.name] = p.read_text()
    for name, t in texts.items():
        for pat in FORBIDDEN:
            assert not re.search(pat, t, flags=re.IGNORECASE), (name, pat)


def test_slide_svgs_geometry_and_text_size():
    """Slide SVGs: viewBox 1600x900, text >= 30 px, no forbidden elements, forbidden wording absent."""
    import re

    svgs = sorted((style.FIG_DIR / "typst").glob("F*.svg"))
    if not svgs:
        pytest.skip("slide SVGs not built")
    for p in svgs:
        t = p.read_text()
        assert 'viewBox="0 0 1600 900"' in t, p
        sizes = [float(x) for x in re.findall(r'font-size="([\d.]+)"', t)]
        assert sizes and min(sizes) >= 30, (p, min(sizes))
        for bad in ("<filter", "<foreignObject", "<style", "gradient", "<animate"):
            assert bad not in t, (p, bad)
        visible = " ".join(re.findall(r">([^<>]+)</text>", t))
        for pat in FORBIDDEN:
            assert not re.search(pat, visible, flags=re.IGNORECASE), (p.name, pat)


def test_slide_steps_share_geometry():
    """Cumulative steps keep the same canvas and order (k+1 contains everything of k except footer reflow)."""
    import re

    for fig in ("F1", "F2", "F3", "F5", "F6", "F7"):
        steps = sorted((style.FIG_DIR / "typst").glob(f"{fig}_s*.svg"))
        if len(steps) < 2:
            pytest.skip("slide SVGs not built")
        for a, b in zip(steps, steps[1:], strict=False):
            ta, tb = a.read_text(), b.read_text()
            ea = re.findall(r"<(?:rect|circle|line|text)[^>]*>", ta)
            eb = re.findall(r"<(?:rect|circle|line|text)[^>]*>", tb)
            # every element of the earlier step appears in the later one unchanged
            missing = [e for e in ea if e not in eb and "opacity" not in e]
            assert not missing, (a.name, b.name, missing[:3])


def test_chart_only_svgs():
    """Chart-only SVGs: cropped, transparent, text >= 30 px, no headline/footer background."""
    import re

    svgs = sorted((style.FIG_DIR / "typst" / "chart").glob("F*.svg"))
    if not svgs:
        pytest.skip("chart SVGs not built")
    for p in svgs:
        t = p.read_text()
        assert 'viewBox="0 0 1600 900"' not in t, p
        assert 'fill="#FBF7F2"/>\n<' not in t.split("\n", 2)[1], p  # no full-canvas background
        sizes = [float(x) for x in re.findall(r'font-size="([\d.]+)"', t)]
        assert not sizes or min(sizes) >= 30, p
        visible = " ".join(re.findall(r">([^<>]+)</text>", t))
        for pat in FORBIDDEN:
            assert not re.search(pat, visible, flags=re.IGNORECASE), (p.name, pat)
