"""
Unit tests for src/rag/rag_engine.py.
Covers text chunking, empty KB exception, grounded retrieval, out-of-scope question refusal, and score ranking.
"""

import pytest

from src.rag.rag_engine import RAGEngine, _chunk_text


def test_chunk_text_short_paragraph():
    text = "Short paragraph text."
    chunks = _chunk_text(text, source="test.txt")
    assert len(chunks) == 1
    assert chunks[0]["text"] == text
    assert chunks[0]["source"] == "test.txt"


def test_chunk_text_long_paragraph():
    long_text = "This is a sentence that will be repeated to create a long paragraph. " * 15
    chunks = _chunk_text(long_text, source="long.txt")
    assert len(chunks) > 1
    for chunk in chunks:
        assert len(chunk["text"]) <= 400
        assert chunk["source"] == "long.txt"


def test_rag_engine_empty_kb_raises(tmp_path):
    empty_dir = tmp_path / "empty_kb"
    empty_dir.mkdir()
    with pytest.raises(RuntimeError, match="No knowledge base documents found"):
        RAGEngine(kb_dir=str(empty_dir))


def test_rag_engine_grounded_answer():
    engine = RAGEngine()
    result = engine.answer("Why is an emergency fund important before investing?")
    assert result["grounded"] is True
    assert len(result["sources"]) > 0
    assert "emergency fund" in result["answer"].lower()
    for src in result["sources"]:
        assert "source" in src
        assert "score" in src
        assert src["score"] >= 0.12


def test_rag_engine_out_of_scope_refusal():
    engine = RAGEngine()
    result = engine.answer("What is the capital of France and who won the FIFA World Cup?")
    assert result["grounded"] is False
    assert result["sources"] == []
    assert "not available in the project knowledge base" in result["answer"].lower()


def test_rag_engine_insufficient_shared_terms_refusal():
    engine = RAGEngine()
    # Single generic word should not trigger a grounded match
    result = engine.answer("capital")
    assert result["grounded"] is False
    assert result["sources"] == []


def test_rag_engine_retrieve_top_k():
    engine = RAGEngine()
    hits = engine.retrieve("emergency fund savings guidelines", top_k=2)
    assert len(hits) <= 2
    if len(hits) > 1:
        assert hits[0]["score"] >= hits[1]["score"]
