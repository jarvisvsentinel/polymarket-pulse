"""Wrapper around py_clob_client for Polymarket interactions."""

from __future__ import annotations

import os
import sys
from functools import cached_property

import httpx
from dotenv import load_dotenv
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import ApiCreds

load_dotenv()

CLOB_HOST = "https://clob.polymarket.com"
DATA_API = "https://data-api.polymarket.com"
GAMMA_API = "https://gamma-api.polymarket.com"
CHAIN_ID = 137


def _require_env(name: str) -> str:
    """Get a required environment variable or exit with a helpful message."""
    value = os.environ.get(name)
    if not value:
        from rich.console import Console

        Console(stderr=True).print(
            f"[red bold]Error:[/] environment variable [yellow]{name}[/] is not set.\n"
            f"Set it in your shell or in a [cyan].env[/] file. "
            f"See [cyan].env.example[/] for reference."
        )
        sys.exit(1)
    return value


class PulseClient:
    """Thin wrapper that lazily initializes ClobClient with env-var config."""

    @cached_property
    def _creds(self) -> ApiCreds:
        return ApiCreds(
            api_key=_require_env("POLY_API_KEY"),
            api_secret=_require_env("POLY_API_SECRET"),
            api_passphrase=_require_env("POLY_API_PASSPHRASE"),
        )

    @cached_property
    def clob(self) -> ClobClient:
        private_key = _require_env("POLY_PRIVATE_KEY")
        funder = _require_env("POLY_PROXY_WALLET")
        client = ClobClient(
            CLOB_HOST,
            key=private_key,
            chain_id=CHAIN_ID,
            signature_type=1,  # POLY_PROXY for Magic.link wallets
            funder=funder,
            creds=self._creds,
        )
        return client

    # ── read helpers ──────────────────────────────────────────────

    def get_balance(self) -> dict:
        """Return USDC balance and allowance info."""
        balance = self.clob.get_balance_allowance()
        return balance

    def get_positions(self) -> list[dict]:
        """Return current positions."""
        return self.clob.get_positions()

    def get_orders(self) -> list[dict]:
        """Return open orders."""
        return self.clob.get_orders().get("orders", [])

    def search_markets(self, query: str) -> list[dict]:
        """Search active markets via the Gamma API."""
        resp = httpx.get(
            f"{GAMMA_API}/events",
            params={"title": query, "active": True, "closed": False, "limit": 20},
            timeout=15,
        )
        resp.raise_for_status()
        return resp.json()

    def get_market(self, slug: str) -> dict:
        """Get a single market by slug from the Gamma API."""
        resp = httpx.get(
            f"{GAMMA_API}/events",
            params={"slug": slug, "limit": 1},
            timeout=15,
        )
        resp.raise_for_status()
        events = resp.json()
        if not events:
            return {}
        return events[0]

    # ── trade helpers ─────────────────────────────────────────────

    def buy(self, token_id: str, price: float, size: float) -> dict:
        """Place a limit buy order."""
        from py_clob_client.order_builder.constants import BUY

        order = self.clob.create_and_post_order(
            {
                "tokenID": token_id,
                "price": price,
                "size": size,
                "side": BUY,
            }
        )
        return order

    def sell(self, token_id: str, price: float, size: float) -> dict:
        """Place a limit sell order."""
        from py_clob_client.order_builder.constants import SELL

        order = self.clob.create_and_post_order(
            {
                "tokenID": token_id,
                "price": price,
                "size": size,
                "side": SELL,
            }
        )
        return order

    def cancel(self, order_id: str) -> dict:
        """Cancel an open order."""
        return self.clob.cancel(order_id)


# Module-level singleton — created lazily on first attribute access.
pulse_client = PulseClient()
