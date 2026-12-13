#!/usr/bin/env python3
"""
Get your Telegram Chat ID for use with sensor_monitor.py
Run this script, then send a message to your bot, then run it again.
"""

import os
import requests
import time

BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')
if not BOT_TOKEN:
    raise SystemExit('Set the TELEGRAM_BOT_TOKEN environment variable first.')

def get_chat_id():
    """Get chat ID from recent messages."""
    url = f'https://api.telegram.org/bot{BOT_TOKEN}/getUpdates'
    
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if not data.get('ok'):
            print("Error:", data)
            return None
        
        updates = data.get('result', [])
        if not updates:
            print("❌ No messages found.")
            print("\nTo get your Chat ID:")
            print("1. Open Telegram")
            print("2. Find your bot (search by name)")
            print("3. Send any message to the bot (e.g., /start or 'hello')")
            print("4. Run this script again")
            return None
        
        # Get the most recent message
        latest = updates[-1]
        if 'message' in latest:
            chat_id = latest['message']['chat']['id']
            username = latest['message']['chat'].get('username', 'unknown')
            first_name = latest['message']['chat'].get('first_name', '')
            
            print("✅ Chat ID found!")
            print()
            print(f"Chat ID: {chat_id}")
            print(f"Username: @{username}")
            print(f"Name: {first_name}")
            print()
            return chat_id
        
        return None
    
    except Exception as e:
        print(f"Error: {e}")
        return None


def send_test_message(chat_id):
    """Send a test message to verify the connection."""
    url = f'https://api.telegram.org/bot{BOT_TOKEN}/sendMessage'
    
    try:
        payload = {
            'chat_id': chat_id,
            'text': '🎉 Test message from Smell Platform!\n\nYour bot is configured correctly.',
            'parse_mode': 'HTML'
        }
        
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            print("✅ Test message sent successfully!")
            return True
        else:
            print(f"❌ Failed to send message: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"Error sending message: {e}")
        return False


def main():
    print("="*60)
    print("Telegram Chat ID Retriever")
    print("="*60)
    print()
    
    chat_id = get_chat_id()
    
    if chat_id:
        print("Testing connection...")
        if send_test_message(chat_id):
            print()
            print("="*60)
            print("READY TO USE!")
            print("="*60)
            print()
            print("You can now run the sensor monitor with:")
            print()
            print(f"python sensor_monitor.py \\")
            print(f"  --csv test_data_ordered.csv \\")
            print(f"  --bot-token 'YOUR_BOT_TOKEN' \\")
            print(f"  --chat-id '{chat_id}' \\")
            print(f"  --max-samples 100 \\")
            print(f"  --confidence 0.6")
            print()


if __name__ == '__main__':
    main()
