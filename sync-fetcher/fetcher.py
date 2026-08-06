import asyncio


async def fetch_one(resource: dict) -> dict:
    """
    Simulate fetching one resource.

    Expected behavior:
    - wait for resource["delay"] seconds using asyncio.sleep
    - return a new dict with keys: name, delay, status
    - status must be "done"
    """
    # TODO: implement this function
    raise NotImplementedError


async def fetch_all(resources: list[dict]) -> list[dict]:
    """
    Fetch all resources concurrently.

    Requirements:
    - use asyncio.gather(...)
    - preserve input order in output
    - return [] if resources is empty
    """
    # TODO: implement this function
    raise NotImplementedError


def run_fetcher(resources: list[dict]) -> list[dict]:
    """
    Run the async fetcher from synchronous code.

    Requirements:
    - use asyncio.run(...)
    """
    # TODO: implement this function
    raise NotImplementedError


async def fetch_url(url: str) -> dict:
    """
    Send an async GET request to the given URL using httpx.

    Requirements:
    - use httpx.AsyncClient as an async context manager
    - return a dict with keys: url, status_code, body_length
    """
    # TODO: implement this function
    raise NotImplementedError
