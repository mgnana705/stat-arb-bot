import yfinance as yf
import pandas as pd
import numpy as np
import statsmodels.api as sm
from statsmodels.tsa.stattools import coint

# --- 1. DATA INGESTION ---
print("Fetching market data...")
data = yf.download(['SPY', 'QQQ'], start='2023-01-01', end='2024-01-01')
y = data['Close']['QQQ'].squeeze()
x = data['Close']['SPY'].squeeze()

# --- 2. STATISTICAL MATH ---
score, p_value, _ = coint(y, x)
x_with_constant = sm.add_constant(x)
model = sm.OLS(y, x_with_constant).fit()
hedge_ratio = model.params.iloc[1]

spread = y - (hedge_ratio * x)
rolling_mean = spread.rolling(window=20).mean()
rolling_std = spread.rolling(window=20).std()
z_score = (spread - rolling_mean) / rolling_std

# --- 3. SIGNAL GENERATION ---
signals = pd.Series(index=z_score.index, data=0)
signals[z_score < -2.0] = 1   # Buy Spread
signals[z_score > 2.0] = -1   # Sell Spread

# --- 4. PERFORMANCE & PnL ENGINE ---
print("Calculating Strategy Performance...")

# Calculate standard daily percentage returns for both assets
y_returns = y.pct_change()
x_returns = x.pct_change()

# Shift signals by 1 day to avoid Lookahead Bias (Trade tomorrow based on today's signal)
trading_signals = signals.shift(1).fillna(0)

# Calculate the raw strategy return
# If Long (1): +Y return, -X return. If Short (-1): -Y return, +X return.
raw_strategy_returns = trading_signals * (y_returns - (hedge_ratio * x_returns))

# Calculate Transaction Costs (Slippage & Commissions)
# Every time the signal changes (e.g., 0 to 1, or 1 to -1), we pay a toll.
friction_cost = 0.001  # Assume 0.1% cost per trade execution
position_changes = trading_signals.diff().abs().fillna(0)
net_strategy_returns = raw_strategy_returns - (position_changes * friction_cost)

# Calculate Cumulative Returns (How $1 would grow over time)
# We compare our strategy against a simple "Buy and Hold QQQ" baseline
cumulative_market = (1 + y_returns).cumprod()
cumulative_strategy = (1 + net_strategy_returns).cumprod()

# --- 5. OUTPUT METRICS ---
print("\n--- BACKTEST RESULTS (2023) ---")
print(f"Cointegration P-Value : {p_value:.4f} (Under 0.05 is good)")
print(f"Hedge Ratio           : {hedge_ratio:.4f}")
print(f"Total Trades Executed : {position_changes.sum():.0f}")
print(f"Buy & Hold QQQ Return : {(cumulative_market.iloc[-1] - 1) * 100:.2f}%")
print(f"Stat Arb Net Return   : {(cumulative_strategy.iloc[-1] - 1) * 100:.2f}%")