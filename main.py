import os
from dotenv import load_dotenv
import time
import requests
import json
from datetime import datetime
from pathlib import Path

COINS = ['bitcoin', 'ethereum', 'solana'] # CoinGecko IDs
CURRENCY = 'usd'
UPDATE_INTERVAL = 60 #seconds
DATA_FILE = Path('crypto_prices.json')

def fetch_prices():
    ids = ','.join(COINS)
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids}&vs_currencies={CURRENCY}"
    headers = {
        'x-cg-demo-api-key': os.getenv('API_KEY') #API key
    }

    try:
        response = requests.get(url, timeout = 10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f'Error fetching data: {e}')
        return None

def load_history():
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, 'r', encoding = 'utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            print('Corrupted JSON file, starting fresh')
    return {'history': []}

def save_history(data):
    with open(DATA_FILE, 'w', encoding = 'utf-8') as f:
        json.dump(data, f, indent = 2)

def main():
    print('Tracking Crypto Prices has started')
    print(f"Tracking: {', '.join(c.upper() for c in COINS) }")
    print(f"Updating every {UPDATE_INTERVAL} seconds")

    history = load_history()

    while True:
        raw_data = fetch_prices()

        if not raw_data:
            time.sleep(UPDATE_INTERVAL)
            continue

        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        entry = {'timestamp': timestamp, 'prices': {}}

        for coin in COINS:
            symbol = coin.upper()[:3] if coin != 'solana' else 'SOL'
            price = raw_data.get(coin, {}).get(CURRENCY)

            if price is not None:
                entry['prices'][symbol] = price
        
        #Only keeping last 100 entries
        history['history'].append(entry)
        history['history'] = history['history'][-100:]

        save_history(history)

        print(f'[{timestamp}]')
        for sym, prices in entry['prices'].items():
            print(f"    {sym}: ${price:,.2f}")
        print('=' * 50)
        time.sleep(UPDATE_INTERVAL)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nTracker stopped by user.')