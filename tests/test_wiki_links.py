import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "check_wiki_links.py"
spec = importlib.util.spec_from_file_location("check_wiki_links", SCRIPT)
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


def test_detects_missing_page_and_image(tmp_path):
    (tmp_path / "A.md").write_text(
        "[ok](B.md) [anchor](B.md#x) [web](https://example.org) [missing](C.md) ![img](img/x.png)",
        encoding="utf-8",
    )
    (tmp_path / "B.md").write_text("# B", encoding="utf-8")
    assert check.broken_links(tmp_path) == ["A.md: C.md", "A.md: img/x.png"]


def test_repository_wiki_has_no_broken_links():
    assert check.broken_links(SCRIPT.parents[1] / "docs" / "wiki") == []
