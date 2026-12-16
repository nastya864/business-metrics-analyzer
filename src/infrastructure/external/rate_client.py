import asyncio
from decimal import Decimal, InvalidOperation

import httpx
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from src.domain.exceptions import ExternalServiceError

URL = "https://api.frankfurter.app/latest"


def parse(response, target):
    response.raise_for_status()
    value = Decimal(str(response.json()["rates"][target]))
    if not value.is_finite() or value <= 0:
        raise ValueError("Некорректный курс")
    return value


class RateClient:
    def __init__(self, timeout=5.0):
        self.timeout = timeout

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=0.5, max=4),
        retry=retry_if_exception_type(httpx.TransportError),
        reraise=True,
    )
    def _request(self, base, target):
        return httpx.get(
            URL,
            params={"from": base, "to": target},
            timeout=self.timeout,
            follow_redirects=True,
        )

    def get_rate(self, from_currency, to_currency):
        try:
            return parse(self._request(from_currency, to_currency), to_currency)
        except (
            httpx.HTTPError,
            ValueError,
            TypeError,
            KeyError,
            InvalidOperation,
        ) as exc:
            raise ExternalServiceError("Ошибка получения курса") from exc


async def fetch_rate(client, base, target):
    return parse(await client.get(URL, params={"from": base, "to": target}), target)


async def fetch_rates_concurrently(pairs):
    async with httpx.AsyncClient(timeout=5, follow_redirects=True) as client:
        # Ошибка одной пары не должна лишать нас остальных полученных курсов.
        values = await asyncio.gather(
            *(fetch_rate(client, *pair) for pair in pairs), return_exceptions=True
        )
    return {
        f"{a}/{b}": Decimal("0.00") if isinstance(v, Exception) else v
        for (a, b), v in zip(pairs, values, strict=True)
    }
