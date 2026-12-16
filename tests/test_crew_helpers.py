from backend.app.crew import parse_seo
from backend.app.pipeline import PIPELINE


def test_pipeline_has_five_agents_in_order():
    assert [p["key"] for p in PIPELINE] == ["research", "strategy", "writer", "editor", "seo"]


def test_parse_seo_valid_json_inside_text():
    raw = 'Here you go: {"title": "T", "meta_description": "M", "keywords": ["a", "b"], "headings": ["H"]}'
    seo = parse_seo(raw, "topic")
    assert seo["title"] == "T"
    assert seo["keywords"] == ["a", "b"]


def test_parse_seo_falls_back_on_garbage():
    seo = parse_seo("not json at all", "My Topic")
    assert seo["title"] == "My Topic"
    assert seo["keywords"] == []
