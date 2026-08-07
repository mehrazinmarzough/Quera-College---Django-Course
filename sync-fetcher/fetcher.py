import asyncio

import httpx


async def fetch_one(resource: dict) -> dict:
    name = resource['name']
    delay = resource['delay']

    await asyncio.sleep(delay)

    answer = {
        "name": name,
        "delay": delay,
        "status": "done"}

    return answer


async def fetch_all(resources: list[dict]) -> list[dict]:
    tasks = [fetch_one(resource) for resource in resources]
    answers = await asyncio.gather(*tasks)

    return answers


def run_fetcher(resources: list[dict]) -> list[dict]:
    return asyncio.run(fetch_all(resources))


async def fetch_url(url: str) -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(url)

    answer = {
        "url": url,
        "status_code": response.status_code,
        "body_length": len(response.text)
    }

    return answer
