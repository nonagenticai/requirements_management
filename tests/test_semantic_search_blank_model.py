"""Regression tests for the blank-spaCy-model fallback (no en_core_web_sm installed).

The CI install has no spacy model (the wheel is installed in the Dockerfile only, so
Dependabot's proxy does not trip on the GitHub release-asset URL). spaCy's blank model
has no lemmatizer: every token.lemma_ is "", which left the TF-IDF documents empty and
made /semantic_search answer 500 "empty vocabulary".
"""

import spacy

import semantic_search


def test_preprocess_text_with_blank_model_keeps_words(monkeypatch):
    monkeypatch.setattr(semantic_search, "_nlp", spacy.blank("en"))
    processed = semantic_search.preprocess_text("RICE prioritization")
    assert processed.strip(), "preprocess_text must not return an empty string"
    assert "rice" in processed


def test_semantic_search_with_blank_model_returns_results(monkeypatch):
    monkeypatch.setattr(semantic_search, "_nlp", spacy.blank("en"))
    monkeypatch.setattr(semantic_search, "_vectorizer", None)
    monkeypatch.setattr(semantic_search, "_knowledge_vectors", None)
    sources = [
        {
            "topic": "prioritization",
            "title": "RICE prioritization",
            "url": "https://example.invalid/rice",
            "note": "Reach, Impact, Confidence, Effort prioritization framework",
        },
        {
            "topic": "prioritization",
            "title": "WSJF prioritization",
            "url": "https://example.invalid/wsjf",
            "note": "Weighted Shortest Job First prioritization method",
        },
        {
            "topic": "requirements",
            "title": "Requirements engineering standard",
            "url": "https://example.invalid/29148",
            "note": "ISO/IEC/IEEE 29148 requirements engineering practices",
        },
    ]
    results, _entities = semantic_search.semantic_search_knowledge(
        "RICE prioritization", sources, k=10, min_similarity=0.1
    )
    assert results, "semantic search must return results with the blank-model fallback"
