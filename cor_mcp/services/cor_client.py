from __future__ import annotations

import base64
import json
import time

import httpx
from loguru import logger

from cor_mcp.settings import Settings


class CorClient:
    """HTTP client for COR API with OAuth2 token lifecycle."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._access_token: str | None = None
        self._refresh_token: str | None = None
        self._token_expires_at: float = 0
        self._client: httpx.AsyncClient | None = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self._settings.COR_BASE_URL,
                timeout=self._settings.API_TIMEOUT,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
            )
        return self._client

    async def _authenticate(self) -> None:
        """Acquire OAuth2 token via client credentials."""
        credentials = base64.b64encode(
            f"{self._settings.COR_API_KEY}:{self._settings.COR_CLIENT_SECRET}".encode()
        ).decode()

        async with httpx.AsyncClient(timeout=self._settings.API_TIMEOUT) as auth_client:
            response = await auth_client.post(
                self._settings.COR_AUTH_URL,
                headers={
                    "Authorization": f"Basic {credentials}",
                    "Content-Type": "application/json",
                },
                json={
                    "grant_type": "client_credentials",
                    "client_id": self._settings.COR_API_KEY,
                    "client_secret": self._settings.COR_CLIENT_SECRET,
                },
            )
            response.raise_for_status()
            data = response.json()

        self._access_token = data.get("access_token") or data.get("token")
        self._refresh_token = data.get("refresh_token")
        expires_in = data.get("expires_in", 3600)
        self._token_expires_at = time.time() + expires_in - 60  # refresh 60s early
        logger.info("COR API token acquired, expires in {}s", expires_in)

    async def _refresh(self) -> None:
        """Refresh token if we have a refresh token, otherwise re-authenticate."""
        if not self._refresh_token:
            await self._authenticate()
            return

        try:
            async with httpx.AsyncClient(timeout=self._settings.API_TIMEOUT) as auth_client:
                response = await auth_client.post(
                    f"{self._settings.COR_BASE_URL}/oauth/refreshtoken",
                    json={"refresh_token": self._refresh_token},
                    headers={"Content-Type": "application/json"},
                )
                response.raise_for_status()
                data = response.json()

            self._access_token = data.get("access_token") or data.get("token")
            self._refresh_token = data.get("refresh_token", self._refresh_token)
            expires_in = data.get("expires_in", 3600)
            self._token_expires_at = time.time() + expires_in - 60
            logger.info("COR API token refreshed")
        except Exception:
            logger.warning("Token refresh failed, re-authenticating")
            await self._authenticate()

    async def _ensure_token(self) -> None:
        """Ensure we have a valid token."""
        if self._access_token is None or time.time() >= self._token_expires_at:
            if self._access_token is None:
                await self._authenticate()
            else:
                await self._refresh()

    async def _request(
        self,
        method: str,
        path: str,
        params: dict | None = None,
        json_data: dict | None = None,
        retry_on_401: bool = True,
    ) -> dict:
        """Make authenticated request to COR API."""
        await self._ensure_token()

        headers = {"Authorization": f"Bearer {self._access_token}"}

        try:
            response = await self.client.request(
                method,
                path,
                params=params,
                json=json_data,
                headers=headers,
            )

            if response.status_code == 401 and retry_on_401:
                logger.warning("Got 401, refreshing token")
                await self._refresh()
                return await self._request(
                    method, path, params, json_data, retry_on_401=False
                )

            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            logger.error("COR API error: {} {}", e.response.status_code, path)
            try:
                error_body = e.response.json()
            except Exception:
                error_body = {"detail": e.response.text}
            return {"error": True, "status_code": e.response.status_code, **error_body}
        except Exception as e:
            logger.error("COR API request failed: {}", str(e))
            return {"error": True, "message": str(e)}

    async def get(self, path: str, params: dict | None = None) -> dict:
        return await self._request("GET", path, params=params)

    async def post(self, path: str, data: dict | None = None) -> dict:
        return await self._request("POST", path, json_data=data)

    async def put(self, path: str, data: dict | None = None) -> dict:
        return await self._request("PUT", path, json_data=data)

    async def delete(self, path: str) -> dict:
        return await self._request("DELETE", path)

    async def get_paginated(
        self, path: str, params: dict | None = None, page: int = 1
    ) -> dict:
        """GET with pagination support."""
        params = params or {}
        params["page"] = page
        return await self.get(path, params=params)

    async def close(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None
