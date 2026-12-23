from collections import Counter
from pathlib import Path

LOCALE = Path(__file__).resolve().parents[1] / "ovos_skill_laugh" / "locale"


def test_no_two_locale_paths_differ_only_in_case():
    """uv refuses such a wheel on a filesystem that ignores case (macOS, Windows)."""
    paths = Counter(str(p.relative_to(LOCALE)).lower() for p in LOCALE.rglob("*"))
    assert paths and [p for p, n in paths.items() if n > 1] == []
