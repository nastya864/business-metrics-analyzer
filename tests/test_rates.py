from decimal import Decimal

import httpx
import pytest
import respx

from src.domain.exceptions import ExternalServiceError
from src.infrastructure.external.rate_client import (
    URL,
    RateClient,
    fetch_rates_concurrently,
)


@respx.mock
def test_rate():
    respx.get(URL).respond(200, json={"rates": {"EUR": 0.92}})
    assert RateClient().get_rate("USD", "EUR") == Decimal("0.92")


@respx.mock
def test_retry():
    route = respx.get(URL).mock(side_effect=httpx.ConnectTimeout("timeout"))
    with pytest.raises(ExternalServiceError):
        RateClient().get_rate("USD", "EUR")
    assert route.call_count == 3


@pytest.mark.asyncio
@respx.mock
async def test_partial_failure():
    respx.get(URL, params={"from": "USD", "to": "EUR"}).respond(
        200, json={"rates": {"EUR": 0.92}}
    )
    respx.get(URL, params={"from": "USD", "to": "JPY"}).respond(503)
    assert await fetch_rates_concurrently([("USD", "EUR"), ("USD", "JPY")]) == {
        "USD/EUR": Decimal("0.92"),
        "USD/JPY": 0,
    }
