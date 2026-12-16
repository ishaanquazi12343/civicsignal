# CivicSignal

A Streamlit tool for reading public-policy PDFs: **search** them and **compare** two versions, with every result tied back to a document, page and passage.

## The three layers (and the app keeps them separate)

1. **What the source says:** exact passage text, shown with its file name, page number and passage number.
2. **What the software extracts or computes:** PDF text extraction (pypdf), BM25 keyword ranking, passage pairing by word-overlap cosine similarity, and word-level differences (difflib).
3. **What a person infers:** not done by this software. It does not summarize, judge importance or predict outcomes. There is no AI model in the current version.

## Features

- Upload multiple text-based PDFs; warnings for pages with no extractable text (scanned PDFs need OCR, which is not implemented).
- Ranked keyword search with matching words highlighted and a citation for each hit.
- Side-by-side change view between two versions: identical, changed (with word-level insertions/deletions), only-in-old, only-in-new.

## Sample documents

`python scripts/make_sample_docs.py` generates two **fictional** bills (an original and an amended version). They are invented for testing, not real legislation.

## Install and run

```bash
git clone https://github.com/ishaanquazi12343/civicsignal.git
cd civicsignal
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/make_sample_docs.py
streamlit run app.py     # then upload the two PDFs in sample_docs/
pytest
```

## Tests

Tests generate PDFs and check that extraction keeps page numbers, that search returns the right page and exact text (and nothing for an absent word), that comparison finds the changed numbers/dates and the added section, and that a blank PDF triggers a warning.

## Limitations

- Keyword matching only; no semantic search, so synonyms are missed ("penalty" will not find "fine").
- Passage splitting is heuristic (blank lines and "SECTION n." / "Sec. n." headings); other layouts may split poorly. Multi-column PDFs can extract in the wrong order.
- Passage pairing in the comparison is approximate; moved or heavily rewritten sections may show as removed + added.
- Tested on generated sample PDFs, not on a corpus of real documents.

## Possible future work (not built)

Semantic search with embeddings, OCR, and a clearly labelled AI summary layer that always links back to quoted source text.
