import asyncio
from time import perf_counter

import httpx
import respx

from src.infrastructure.external.rate_client import (
    URL,
    fetch_rate,
    fetch_rates_concurrently,
)


async def mock_rate(request):
    await asyncio.sleep(0.5)
    return httpx.Response(200, json={"rates": {request.url.params["to"]: 1}})


async def main():
    pairs = [("USD", code) for code in ("EUR", "JPY", "GBP", "CHF", "CAD")]
    with respx.mock() as router:
        router.get(URL).mock(side_effect=mock_rate)
        start = perf_counter()
        async with httpx.AsyncClient() as client:
            sequential = [await fetch_rate(client, *pair) for pair in pairs]
        middle = perf_counter()
        concurrent = await fetch_rates_concurrently(pairs)
        end = perf_counter()
        assert sequential == list(concurrent.values())
        print(
            f"Последовательно — {middle - start:.3f} с. Конкурентно — {end - middle:.3f} с. Ускорение — {(middle - start) / (end - middle):.2f} раза."
        )


if __name__ == "__main__":
    asyncio.run(main())
