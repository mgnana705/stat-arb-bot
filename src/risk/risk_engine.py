import logging
import sys
import os

# Enterprise Python Routing
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class RiskManager:
    def __init__(self, starting_capital):
        """
        Initializes the Risk Engine with the morning's starting balance.
        """
        self.starting_capital = starting_capital
        self.trading_halted = False
        logging.info(f"Risk Engine Initialized. Starting Capital: ${self.starting_capital}")

    def check_daily_drawdown(self, current_capital):
        """
        Rule 1: The Kill Switch. Have we lost too much money today?
        """
        if self.trading_halted:
            logging.error("RISK REJECTION: Trading is currently HALTED due to previous drawdown limits.")
            return False

        drawdown = (self.starting_capital - current_capital) / self.starting_capital
        
        if drawdown >= config.MAX_DAILY_DRAWDOWN_PCT:
            logging.critical(f"KILL SWITCH TRIGGERED: Daily drawdown of {drawdown:.2%} exceeds limit of {config.MAX_DAILY_DRAWDOWN_PCT:.2%}!")
            self.trading_halted = True
            return False
            
        return True

    def approve_trade(self, pair_name, current_capital, required_capital):
        """
        Rule 2 & 3: Capital Allocation and Buying Power.
        """
        logging.info(f"Risk Engine evaluating proposed trade for {pair_name}...")

        # 1. Check if the kill switch is already active
        if not self.check_daily_drawdown(current_capital):
            return False

        # 2. Check Allocation Limits (Don't bet the farm)
        max_allowed_capital = current_capital * config.MAX_ALLOCATION_PCT
        if required_capital > max_allowed_capital:
            logging.warning(f"RISK REJECTION: Trade requires ${required_capital:.2f}, which exceeds {config.MAX_ALLOCATION_PCT*100}% allocation limit (${max_allowed_capital:.2f}).")
            return False

        # 3. Check Buying Power (Do we actually have the cash?)
        if required_capital > current_capital:
            logging.warning(f"RISK REJECTION: Insufficient buying power. Have ${current_capital:.2f}, need ${required_capital:.2f}.")
            return False

        # If it passes all checks, the underwriter stamps it.
        logging.info(f"RISK APPROVED: Trade for {pair_name} falls within risk parameters.")
        return True

# --- LOCAL TESTING BLOCK ---
# This code only runs if you execute this file directly. 
# It lets us test the logic without connecting to IBKR.
if __name__ == "__main__":
    print("\n--- RUNNING RISK ENGINE SIMULATION ---")
    
    # Simulate your paper account
    account_balance = 22845.00
    
    # Instantiate the underwriter
    risk_desk = RiskManager(starting_capital=account_balance)
    
    # Scenario A: A normal, safe trade (Requires $2,000)
    print("\nScenario A: Proposing $2,000 SPY/QQQ Trade")
    risk_desk.approve_trade("SPY/QQQ", account_balance, required_capital=2000.00)
    
    # Scenario B: A rogue signal tries to bet $5,000 (Exceeds 10% limit)
    print("\nScenario B: Proposing $5,000 SPY/QQQ Trade")
    risk_desk.approve_trade("SPY/QQQ", account_balance, required_capital=5000.00)
    
    # Scenario C: Flash crash simulation. Account drops by $500 (Triggers 2% Kill Switch)
    print("\nScenario C: Simulating Account Drop to $22,300")
    crashed_balance = 22300.00
    risk_desk.approve_trade("SPY/QQQ", crashed_balance, required_capital=1000.00)