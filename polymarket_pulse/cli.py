"""Polymarket Pulse CLI — monitor and trade on Polymarket prediction markets."""

from __future__ import annotations

from typing import Optional

import typer

from polymarket_pulse.client import pulse_client
from polymarket_pulse.display import (
    console,
    display_balance,
    display_market_detail,
    display_markets,
    display_orders,
    display_positions,
    print_error,
    print_json,
)

app = typer.Typer(
    name="pulse",
    help="Polymarket Pulse — monitor and trade on Polymarket prediction markets.",
    no_args_is_help=True,
    rich_markup_mode="rich",
)


def _handle_json(flag: bool, data, display_fn):
    """If --json is set print raw JSON, otherwise use the rich display function."""
    if flag:
        print_json(data)
    else:
        display_fn(data)


# ── Read commands ─────────────────────────────────────────────────


@app.command()
def balance(
    json_output: bool = typer.Option(False, "--json", help="Output raw JSON"),
):
    """Show USDC balance and allowance for your wallet."""
    try:
        data = pulse_client.get_balance()
        _handle_json(json_output, data, display_balance)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(1)


@app.command()
def positions(
    json_output: bool = typer.Option(False, "--json", help="Output raw JSON"),
):
    """Show current positions with PnL."""
    try:
        data = pulse_client.get_positions()
        _handle_json(json_output, data, display_positions)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(1)


@app.command()
def orders(
    json_output: bool = typer.Option(False, "--json", help="Output raw JSON"),
):
    """List open orders."""
    try:
        data = pulse_client.get_orders()
        _handle_json(json_output, data, display_orders)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(1)


@app.command()
def markets(
    query: str = typer.Argument(..., help="Search term for market titles"),
    json_output: bool = typer.Option(False, "--json", help="Output raw JSON"),
):
    """Search active markets by keyword."""
    try:
        data = pulse_client.search_markets(query)
        _handle_json(json_output, data, display_markets)
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(1)


@app.command()
def market(
    slug: str = typer.Argument(..., help="Market slug (from URL or search results)"),
    json_output: bool = typer.Option(False, "--json", help="Output raw JSON"),
):
    """Get detailed info for a single market by slug."""
    try:
        data = pulse_client.get_market(slug)
        if not data:
            print_error(f"No market found with slug: {slug}")
            raise typer.Exit(1)
        _handle_json(json_output, data, display_market_detail)
    except typer.Exit:
        raise
    except Exception as exc:
        print_error(str(exc))
        raise typer.Exit(1)
