import os
from dotenv import load_dotenv

# Load variables from the local .env file
load_dotenv()

# --- NETWORK CONFIGURATION ---
IBKR_HOST = os.getenv('IBKR_HOST', '127.0.0.1')
ENVIRONMENT = os.getenv('ENVIRONMENT', 'PAPER')

# Automatically route to the correct port based on the environment
if ENVIRONMENT == 'PAPER':
    IBKR_PORT = int(os.getenv('IBKR_PAPER_PORT', 7497))
else:
    IBKR_PORT = int(os.getenv('IBKR_LIVE_PORT', 7496))

# --- TRADING CONFIGURATION ---
# Define the pairs we want our Stat Arb bot to trade.
# Adding a new pair later is as simple as adding 'AAPL', 'MSFT' to this list.
TARGET_SYMBOLS = ['SPY', 'QQQ']

# Contract Defaults
DEFAULT_EXCHANGE = 'SMART'
DEFAULT_CURRENCY = 'USD'
DEFAULT_SECURITY_TYPE = 'STK'

# --- RISK MANAGEMENT CONFIGURATION ---

# Maximum percentage of total capital to allocate to a SINGLE pair trade (e.g., 10%)
MAX_ALLOCATION_PCT = 0.10

# The Daily Kill Switch. If the portfolio drops by this percentage in one day, halt all trading.
MAX_DAILY_DRAWDOWN_PCT = 0.02 

# Hard stop loss for an individual trade (e.g., exit if the pair trade loses 1.5%)
TRADE_STOP_LOSS_PCT = 0.015