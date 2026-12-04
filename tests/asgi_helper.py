"""
Tiny synchronous client for a FastAPI app, built on httpx only.
(Starlette's TestClient warns that it wants the extra package httpx2; we avoid a new library.)
"""
import asyncio

import httpx


class SyncClient:
    def __init__(self, app):
        self.app = app

    def _request(self, method, url, **kwargs):
        async def run():
            transport = httpx.ASGITransport(app=self.app)
            async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as c:
                return await c.request(method, url, **kwargs)
        return asyncio.run(run())

    def get(self, url, **kwargs):
        return self._request("GET", url, **kwargs)

    def post(self, url, **kwargs):
        return self._request("POST", url, **kwargs)
