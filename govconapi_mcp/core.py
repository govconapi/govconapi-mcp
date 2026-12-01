"""Shared infrastructure for every tool module: the FastMCP instance, the HTTP
client, and the one `_get()` helper every tool calls.

Tool modules live in `tools/`, one file per lifecycle stage (Market Research,
Opportunity Discovery, Capture & Teaming, ...), matching the structure in
PLANNING.md. Each does `from ..core import mcp, _get` and
registers its tools onto this ONE shared `mcp` instance via `@mcp.tool()`, an MCP client connects to one server process, so there is one instance, but
the *definitions* are split across files by stage, not jammed into one file.
"""
from __future__ import annotations

import os

import httpx
from mcp.server.fastmcp import FastMCP

from . import __version__

BASE_URL = os.environ.get("GOVCONAPI_BASE", "https://govconapi.com")
API_KEY = os.environ.get("GOVCONAPI_KEY")
TIMEOUT = 30.0

# The version is read once, from installed metadata, in __init__ (a hardcoded copy drifted twice).
USER_AGENT = f"govconapi-mcp/{__version__}"

mcp = FastMCP("govconapi")
mcp._mcp_server.version = __version__  # FastMCP takes no version; unset, serverInfo reports the SDK's own


NO_KEY = ("GOVCONAPI_KEY environment variable is not set. Get a free trial key at https://govconapi.com and add it "
          "to your MCP client configuration. The regulation lookups work without one: get(kind=\"regulation\" | "
          "\"regulation_deviation\" | \"help_article\"), search(dataset=\"regulations\" | \"regulation_deviations\").")


def _client() -> httpx.AsyncClient:
    # No key: the request goes out without one. The regulation routes are keyless (60 an hour per IP); every other
    # route answers 401, which _get turns into NO_KEY.
    headers = {"User-Agent": USER_AGENT}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    return httpx.AsyncClient(base_url=BASE_URL, headers=headers, timeout=TIMEOUT)


def _drop_none(d: dict) -> dict:
    return {k: v for k, v in d.items() if v is not None and v != ""}


async def _get(path: str, params: dict | None = None) -> dict:
    """Issue a GET request and return parsed JSON, raising friendly errors."""
    async with _client() as client:
        try:
            r = await client.get(path, params=_drop_none(params or {}))
        except httpx.TimeoutException:
            raise RuntimeError(f"GovCon API timed out after {TIMEOUT}s.")
        except httpx.RequestError as e:
            raise RuntimeError(f"Network error reaching GovCon API: {e}")

    # no key on this request (local package, GOVCONAPI_KEY unset). The hosted connector always sends its user's key,
    # so a 401 there keeps the invalid-key message below
    if r.status_code == 401 and "authorization" not in r.request.headers:
        raise RuntimeError(NO_KEY)
    if r.status_code == 401:
        raise RuntimeError(
            "Invalid API key. Check GOVCONAPI_KEY in your MCP config. "
            "Get a key at https://govconapi.com."
        )
    if r.status_code == 402:
        try:
            detail = r.json().get("detail", "Payment required.")
        except Exception:
            detail = "Payment required."
        raise RuntimeError(detail)
    if r.status_code == 429:
        # pass the API's own words (which cap, how long to wait, what raises it) and the real wait
        try:
            detail = r.json().get("detail") or "Rate limit exceeded."
        except Exception:
            detail = "Rate limit exceeded."
        wait = r.headers.get("Retry-After")
        raise RuntimeError(detail + (f" (Retry-After: {wait} s)" if wait and wait not in detail else ""))
    if r.status_code == 400:
        try:
            detail = r.json().get("detail", r.text)
        except Exception:
            detail = r.text
        raise RuntimeError(f"Bad request: {detail}")
    if r.status_code >= 500:
        raise RuntimeError(f"GovCon API error {r.status_code}. Please retry.")
    if r.status_code == 404:
        try:
            detail = r.json().get("detail", "Not found")
        except Exception:
            detail = "Not found"
        raise RuntimeError(f"Not found: {detail}")
    if r.status_code >= 400:
        # Every other refusal (422 on an out-of-range value, 403, ...) is an error too, never a
        # result: a 422 body returned as data reads to the model as a successful call.
        try:
            detail = r.json().get("detail", r.text)
        except Exception:
            detail = r.text
        if isinstance(detail, list):
            detail = "; ".join(
                f"{'.'.join(str(x) for x in (d.get('loc') or [])[1:])}: {d.get('msg')}"
                for d in detail if isinstance(d, dict)) or str(detail)
        raise RuntimeError(f"Bad request: {detail}")

    return r.json()
