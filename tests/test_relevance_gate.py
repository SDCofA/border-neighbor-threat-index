from borderneighboursthreatindex import BNTIAnalyzer


def test_relevance_gate_demotes_petty_crime_even_if_llm_labels_border_security():
    engine = BNTIAnalyzer.__new__(BNTIAnalyzer)
    engine.border_countries = list(BNTIAnalyzer.BORDER_COUNTRIES)
    engine.category_weights = dict(BNTIAnalyzer.LLM_CATEGORY_WEIGHTS)

    events = [
        {
            "title": "Theft of Toyota license plate insignia from Investigative Committee building in Yerevan",
            "translated_title": "Theft of Toyota license plate insignia from Investigative Committee building in Yerevan",
            "source_country": "Armenia",
        },
        {
            "title": "Cross-border artillery strikes reported along northern Syria frontier",
            "translated_title": "Cross-border artillery strikes reported along northern Syria frontier",
            "source_country": "Syria",
        },
    ]

    llm_reply = """[
      {"id": 1, "primary_country": "Armenia", "is_state_or_border_security": true, "category": "border_security", "subject": "Theft of Toyota license plate insignia in Yerevan"},
      {"id": 2, "primary_country": "Syria", "is_state_or_border_security": true, "category": "military_conflict", "subject": "Artillery strikes in northern Syria"}
    ]"""
    parsed = engine._parse_attribution_response(llm_reply, events, start_index=0)
    assert parsed[0]["category"] == "neutral"
    assert parsed[0]["is_state_or_border_security"] is False
    assert parsed[1]["category"] == "military_conflict"
    assert parsed[1]["is_state_or_border_security"] is True


def test_deterministic_security_gate_classifies_without_openrouter():
    engine = BNTIAnalyzer.__new__(BNTIAnalyzer)
    engine.border_countries = list(BNTIAnalyzer.BORDER_COUNTRIES)
    engine.category_weights = dict(BNTIAnalyzer.LLM_CATEGORY_WEIGHTS)

    events = [
        {"title": "Airstrikes target IRGC missile depot near Isfahan in Iran", "source_country": "Greece"},
        {"title": "Yerevan football club wins championship match", "source_country": "Armenia"},
    ]
    fallback = engine._build_fallback_attribution_map(events)
    assert fallback[0]["primary_country"] == "Iran"
    assert fallback[0]["category"] == "military_conflict"
    assert fallback[0]["is_state_or_border_security"] is True
    assert fallback[1]["primary_country"] == "Armenia"
    assert fallback[1]["category"] == "neutral"
    assert fallback[1]["is_state_or_border_security"] is False
