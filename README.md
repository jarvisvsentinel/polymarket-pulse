# Polymarket Pulse

A polished CLI tool for monitoring and trading on [Polymarket](https://polymarket.com) prediction markets, built with Python.

## Prerequisites

- Python 3.10+
- A Polymarket account with API credentials
- USDC on Polygon (chain ID 137) for trading
- A proxy wallet address (Magic.link / Polymarket proxy)

## Installation

```bash
# Clone and install in editable mode
git clone <repo-url> && cd polymarket-pulse
pip install -e .
```

This installs the `pulse` command globally.

## Configuration

Copy the example env file and fill in your credentials:

```bash
cp .env.example .env
```

Required environment variables:

| Variable | Description |
|---|---|
| `POLY_PRIVATE_KEY` | Ethereum private key for signing orders |
| `POLY_PROXY_WALLET` | Proxy wallet address (from Polymarket) |
| `POLY_API_KEY` | API key |
| `POLY_API_SECRET` | API secret |
| `POLY_API_PASSPHRASE` | API passphrase |

You can set these in a `.env` file (auto-loaded) or export them in your shell.

> **Security:** Never commit your `.env` file. It is already in `.gitignore`.

## Usage

### Browsing markets

```bash
# Search for markets by keyword
pulse markets "presidential election"

# Get detailed info for a specific market (including token IDs)
pulse market presidential-election-2024

# JSON output for scripting
pulse markets "bitcoin" --json
```

### Checking your account

```bash
# USDC balance and allowance
pulse balance

# Current positions with PnL
pulse positions

# Open orders
pulse orders

# All read commands support --json
pulse positions --json | jq '.[] | .pnl'
```

### Trading

```bash
# Buy 100 shares of an outcome at $0.55
pulse buy <token_id> 0.55 100

# Sell 50 shares at $0.70
pulse sell <token_id> 0.70 50

# Skip confirmation prompt
pulse buy <token_id> 0.60 25 --yes

# Cancel an order
pulse cancel <order_id>
```

Trade commands will prompt for confirmation before executing. Use `--yes` / `-y` to skip.

### Typical workflow

```bash
# 1. Find a market
pulse markets "fed rate"

# 2. Inspect it to get token IDs
pulse market will-the-fed-cut-rates-in-march

# 3. Check your balance
pulse balance

# 4. Place a buy order on the "Yes" outcome
pulse buy 71321044...  0.45 50

# 5. Monitor your position
pulse positions
```

## JSON mode

All read commands (`balance`, `positions`, `orders`, `markets`, `market`) accept a `--json` flag that outputs raw JSON, useful for piping into `jq` or other tools:

```bash
pulse markets "election" --json | jq '.[].title'
pulse orders --json | jq '.[] | select(.side == "BUY")'
```

## Important notes

- **Prices** are between 0.01 and 0.99 (representing probability / cents per share).
- **USDC on Polygon** is required. Bridge USDC to Polygon before trading.
- **Signature type 1** (POLY_PROXY) is used, which is the standard for Magic.link wallets on Polymarket.
- This tool interacts directly with the Polymarket CLOB. Orders are real and involve real funds.

## License

MIT
