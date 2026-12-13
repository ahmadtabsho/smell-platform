#!/bin/bash
# setup_telegram.sh - Helper script to test Telegram bot configuration

echo "================================================"
echo "Telegram Bot Setup Helper"
echo "================================================"
echo ""
echo "This script will help you configure your Telegram bot for notifications."
echo ""
echo "Step 1: Create a Telegram Bot"
echo "--------------------------------"
echo "1. Open Telegram and find @BotFather"
echo "2. Send the command: /newbot"
echo "3. Follow the prompts to create your bot"
echo "4. BotFather will give you a BOT TOKEN"
echo ""
echo "Step 2: Get Your Chat ID"
echo "------------------------"
echo "1. Find @userinfobot on Telegram"
echo "2. Start a conversation (send /start)"
echo "3. It will show you your Chat ID (numbers only)"
echo ""
echo "Step 3: Test Connection"
echo "------------------------"
read -p "Enter your Bot Token: " BOT_TOKEN
read -p "Enter your Chat ID: " CHAT_ID

echo ""
echo "Testing connection..."
echo ""

# Send test message
RESPONSE=$(curl -s -X POST \
  "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
  -d "chat_id=${CHAT_ID}" \
  -d "text=🎉 Test message from Smell Platform!" \
  -d "parse_mode=HTML")

if echo "$RESPONSE" | grep -q '"ok":true'; then
    echo "✓ SUCCESS! Telegram bot is configured correctly."
    echo ""
    echo "You can now use the following command:"
    echo ""
    echo "python sensor_monitor.py \\"
    echo "  --csv test_data_ordered.csv \\"
    echo "  --bot-token \"$BOT_TOKEN\" \\"
    echo "  --chat-id \"$CHAT_ID\" \\"
    echo "  --max-samples 100"
    echo ""
else
    echo "✗ FAILED! There was an error with your credentials."
    echo "Response: $RESPONSE"
    echo ""
    echo "Please verify:"
    echo "1. Bot token is correct"
    echo "2. Chat ID is correct"
    echo "3. Your internet connection is working"
fi
