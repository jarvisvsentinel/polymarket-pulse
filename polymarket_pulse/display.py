"""Rich formatting helpers for Polymarket Pulse CLI output."""

from __future__ import annotations

import json
from typing import Any

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

console = Console()
err_console = Console(stderr=True)


def print_json(data: Any) -> None:
    """Print data as formatted JSON."""
    console.print_json(json.dumps(data, default=str))


def print_error(message: str) -> None:
    """Print an error message to stderr."""
    err_console.print(f"[red bold]Error:[/] {message}")


def print_success(message: str) -> None:
    """Print a success message."""
    console.print(f"[green bold]✓[/] {message}")


# ── Balance ───────────────────────────────────────────────────────

def display_balance(data: dict) -> None:
    """Display USDC balance and allowance in a panel."""
    balance = data.get("balance", "—")
    allowance = data.get("allowance", "—")

    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column("label", style="bold")
    table.add_column("value", style="cyan")
    table.add_row("USDC Balance", str(balance))
    table.add_row("Allowance", str(allowance))

    console.print(Panel(table, title="[bold]Wallet Balance[/]", border_style="blue"))


# ── Positions ─────────────────────────────────────────────────────

def display_positions(positions: list[dict]) -> None:
    """Display current positions in a table."""
    if not positions:
        console.print("[dim]No open positions.[/]")
        return

    table = Table(title="Positions", show_lines=True)
    table.add_column("Market", style="bold", max_width=40)
    table.add_column("Outcome", style="cyan")
    table.add_column("Size", justify="right")
    table.add_column("Avg Price", justify="right")
    table.add_column("Cur Price", justify="right")
    table.add_column("PnL", justify="right")

    for pos in positions:
        pnl = pos.get("pnl", pos.get("unrealizedPnl", "—"))
        pnl_str = str(pnl)
        pnl_style = "green" if str(pnl).startswith("-") is False and pnl != "—" else "red"
        if pnl == "—" or float(pnl) == 0:
            pnl_style = "dim"

        table.add_row(
            pos.get("market", pos.get("title", "—")),
            pos.get("outcome", "—"),
            str(pos.get("size", "—")),
            str(pos.get("avgPrice", "—")),
            str(pos.get("curPrice", pos.get("price", "—"))),
            Text(pnl_str, style=pnl_style),
        )

    console.print(table)


# ── Orders ────────────────────────────────────────────────────────

def display_orders(orders: list[dict]) -> None:
    """Display open orders in a table."""
    if not orders:
        console.print("[dim]No open orders.[/]")
        return

    table = Table(title="Open Orders", show_lines=True)
    table.add_column("ID", style="dim", max_width=12)
    table.add_column("Side", style="bold")
    table.add_column("Token ID", max_width=16)
    table.add_column("Price", justify="right", style="cyan")
    table.add_column("Size", justify="right")
    table.add_column("Filled", justify="right")
    table.add_column("Status")

    for order in orders:
        side = order.get("side", "—")
        side_style = "green" if side == "BUY" else "red"
        table.add_row(
            str(order.get("id", "—"))[:12],
            Text(side, style=side_style),
            str(order.get("tokenID", order.get("asset_id", "—")))[:16],
            str(order.get("price", "—")),
            str(order.get("original_size", order.get("size", "—"))),
            str(order.get("size_matched", order.get("filled", "0"))),
            order.get("status", "—"),
        )

    console.print(table)


# ── Markets ───────────────────────────────────────────────────────

def display_markets(events: list[dict]) -> None:
    """Display market search results."""
    if not events:
        console.print("[dim]No markets found.[/]")
        return

    table = Table(title="Markets", show_lines=True)
    table.add_column("#", style="dim", justify="right")
    table.add_column("Title", style="bold", max_width=50)
    table.add_column("Slug", style="cyan", max_width=30)
    table.add_column("Liquidity", justify="right")
    table.add_column("Volume", justify="right")
    table.add_column("End Date", style="dim")

    for i, event in enumerate(events, 1):
        table.add_row(
            str(i),
            event.get("title", "—"),
            event.get("slug", "—"),
            _fmt_usd(event.get("liquidity")),
            _fmt_usd(event.get("volume")),
            str(event.get("endDate", "—"))[:10],
        )

    console.print(table)


def display_market_detail(event: dict) -> None:
    """Display detailed info for a single market."""
    if not event:
        console.print("[dim]Market not found.[/]")
        return

    console.print(
        Panel(
            f"[bold]{event.get('title', '—')}[/]\n\n"
            f"[dim]Slug:[/]       {event.get('slug', '—')}\n"
            f"[dim]Liquidity:[/]  {_fmt_usd(event.get('liquidity'))}\n"
            f"[dim]Volume:[/]     {_fmt_usd(event.get('volume'))}\n"
            f"[dim]End Date:[/]   {str(event.get('endDate', '—'))[:10]}\n"
            f"[dim]Active:[/]     {event.get('active', '—')}",
            title="[bold]Market Detail[/]",
            border_style="blue",
        )
    )

    markets = event.get("markets", [])
    if markets:
        table = Table(title="Outcomes", show_lines=True)
        table.add_column("Outcome", style="bold")
        table.add_column("Token ID", style="dim", max_width=20)
        table.add_column("Price", justify="right", style="cyan")

        for mkt in markets:
            outcomes = mkt.get("outcomes", "")
            token_ids = mkt.get("clobTokenIds", "")
            prices = mkt.get("outcomePrices", "")

            if isinstance(outcomes, str):
                outcomes = json.loads(outcomes) if outcomes else []
            if isinstance(token_ids, str):
                token_ids = json.loads(token_ids) if token_ids else []
            if isinstance(prices, str):
                prices = json.loads(prices) if prices else []

            for j, outcome in enumerate(outcomes):
                tid = token_ids[j] if j < len(token_ids) else "—"
                price = prices[j] if j < len(prices) else "—"
                table.add_row(outcome, str(tid)[:20], str(price))

        console.print(table)


# ── Trade results ─────────────────────────────────────────────────

def display_order_result(result: dict, action: str = "placed") -> None:
    """Display the result of a trade action."""
    order_id = result.get("orderID", result.get("id", "—"))
    console.print(
        Panel(
            f"[bold green]Order {action}[/]\n\n"
            f"[dim]Order ID:[/]  {order_id}\n"
            f"[dim]Status:[/]    {result.get('status', '—')}",
            border_style="green",
        )
    )


# ── Helpers ───────────────────────────────────────────────────────

def _fmt_usd(value: Any) -> str:
    """Format a value as USD."""
    if value is None:
        return "—"
    try:
        return f"${float(value):,.2f}"
    except (ValueError, TypeError):
        return str(value)
