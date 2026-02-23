import os
import sys
import time
import logging
import pandas as pd
from ib_insync import IB, Stock, util

# Enterprise Python Routing:
# This ensures Python can cleanly find our src/config.py file even if we run this from the root folder.
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def download_historical_loop():
    os.makedirs('data', exist_ok=True)
    ib = IB()
    
    try:
        # 1. Connect using Config variables
        # We use clientId=2 so it doesn't conflict with a live trading bot on clientId=1
        logging.info(f"Connecting to IBKR {config.ENVIRONMENT} environment on {config.IBKR_HOST}:{config.IBKR_PORT}...")
        ib.connect(config.IBKR_HOST, config.IBKR_PORT, clientId=2)
        logging.info("Connected successfully.")

        # 2. Dynamically build Contracts from our Config list
        contracts = {}
        for symbol in config.TARGET_SYMBOLS:
            contracts[symbol] = Stock(symbol, config.DEFAULT_EXCHANGE, config.DEFAULT_CURRENCY)
        
        # Qualify all contracts at once
        ib.qualifyContracts(*contracts.values())
        
        # 3. Pagination Engine
        total_days = 30
        chunk_days = 5
        iterations = total_days // chunk_days
        
        for symbol, contract in contracts.items():
            logging.info(f"--- Starting data pipeline for {symbol} ---")
            
            all_bars = []
            current_end_date = ''  
            
            for i in range(iterations):
                logging.info(f"[{symbol}] Fetching chunk {i+1}/{iterations}. Ending at: {current_end_date if current_end_date else 'NOW'}")
                
                bars = ib.reqHistoricalData(
                    contract,
                    endDateTime=current_end_date, 
                    durationStr=f'{chunk_days} D',       
                    barSizeSetting='1 min',  
                    whatToShow='TRADES',
                    useRTH=False,            
                    formatDate=1
                )
                
                if not bars:
                    logging.warning(f"No data returned for {symbol}. Moving to next asset.")
                    break
                    
                all_bars.extend(bars)
                oldest_time = bars[0].date
                current_end_date = oldest_time.strftime('%Y%m%d %H:%M:%S')
                
                if i < iterations - 1: 
                    logging.info("Sleeping for 10 seconds to respect IBKR API pacing limits...")
                    time.sleep(10)
            
            if all_bars:
                df = util.df(all_bars)
                df.drop_duplicates(subset=['date'], inplace=True)
                df.sort_values(by='date', inplace=True)
                
                file_path = f"data/{symbol}_1min.csv"
                df.to_csv(file_path, index=False)
                logging.info(f"SUCCESS: Saved {len(df)} 1-minute bars for {symbol} to {file_path}")

    except Exception as e:
        logging.error(f"Pipeline failed: {e}")
    finally:
        ib.disconnect()
        logging.info("Disconnected securely.")

if __name__ == "__main__":
    download_historical_loop()