# Binance Futures Testnet Trading Bot

A production-quality Python Command-Line Interface (CLI) application built to connect with the **Binance USDT-M Futures Testnet** API. This bot allows users to place both **MARKET** and **LIMIT** orders on both sides (**BUY** and **SELL**) with robust input validation, comprehensive file logging, and beautiful styled terminal outputs using the `rich` library.

---

## Features

1. **Order Types Supported**:
   - `MARKET` orders (executed immediately at market price)
   - `LIMIT` orders (placed in order book, requires target price)
2. **Order Sides Supported**:
   - `BUY` (Long position entry or Short position cover)
   - `SELL` (Short position entry or Long position close)
3. **Advanced Input Validation**:
   - Validation for symbols (case-insensitive checks, alphanumeric, length boundaries).
   - Validation for order sides and types.
   - Validation for trade quantities (must be float > 0).
   - Price verification (strictly required for `LIMIT` orders, must be > 0).
4. **Professional UI & Visualization**:
   - Prints clean formatted summaries of request parameters.
   - Highlights responses with styled text matching standard output specifications.
   - Supplementary execution recap tables leveraging the Python `rich` library.
5. **Robust Error Handling**:
   - Handles network problems, invalid user parameter inputs, missing environment config, `BinanceAPIException`, `BinanceOrderException`, and unexpected system faults.
6. **Detailed Audit Logging**:
   - Fully trace order placement requests, API replies, exceptions, and validation failures in the `logs/trading_bot.log` file.

---

## Project Structure

The project has been structured according to clean architecture principles to isolate concern layers properly:

```
trading_bot/
│
├── bot/
│   ├── __init__.py          # Core package indicators and metadata
│   ├── client.py            # API client initialization and futures order creation
│   ├── logging_config.py    # Console and file logger configuration (creates logs/)
│   ├── orders.py            # Main business orchestrator and response normalizer
│   └── validators.py        # Input sanity checks (symbols, quantities, prices, etc.)
│
├── logs/
│   └── trading_bot.log      # Created automatically on execution to record all logs
│
├── .env.example             # Template env file for testnet API credentials
├── cli.py                   # Main argparse command runner and terminal UI
├── requirements.txt         # Project dependencies list
└── README.md                # Comprehensive documentation (this file)
```

### Module Responsibilities
- **`cli.py`**: Interacts with the terminal shell. Configures command-line parser parameters, triggers validation, executes the transaction pipeline, and presents success/error messages cleanly to the user.
- **`bot/validators.py`**: Pure functions containing business constraints to validate trading pair structure, side types, order sizes, and price levels before touching any external network.
- **`bot/client.py`**: Interface layer communicating directly with Binance. Uses `python-binance` to target the `USDT-M Futures Testnet` using testnet endpoints.
- **`bot/orders.py`**: Intercepts parsed data, manages client lifetimes, dispatches order calls, formats responses, and handles all exceptions to prevent unexpected runtime termination.
- **`bot/logging_config.py`**: Standardizes log layout formats, directs system traces to files (at `DEBUG` level) and critical warnings to standard output streams.

---

## Setup Instructions

### 1. Prerequisites
- **Python**: Version **3.11** or greater is required.
- **Binance Futures Testnet API Keys**: Required for placing trades. See instructions below.

### 2. How to create Binance Futures Testnet API keys
1. Visit the [Binance Futures Testnet Portal](https://testnet.binancefuture.com).
2. Log in using your email/social account (you do not need a live verified mainnet account for testnet trading).
3. On the main trading interface dashboard, scroll to the bottom sections and look for the **API Key** tab.
4. Click on **Register** or **Create API Key**.
5. Copy your **API Key** and **Secret Key**. Save them securely as they are only shown once!

### 3. Environment Variable Configuration
1. In the project root (`trading_bot/`), copy the `.env.example` file and rename it to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Open your new `.env` file in an editor and insert your testnet credentials:
   ```ini
   BINANCE_API_KEY=your_copied_testnet_api_key
   BINANCE_API_SECRET=your_copied_testnet_secret_key
   ```

### 4. Install Dependencies
It is highly recommended to use a Python virtual environment to prevent package version conflicts:

```bash
# Create a virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

---

## How to Run

Place orders using the `cli.py` script. The following arguments are accepted:
- `--symbol` (Required) e.g., `BTCUSDT`, `ETHUSDT`
- `--side` (Required) `BUY` or `SELL`
- `--type` (Required) `MARKET` or `LIMIT`
- `--quantity` (Required) Order amount (must be positive float)
- `--price` (Required only for `LIMIT` orders) Target order price

---

## Command Examples and Expected Outputs

### 1. MARKET Order Example (BUY)

Placing a MARKET order to BUY `0.001` BTCUSDT:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

#### Expected Terminal Output:
```
==================================================
ORDER REQUEST
==================================================
Symbol      : BTCUSDT
Side        : BUY
Type        : MARKET
Quantity    : 0.001

==================================================
ORDER RESPONSE
==================================================
Order ID    : 12345678
Status      : FILLED
ExecutedQty : 0.001
Avg Price   : 94750.12

SUCCESS: Order placed successfully.
```

*(Followed by a visual Rich table summarizing the execution properties)*

---

### 2. LIMIT Order Example (SELL)

Placing a LIMIT order to SELL `0.001` BTCUSDT at `$98,000`:

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 98000
```

#### Expected Terminal Output:
```
==================================================
ORDER REQUEST
==================================================
Symbol      : BTCUSDT
Side        : SELL
Type        : LIMIT
Quantity    : 0.001
Price       : 98000

==================================================
ORDER RESPONSE
==================================================
Order ID    : 98765432
Status      : NEW

SUCCESS: Limit order placed successfully.
```

*(Followed by a visual Rich table summarizing the execution properties)*

---

## Error Handling Scenarios

If an error is triggered, the program outputs a clean error block and logs the full technical stack trace:

### Example: Validation Failure (Missing Price on LIMIT)
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001
```
#### Output:
```
==================================================
ORDER REQUEST
==================================================
Symbol      : BTCUSDT
Side        : BUY
Type        : LIMIT
Quantity    : 0.001

==================================================
ORDER ERROR
==================================================
ERROR: Validation Error: Price is required for LIMIT orders.
```

---

## Logging Audit

All transactions, credentials states, parameters checks, and API exchanges are written to `logs/trading_bot.log`. 

Example file log entries:
```text
[2026-05-28 00:05:12] [INFO    ] [cli] Trading Bot CLI started.
[2026-05-28 00:05:12] [INFO    ] [cli] Initiating order processing: symbol=BTCUSDT, side=BUY, type=MARKET, qty=0.001, price=None
[2026-05-28 00:05:12] [DEBUG   ] [bot.client] Initializing Binance Client with Testnet configuration...
[2026-05-28 00:05:13] [INFO    ] [bot.client] Successfully initialized Binance Futures Testnet Client.
[2026-05-28 00:05:13] [INFO    ] [bot.client] Placing MARKET Order: symbol=BTCUSDT, side=BUY, quantity=0.001
[2026-05-28 00:05:13] [DEBUG   ] [bot.client] API Request Detail (futures_create_order): symbol=BTCUSDT, side=BUY, type=MARKET, quantity=0.001
[2026-05-28 00:05:14] [DEBUG   ] [bot.client] API Response Detail: {'orderId': 12345678, 'symbol': 'BTCUSDT', 'status': 'FILLED', 'executedQty': '0.001', 'avgPrice': '94750.12', ...}
[2026-05-28 00:05:14] [INFO    ] [bot.client] MARKET Order placed successfully. OrderID: 12345678
[2026-05-28 00:05:14] [INFO    ] [cli] Order execution succeeded. OrderId: 12345678
```

---

## Key Assumptions

1. **Time In Force (TIF)**: `LIMIT` orders use `GTC` (Good 'Till Cancelled) by default to assure that orders persist in the order book until either manually filled or cancelled.
2. **Tick/Step Size Constraints**: Symbol precisions (like minimum increments of price and quantities) differ per pair. This application performs basic float checks. In case of tick violations, the Binance Testnet API will reject the order with specific codes (e.g., `-1111` or `-1013`), which the client will catch and output as clean descriptive errors.
3. **Execution Environment**: We assume standard execution via a command terminal with Python 3.11+. The terminal should ideally support standard ANSI escape sequences for proper rendering of the colored `rich` layout blocks (standard Windows Powershell/CMD and Linux/macOS terminals support this out of the box).
