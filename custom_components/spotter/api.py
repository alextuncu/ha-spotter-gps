"""Minimal client for the calls made by the Spotter web app. Not an official API."""
import asyncio
import time

import aiohttp

from .const import API_URL, API_VERSION, CLIENT_ID, SCOPE, TOKEN_URL

TIMEOUT = aiohttp.ClientTimeout(total=20)


class SpotterError(Exception):
    """Spotter could not be reached or answered unexpectedly."""


class SpotterAuthError(SpotterError):
    """The password or token was rejected."""


class SpotterClient:
    def __init__(self, session, refresh_token=None, on_refresh_token=None):
        self._session = session
        self._refresh_token = refresh_token
        self._on_refresh_token = on_refresh_token
        self._access_token = None
        self._expires = 0.0
        # Refresh tokens can be single-use, so only one request may renew at a time.
        self._lock = asyncio.Lock()

    @property
    def refresh_token(self):
        return self._refresh_token

    async def login(self, email, password):
        await self._token(
            {"grant_type": "password", "username": email, "password": password, "scope": SCOPE}
        )
        if not self._refresh_token:
            raise SpotterError("Spotter returned no refresh token")

    async def _refresh(self):
        await self._token({"grant_type": "refresh_token", "refresh_token": self._refresh_token})

    async def _token(self, data):
        try:
            async with self._session.post(
                TOKEN_URL, data={**data, "client_id": CLIENT_ID}, timeout=TIMEOUT
            ) as resp:
                status = resp.status
                body = await resp.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
            raise SpotterError(f"Token request failed: {type(err).__name__}") from err
        if not isinstance(body, dict):
            body = {}
        if status == 401 or (status == 400 and body.get("error") == "invalid_grant"):
            raise SpotterAuthError("Spotter rejected the sign-in")
        if status != 200 or not body.get("access_token"):
            raise SpotterError(f"Token request returned HTTP {status}")
        self._access_token = body["access_token"]
        # Renew a minute early so a token never expires mid-request.
        self._expires = time.monotonic() + float(body.get("expires_in", 3600)) - 60
        new = body.get("refresh_token")
        if new and new != self._refresh_token:
            self._refresh_token = new
            if self._on_refresh_token:
                self._on_refresh_token(new)

    async def devices(self):
        status, body = await self._call("get", "api/device/devicelist", want_json=True)
        if status != 200 or not isinstance(body, dict) or not isinstance(body.get("devices"), list):
            raise SpotterError(f"Device list returned HTTP {status}")
        return {d["deviceID"]: d for d in body["devices"] if "deviceID" in d}

    async def locate(self, device_id):
        """Ask the watch for a fresh position, like the app's location request."""
        status, _ = await self._call("post", f"api/Device/WhereAmIAsync?DeviceID={int(device_id)}")
        if status not in (200, 204):
            raise SpotterError(f"Location request returned HTTP {status}")

    async def _call(self, method, path, want_json=False):
        async with self._lock:
            if not self._access_token or time.monotonic() >= self._expires:
                await self._refresh()
            status, body = await self._send(method, path, want_json)
            if status == 401:
                await self._refresh()
                status, body = await self._send(method, path, want_json)
        if status == 401:
            raise SpotterAuthError("Spotter rejected the token")
        return status, body

    async def _send(self, method, path, want_json):
        headers = {"Authorization": f"Bearer {self._access_token}", "X-Version": API_VERSION}
        try:
            async with getattr(self._session, method)(
                f"{API_URL}{path}", headers=headers, timeout=TIMEOUT
            ) as resp:
                body = await resp.json(content_type=None) if want_json and resp.status == 200 else None
                return resp.status, body
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as err:
            raise SpotterError(f"Request failed: {type(err).__name__}") from err
