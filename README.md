# Binance Futures Testnet Trading Bot

A clean, structured Python CLI application to place orders on Binance Futures Testnet (USDT-M).

Built as part of the Primetrade.ai Python Developer assessment.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API wrapper (HMAC auth)
│   ├── orders.py          # Order placement logic (MARKET, LIMIT, STOP_LIMIT)
│   ├── validators.py      # Input validation with clear error messages
│   └── logging_config.py  # Dual-output logger (file + console)
├── cli.py                 # CLI entry point (argparse)
├── logs/                  # Auto-created on first run
│   └── trading_bot_YYYYMMDD.log
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Clone / unzip the project

```bash
git clone https://github.com/YOUR_USERNAME/trading-bot-primetrade.git
cd trading-bot-primetrade
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Binance Futures Testnet credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with GitHub
3. Go to **API Key** section → Generate a new key pair
4. Copy your **API Key** and **Secret Key**

### 5. Set environment variables (recommended)

```bash
# Linux/macOS
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"

# Windows PowerShell
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_api_secret_here"
```

Alternatively, pass them directly via `--api-key` and `--api-secret` flags.

---

## How to Run

### Market Order (BUY)

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Market Order (SELL)

```bash
python cli.py --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

### Limit Order (BUY)

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 60000
```

### Limit Order (SELL) with custom Time-in-Force

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000 --tif IOC
```

### Stop-Limit Order (BUY) — Bonus feature

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 65000 --stop-price 64800
```

### Using inline credentials instead of env vars

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 \
  --api-key YOUR_KEY --api-secret YOUR_SECRET
```

---

## Sample Output

```
╔══════════════════════════════════════════════╗
║   Binance Futures Testnet  |  Trading Bot    ║
║           Primetrade.ai Assessment           ║
╚══════════════════════════════════════════════╝

[REQUEST] MARKET BUY 0.001 BTCUSDT

==================================================
  ORDER PLACED SUCCESSFULLY ✓
==================================================
  Order ID    : 4058540691
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Status      : FILLED
  Orig Qty    : 0.001
  Executed Qty: 0.001
  Avg Price   : 67810.10
==================================================
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log` automatically.

- **File log**: DEBUG level — full request params, raw API responses, errors
- **Console log**: INFO level — human-readable order summaries

Sample log entries are included in the `logs/` folder.

---

## Assumptions

- Testnet base URL: `https://testnet.binancefuture.com` (USDT-M Futures)
- Default `timeInForce` is `GTC` (Good Till Cancelled); overridable via `--tif`
- No third-party Binance SDK used — all API calls are plain `requests` with manual HMAC-SHA256 signing
- STOP_LIMIT maps to Binance's `STOP` order type on Futures (price + stopPrice)
- Quantity precision may need adjustment per symbol on the real testnet

---

## Dependencies

```
requests>=2.31.0
```

Only the Python standard library + `requests`. No heavy SDKs.

---

## Author

Built for Primetrade.ai Python Developer Assessment

## Note on API Credentials

This project is fully configured for Binance Futures Testnet integration.

For security and privacy reasons, API credentials are not included in this repository. Users must create their own Binance Futures Testnet account and generate API credentials before running the application.

Configuration:

BINANCE_API_KEY=your_api_key

BINANCE_API_SECRET=your_api_secret

The application is designed to work with the Binance Futures Testnet endpoint and can be executed once valid credentials are provided.
