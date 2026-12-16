import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from make_sample_docs import build, V1, V2  # noqa: E402

from civicsignal.compare import compare  # noqa: E402
from civicsignal.extract import extract_pdf  # noqa: E402
from civicsignal.search import Index  # noqa: E402


def _docs(tmp_path):
    build(V1, tmp_path / "v1.pdf")
    build(V2, tmp_path / "v2.pdf")
    p1, w1 = extract_pdf(str(tmp_path / "v1.pdf"), "v1")
    p2, w2 = extract_pdf(str(tmp_path / "v2.pdf"), "v2")
    return p1, p2, w1 + w2


def test_extraction_has_page_numbers(tmp_path):
    p1, p2, warns = _docs(tmp_path)
    assert not warns
    assert {p.page for p in p1} == {1, 2, 3}
    assert any("nitrogen" in p.text and p.page == 2 for p in p1)


def test_search_returns_correct_page_and_exact_text(tmp_path):
    p1, _, _ = _docs(tmp_path)
    hits = Index(p1).search("penalty fine for failing to report", top=1)
    score, top = hits[0]
    assert top.page == 2 and "5,000" in top.text and score > 0
    assert top in p1  # hit is an actual extracted passage, not generated text


def test_search_no_match_returns_empty(tmp_path):
    p1, _, _ = _docs(tmp_path)
    assert Index(p1).search("zebra") == []


def test_compare_finds_changes(tmp_path):
    p1, p2, _ = _docs(tmp_path)
    res = compare(p1, p2)
    changed_text = " ".join(" ".join(t for op, t in c[3] if op in ("ins", "del")) for c in res["changed"])
    for expected in ("lead", "14", "3", "July"):
        assert expected in changed_text
    assert any("PUBLIC REPORTING" in p.text or "publish" in p.text for p in res["added"])


def test_blank_pdf_warns(tmp_path):
    from fpdf import FPDF
    pdf = FPDF(); pdf.add_page(); pdf.output(str(tmp_path / "blank.pdf"))
    passages, warns = extract_pdf(str(tmp_path / "blank.pdf"), "blank")
    assert passages == [] and warns
