from ib_insync import *
import logging

# 1. Setup Enterprise Logging
# In production, if a connection drops, we need to know exactly when and why.
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def test_connection():
    # 2. Initialize the IB connection object
    ib = IB()
    
    try:
        logging.info("Attempting to connect to IBKR Trader Workstation...")
        
        # 3. Connect to the local TWS instance
        # 127.0.0.1 is your local PC. 7497 is the paper trading port.
        # clientId=1 acts as the unique ID for this specific bot.
        ib.connect('127.0.0.1', 7497, clientId=1)
        
        logging.info("Connection successful!")
        
        # 4. Fetch Account Data
        account_values = ib.accountValues()
        
        # Filter for the specific row that shows your available cash
        cash_balance = next((v.value for v in account_values if v.tag == 'AvailableFunds'), None)
        currency = next((v.currency for v in account_values if v.tag == 'AvailableFunds'), 'USD')
        
        print(f"\n--- SYSTEM STATUS ---")
        print(f"Connected to Account : {ib.managedAccounts()[0]}")
        print(f"Available Paper Cash : {cash_balance} {currency}")
        print(f"---------------------\n")
        
    except ConnectionRefusedError:
        logging.error("Connection Refused. Is Trader Workstation running and API enabled on port 7497?")
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")
    finally:
        # 5. Always cleanly disconnect to free up the port
        if ib.isConnected():
            ib.disconnect()
            logging.info("Disconnected securely.")

if __name__ == "__main__":
    test_connection()