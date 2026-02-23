import unittest
import sys
import os

# Route Python to find our src folder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.risk.risk_engine import RiskManager
import src.config as config

class TestRiskEngine(unittest.TestCase):
    
    def setUp(self):
        """This runs before every single test to reset the environment."""
        self.starting_balance = 10000.00
        self.risk_desk = RiskManager(self.starting_balance)
        
        # Override config strictly for testing so we know the exact numbers
        config.MAX_ALLOCATION_PCT = 0.10
        config.MAX_DAILY_DRAWDOWN_PCT = 0.02

    def test_approve_safe_trade(self):
        """Test that a normal trade within the 10% allocation is approved."""
        # 10% of 10k is $1000. So $500 should be approved.
        is_approved = self.risk_desk.approve_trade("SPY/QQQ", self.starting_balance, 500.00)
        self.assertTrue(is_approved)

    def test_reject_oversized_trade(self):
        """Test that a trade exceeding the allocation limit is rejected."""
        # $1500 is > 10% of $10000. Should be rejected.
        is_approved = self.risk_desk.approve_trade("SPY/QQQ", self.starting_balance, 1500.00)
        self.assertFalse(is_approved)

    def test_kill_switch(self):
        """Test that the daily drawdown limit halts trading."""
        # Account drops from $10k to $9k (10% drop, limit is 2%)
        crashed_balance = 9000.00
        is_approved = self.risk_desk.approve_trade("SPY/QQQ", crashed_balance, 100.00)
        
        self.assertFalse(is_approved)
        self.assertTrue(self.risk_desk.trading_halted)

if __name__ == '__main__':
    unittest.main()