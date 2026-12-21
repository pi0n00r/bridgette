"""Unit tests for the tier-1 pypdfium2 fast PDF extractor."""

import pymupdf
import pytest

from nextcloud_mcp_server.document_processors.pypdfium2_fast import (
    Pypdfium2FastProcessor,
    _extract,
)

pytestmark = pytest.mark.unit


def _digital_pdf(
    pages: int = 3, body: str = "Hello world this is clean text. "
) -> bytes:
    doc = pymupdf.open()
    for _ in range(pages):
        page = doc.new_page(width=595, height=842)
        page.insert_text((50, 60), body * 8)
    data: bytes = doc.tobytes()
    doc.close()
    return data


def test_processor_identity():
    p = Pypdfium2FastProcessor()
    assert p.name == "pypdfium2_fast"
    assert p.tier == "fast"
    assert "application/pdf" in p.supported_mime_types


async def test_extract_text_and_exact_page_boundaries():
    p = Pypdfium2FastProcessor()
    result = await p.process(_digital_pdf(pages=3), "application/pdf", filename="t.pdf")

    assert result.success is True
    assert "Hello world" in result.text
    assert result.metadata["page_count"] == 3

    boundaries = result.metadata["page_boundaries"]
    assert len(boundaries) == 3
    assert boundaries[0]["start_offset"] == 0
    # Offsets must index exactly into the returned text (pdf_highlighter contract).
    assert boundaries[-1]["end_offset"] == len(result.text)
    for prev, nxt in zip(boundaries, boundaries[1:]):
        assert prev["end_offset"] == nxt["start_offset"]


async def test_malformed_pdf_returns_success_false():
    p = Pypdfium2FastProcessor()
    result = await p.process(b"not a pdf at all", "application/pdf", filename="bad.pdf")

    assert result.success is False
    assert result.text == ""
    assert result.metadata["parse_failed_reason"] == "error"


async def test_health_check():
    assert await Pypdfium2FastProcessor().health_check() is True


# Page-windowed extraction (see _extract). PDFium retains parsed page objects for
# the document's lifetime, so the extractor re-opens the document every N pages to
# bound peak RSS. Windowing must not change a single byte of the output, and the
# page_boundaries offsets must keep indexing exactly into the joined text --
# search/pdf_highlighter and PageAwareChunker both depend on that contract.
@pytest.mark.parametrize("window", [0, 1, 2, 3, 7, 100])
def test_page_window_output_is_identical(window: int):
    content = _digital_pdf(pages=7)

    baseline_text, baseline_meta = _extract(content, 0)
    text, meta = _extract(content, window)

    assert text == baseline_text
    assert meta["page_count"] == baseline_meta["page_count"] == 7
    assert meta["page_boundaries"] == baseline_meta["page_boundaries"]


@pytest.mark.parametrize("window", [1, 2, 3, 7, 100])
def test_page_window_boundaries_stay_contiguous(window: int):
    # A window that does not divide the page count is the off-by-one risk.
    content = _digital_pdf(pages=7)

    text, meta = _extract(content, window)

    boundaries = meta["page_boundaries"]
    assert len(boundaries) == 7
    assert boundaries[0]["start_offset"] == 0
    assert boundaries[-1]["end_offset"] == len(text)
    for prev, nxt in zip(boundaries, boundaries[1:]):
        assert prev["end_offset"] == nxt["start_offset"]


def test_page_window_handles_empty_document():
    doc = pymupdf.open()
    doc.new_page(width=595, height=842)
    content: bytes = doc.tobytes()
    doc.close()

    text, meta = _extract(content, 100)

    assert meta["page_count"] == 1
    assert meta["page_boundaries"][0]["start_offset"] == 0
    assert meta["page_boundaries"][-1]["end_offset"] == len(text)


async def test_process_source_parses_from_a_path_not_bytes(tmp_path):
    """The path form must produce the same result as the bytes form.

    PdfDocument(path) uses FPDF_LoadDocument, which reads incrementally, while
    PdfDocument(bytes) uses FPDF_LoadMemDocument64 and pins the buffer for the
    document's lifetime.
    """
    from nextcloud_mcp_server.document_source import SpooledDocumentSource

    content = _digital_pdf(pages=4)
    spool = tmp_path / "doc.pdf"
    spool.write_bytes(content)
    source = SpooledDocumentSource(spool, "application/pdf", "doc.pdf")
    processor = Pypdfium2FastProcessor()

    from_path = await processor.process_source(source)
    from_bytes = await processor.process(content, "application/pdf", "doc.pdf")

    assert from_path.success is True
    assert from_path.text == from_bytes.text
    assert (
        from_path.metadata["page_boundaries"] == from_bytes.metadata["page_boundaries"]
    )
    assert from_path.metadata["file_size"] == len(content)


# --- zero-width separators (U+200B) ------------------------------------------
# Some born-digital PDFs separate words with U+200B instead of U+0020. The
# base-14 fonts used by the fixtures above cannot carry U+200B, so these tests
# stub pypdfium2 and feed the per-page text directly.


class _FakeTextPage:
    def __init__(self, text: str):
        self._text = text

    def get_text_bounded(self) -> str:
        return self._text

    def close(self) -> None:
        pass


class _FakePage:
    def __init__(self, text: str):
        self._text = text

    def get_textpage(self) -> _FakeTextPage:
        return _FakeTextPage(self._text)

    def close(self) -> None:
        pass


class _FakePdfDocument:
    """Stands in for ``pypdfium2.PdfDocument``; ``content`` is the page texts."""

    def __init__(self, content):
        self._pages = list(content)

    def __len__(self) -> int:
        return len(self._pages)

    def __getitem__(self, i: int) -> _FakePage:
        return _FakePage(self._pages[i])

    def get_metadata_dict(self) -> dict:
        return {}

    def close(self) -> None:
        pass


@pytest.fixture
def fake_pdfium(monkeypatch):
    import sys
    import types

    fake = types.ModuleType("pypdfium2")
    monkeypatch.setattr(fake, "PdfDocument", _FakePdfDocument, raising=False)
    monkeypatch.setitem(sys.modules, "pypdfium2", fake)


_ZWSP_PAGES = [
    "Quarterly\u200breport\u200bfor\u200bthe\u200bharbour\u200bproject.\n",
    "The\u200bbudget\u200bwas\u200bapproved\u200bon\u200btime.",
    "Next\u200bsteps\u200bfollow\u200bbelow.",
]


@pytest.mark.usefixtures("fake_pdfium")
def test_extract_replaces_zero_width_space_with_space():
    text, _ = _extract(_ZWSP_PAGES, page_window=2)  # ty: ignore[invalid-argument-type]

    assert "\u200b" not in text
    assert "Quarterly report for the harbour project." in text
    assert "The budget was approved on time." in text


@pytest.mark.usefixtures("fake_pdfium")
def test_extract_zero_width_page_boundaries_match_space_separated():
    spaced = [p.replace("\u200b", " ") for p in _ZWSP_PAGES]

    zw_text, zw_meta = _extract(_ZWSP_PAGES, page_window=2)  # ty: ignore[invalid-argument-type]
    sp_text, sp_meta = _extract(spaced, page_window=2)  # ty: ignore[invalid-argument-type]

    assert zw_text == sp_text
    assert zw_meta["page_boundaries"] == sp_meta["page_boundaries"]
    # Exact offsets into the joined text (pdf_highlighter / chunker contract).
    offset = 0
    for n, (page, b) in enumerate(zip(spaced, zw_meta["page_boundaries"]), start=1):
        assert b == {
            "page": n,
            "start_offset": offset,
            "end_offset": offset + len(page),
        }
        assert zw_text[b["start_offset"] : b["end_offset"]] == page
        offset += len(page)
    assert offset == len(zw_text)


@pytest.mark.usefixtures("fake_pdfium")
async def test_zero_width_extract_chunks_into_separate_words():
    from nextcloud_mcp_server.vector.document_chunker import PageAwareChunker

    text, meta = _extract(_ZWSP_PAGES)  # ty: ignore[invalid-argument-type]
    chunks = await PageAwareChunker(chunk_size=2048, overlap=0).chunk_text(
        text, meta["page_boundaries"]
    )

    joined = " ".join(c.text for c in chunks)
    assert "\u200b" not in joined
    for word in ("Quarterly", "report", "harbour", "budget", "approved"):
        assert word in joined.split()
