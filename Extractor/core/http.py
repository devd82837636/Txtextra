"""Run blocking HTTP calls in a worker thread so the bot's event loop never stalls."""
import asyncio

import requests

DEFAULT_TIMEOUT = 30


async def acall(fn, *args, **kwargs):
    """await acall(requests.get, url, headers=h) / await acall(scraper.post, url, data=d)"""
    kwargs.setdefault("timeout", DEFAULT_TIMEOUT)
    return await asyncio.to_thread(fn, *args, **kwargs)


async def aget(url, **kwargs):
    return await acall(requests.get, url, **kwargs)


async def apost(url, **kwargs):
    return await acall(requests.post, url, **kwargs)
