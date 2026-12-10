"""Regression tests for the Indonesian locale adaptation, 2026-12-10."""

import httpx
import pytest
import respx

from free_seo_mcp.locales import alphabet, question_prefixes
from free_seo_mcp.sources.autocomplete import GOOGLE_URL


def test_indonesian_language_and_regional_tag_use_local_prefixes():
    assert question_prefixes("id-ID") == question_prefixes("id")
    assert "berapa biaya" in question_prefixes("id")
    assert "how to" not in question_prefixes("id")
    assert alphabet("id") == list("abcdefghijklmnopqrstuvwxyz")


@pytest.mark.anyio
async def test_indonesian_question_expansion_reaches_google_with_id_locale(client):
    observed = []

    def reply(request):
        observed.append(dict(request.url.params))
        return httpx.Response(200, json=[request.url.params["q"], ["cara belajar digital marketing medan"]])

    with respx.mock:
        respx.get(GOOGLE_URL).mock(side_effect=reply)
        result = await client.call_tool("expand_questions", {"keyword": "digital marketing medan", "hl": "id", "gl": "id"})
    assert not result.is_error
    assert observed
    assert all(q["hl"] == "id" and q["gl"] == "id" for q in observed)
    assert {q["q"] for q in observed} == {f"{prefix} digital marketing medan" for prefix in question_prefixes("id")}
    assert result.structured_content["phrases"][0]["sources"] == ["google"]
